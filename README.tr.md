# Yemek Kayıt API — Kubernetes Üzerinde FastAPI + MongoDB Replica Set

> 🇬🇧 [Read in English / İngilizce için tıklayın](README.md)


Basit bir yemek kayıt (CRUD) uygulaması.
container'lama, Kubernetes orchestration ve **stateful bir veritabanının (MongoDB
replica set) Kubernetes üzerinde yüksek erişilebilir şekilde çalıştırılması** nı içerir.

FastAPI tabanlı bir REST API + minimal HTML arayüz, MongoDB'ye bağlı. Docker Compose ile
lokalde, ardından Minikube üzerinde Kubernetes ile çalıştırıldı; MongoDB 3 üyeli bir
replica set olarak kurulup primary/secondary replikasyon ve otomatik failover canlı
olarak doğrulandı.

## Ne yapıyor
- Yemek ekleme, listeleme, silme (CRUD)
- Her yemek: ad + kalori
- Minimal HTML arayüz (saf JavaScript ve tailwind css `fetch`, API'yi tüketen ilk istemci)

## Mimari
- **yemek-api** — FastAPI (Python) + pymongo, REST API + HTML arayüz. Stateless;
  Kubernetes'te Deployment olarak **2 replica**, önünde bir Service ile.
- **mongo** — MongoDB. Kubernetes'te **StatefulSet (3 üye)** + headless service +
  her üyeye ait ayrı PVC. 3 üyeli replica set (1 primary + 2 secondary).
- Bağlantı bilgisi koda gömülü değil; ortam değişkeni (`MONGO_URI`) ile dışarıdan veriliyor.
  Aynı image lokalde de, Kubernetes'te de değişiklik yapılmadan çalışır.
- Yapılandırma: ConfigMap + Secret. Dış erişim: NodePort.

## Öğrenilen / uygulanan kavramlar
- Docker: image build, Dockerfile katman önbelleği, `--host 0.0.0.0` ile dışa açılma
- Docker Compose: çok-container'lı kurulum, servis adıyla iletişim (network + DNS), volume
- Veri kalıcılığı: volume/PVC ile korunması
- Kubernetes: Pod, Deployment, Service, label & selector, port eşleştirme
  (containerPort / port / targetPort / nodePort), ConfigMap, Secret, PVC
- Stateless ölçekleme: app'in 2 replica'ya çıkması, Service'in trafiği dağıtması
- Stateful orchestration: StatefulSet, headless service, volumeClaimTemplates ile
  üye başına PVC, MongoDB replica set (`rs.initiate`), replikasyon ve otomatik failover
- Failover: primary Pod öldürüldüğünde secondary'nin primary'ye terfi etmesi;
  uygulamanın seed list + `replicaSet` parametresiyle yeni primary'yi otomatik bulması

## Çalıştırma

### Lokal (Docker Compose)
```bash
docker compose up --build
# tarayıcı: http://localhost:8000
```

### Kubernetes (Minikube)
```bash
# image'i build edip Minikube'e yükle
docker build -t yemek-api:v1 .
minikube image load yemek-api:v1

# kaynakları uygula (sıra: önce config, sonra mongo, sonra app)
kubectl apply -f k8s/mongo-config.yaml
kubectl apply -f k8s/mongo-statefulset.yaml
kubectl apply -f k8s/yemek-api.yaml

# MongoDB replica set'i başlat (ilk kurulumda bir kez)
kubectl exec -it mongo-0 -- mongosh --eval '
rs.initiate({
  _id: "rs0",
  members: [
    { _id: 0, host: "mongo-0.mongo:27017" },
    { _id: 1, host: "mongo-1.mongo:27017" },
    { _id: 2, host: "mongo-2.mongo:27017" }
  ]
})
'

# uygulamayı tarayıcıda aç
minikube service yemek-api
```

## Proje yapısı
```
yemek-app/
  app.py                       # FastAPI uygulaması (CRUD + HTML)
  requirements.txt
  Dockerfile
  docker-compose.yml
  LICENSE
  README.md
  README.tr.md
  k8s/
    mongo-config.yaml          # ConfigMap + Secret
    mongo-statefulset.yaml     # headless service + MongoDB StatefulSet (3 üye)
    yemek-api.yaml             # app Deployment + Service (NodePort)
  .gitignore
```

## Ortam
Windows + WSL2 (Ubuntu), Docker, Minikube, VS Code.

---

## Yol Haritası (v2 — sonraya planlanan)
Bu uygulamayı bir "yemek tarifi ve kalori hesaplama aracı"na genişletme fikri:
- [ ] Yemekleri tarif + malzeme listesiyle saklama
- [ ] Malzemelere göre toplam kalori / makro hesaplama
- [ ] Kategori ve etiketlerle arama / filtreleme
- [ ] Günlük kalori takibi
- [ ] Kimlik doğrulama (kullanıcıya özel kayıtlar)
- [ ] Frontend'i ayrı bir bileşene (kendi Pod'una) taşıma

## Not
Öğrenme ve portföy amaçlı bir projedir.

## Lisans
MIT Lisansı ile yayınlanmıştır. Ayrıntılar için [LICENSE](LICENSE) dosyasına bakın.

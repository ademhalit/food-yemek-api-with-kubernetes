# Yemek Kayıt API — FastAPI + MongoDB Replica Set on Kubernetes

> 🇹🇷 [Türkçe için tıklayın / Read in Turkish](README.tr.md)

A simple food-logging (CRUD) application. It covers containerization, Kubernetes
orchestration, and running a **stateful database (a MongoDB replica set) in a highly
available way on Kubernetes**.

A FastAPI-based REST API with a minimal HTML frontend, backed by MongoDB. It runs locally
via Docker Compose and then on Kubernetes via Minikube; MongoDB is deployed as a 3-member
replica set, with primary/secondary replication and automatic failover verified live.

## What it does
- Add, list, and delete food entries (CRUD)
- Each entry: name + calories
- Minimal HTML frontend (plain JavaScript and Tailwind CSS `fetch` — the first client
  that consumes the API)

## Architecture
- **yemek-api** — FastAPI (Python) + pymongo, REST API + HTML frontend. Stateless; runs as
  a Deployment with **2 replicas** on Kubernetes, fronted by a Service.
- **mongo** — MongoDB. Runs as a **StatefulSet (3 members)** + a headless service + a
  dedicated PVC per member. A 3-member replica set (1 primary + 2 secondaries).
- The connection string is not hardcoded; it is injected from the outside via an
  environment variable (`MONGO_URI`). The same image runs both locally and on Kubernetes
  with no changes.
- Configuration: ConfigMap + Secret. External access: NodePort.

## Concepts learned / applied
- Docker: image build, Dockerfile layer caching, exposing externally with `--host 0.0.0.0`
- Docker Compose: multi-container setup, service-to-service communication by name
  (network + DNS), volumes
- Data persistence: keeping data with volumes/PVCs
- Kubernetes: Pod, Deployment, Service, labels & selectors, port mapping
  (containerPort / port / targetPort / nodePort), ConfigMap, Secret, PVC
- Stateless scaling: scaling the app to 2 replicas, the Service distributing traffic
- Stateful orchestration: StatefulSet, headless service, per-member PVCs via
  volumeClaimTemplates, MongoDB replica set (`rs.initiate`), replication, automatic failover
- Failover: when the primary Pod is killed, a secondary is promoted to primary; the app
  automatically finds the new primary via the seed list + `replicaSet` parameter

## Running

### Local (Docker Compose)
```bash
docker compose up --build
# browser: http://localhost:8000
```

### Kubernetes (Minikube)
```bash
# build the image and load it into Minikube
docker build -t yemek-api:v1 .
minikube image load yemek-api:v1

# apply the resources (order: config first, then mongo, then app)
kubectl apply -f k8s/mongo-config.yaml
kubectl apply -f k8s/mongo-statefulset.yaml
kubectl apply -f k8s/yemek-api.yaml

# initialize the MongoDB replica set (once, on first setup)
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

# open the app in the browser
minikube service yemek-api
```

## Project structure
```
yemek-app/
  app.py                       # FastAPI application (CRUD + HTML)
  requirements.txt
  Dockerfile
  docker-compose.yml
  LICENSE
  README.md
  README.tr.md
  k8s/
    mongo-config.yaml          # ConfigMap + Secret
    mongo-statefulset.yaml     # headless service + MongoDB StatefulSet (3 members)
    yemek-api.yaml             # app Deployment + Service (NodePort)
  .gitignore
```

## Environment
Windows + WSL2 (Ubuntu), Docker, Minikube, VS Code.

---

## Roadmap (v2 — planned)
Idea to extend this into a "recipe and calorie calculator" tool:
- [ ] Store foods with recipes + ingredient lists
- [ ] Compute total calories / macros from ingredients
- [ ] Search / filter by category and tags
- [ ] Daily calorie tracking
- [ ] Authentication (per-user entries)
- [ ] Move the frontend into a separate component (its own Pod)

## Note
This is a learning and portfolio project.

## License
Released under the MIT License. See [LICENSE](LICENSE).

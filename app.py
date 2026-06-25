import os
from pymongo import MongoClient

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")


client = MongoClient(MONGO_URI)
db = client["yemek_db"]
yemekler = db["yemekler"]



from pydantic import BaseModel

class Yemek(BaseModel):
    ad: str
    kalori: int


from fastapi import FastAPI
from bson import ObjectId

app = FastAPI()

@app.post("/yemekler")
def ekle(yemek: Yemek):
    result = yemekler.insert_one(yemek.model_dump())
    return {"id": str(result.inserted_id), "ad": yemek.ad, "kalori": yemek.kalori}
    

@app.get("/yemekler")
def listele():
    yemek_listesi = []
    for yemek in yemekler.find():
        yemek_listesi.append({"id": str(yemek["_id"]), "ad": yemek["ad"], "kalori": yemek["kalori"]})
    return yemek_listesi

@app.delete("/yemekler/{yemek_id}")
def sil(yemek_id: str):
    result = yemekler.delete_one({"_id": ObjectId(yemek_id)})
    if result.deleted_count == 1:
        return {"message": "Yemek başarıyla silindi."}
    else:
        return {"message": "Yemek bulunamadı."}


from fastapi.responses import HTMLResponse

@app.get("/", response_class=HTMLResponse)
def anasayfa():
    return """
<!doctype html>
<html lang="tr">
<head>
    <meta charset="utf-8">
    <title>Yemek Takip Sistemi</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-100 flex items-center justify-center min-h-screen font-sans">
    
  <div class="bg-white p-8 rounded-xl shadow-lg w-full max-w-md">
    <h1 class="text-3xl font-bold mb-6 text-slate-800 text-center">Yemek Kayıt</h1>
    
    <div class="flex gap-2 mb-6">
      <input id="ad" class="border border-slate-300 p-2 rounded-lg w-full focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="Yemek adı (örn: Pilav)">
      <input id="kalori" type="number" class="border border-slate-300 p-2 rounded-lg w-28 focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="Kcal">
      <button onclick="ekle()" class="bg-blue-600 text-white font-semibold px-4 py-2 rounded-lg hover:bg-blue-700 transition duration-200">Ekle</button>
    </div>
    
    <ul id="liste" class="space-y-3"></ul>
  </div>

  <script>
    async function yukle() {
      const veriler = await (await fetch('/yemekler')).json();
      const liste = document.getElementById('liste');
      liste.innerHTML = '';
      
      for (const y of veriler) {
        const li = document.createElement('li');
        // Liste elemanlarına Tailwind class'ları ekliyoruz
        li.className = "flex justify-between items-center bg-slate-50 p-3 rounded-lg border border-slate-200 shadow-sm";
        
        const textSpan = document.createElement('span');
        textSpan.className = "text-slate-700 font-medium";
        textSpan.textContent = y.ad + ' — ' + y.kalori + ' kcal';
        
        const btn = document.createElement('button');
        btn.textContent = 'Sil';
        btn.className = "bg-red-500 text-white text-sm px-3 py-1 rounded hover:bg-red-600 transition duration-200";
        btn.onclick = () => sil(y.id);
        
        li.appendChild(textSpan);
        li.appendChild(btn);
        liste.appendChild(li);
      }
    }

    async function ekle() {
      const adInput = document.getElementById('ad');
      const kaloriInput = document.getElementById('kalori');
      
      if (!adInput.value || !kaloriInput.value) return; // Boş kayıt eklenmesini önler

      await fetch('/yemekler', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          ad: adInput.value,
          kalori: Number(kaloriInput.value)
        })
      });
      
      // Eklendikten sonra kutuları temizle
      adInput.value = '';
      kaloriInput.value = '';
      yukle();
    }

    async function sil(id) {
      await fetch('/yemekler/' + id, { method: 'DELETE' });
      yukle();
    }
    
    yukle();
  </script>
</body>
</html>
"""
# Temel alınacak işletim sistemi ve Python sürümü
FROM python:3.12-slim

# Konteyner içindeki çalışma dizinimiz
WORKDIR /app

# Önce kütüphane listesini kopyala ve kur (Cache optimizasyonu için)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kodlarımızı konteynere kopyala
COPY app.py .

# FastAPI'nin çalışacağı portu dışarıya bildir
EXPOSE 8000

# Uygulamayı başlatacak komut
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
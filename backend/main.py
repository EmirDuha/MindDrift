import os
import re
from urllib.parse import quote

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import db_manager
import ai_manager
from questions_data import HARDCODED_QUESTIONS

# Tüm yollar bu dosyanın konumuna göre (terminal hangi klasörde açılırsa açılsın)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GENERATED_DIR = os.path.join(BASE_DIR, "generated_pages")
FRONTEND_DIR = os.path.join(BASE_DIR, "..", "frontend")

db_manager.init_db()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


os.makedirs(GENERATED_DIR, exist_ok=True)
app.mount("/generated_pages", StaticFiles(directory=GENERATED_DIR), name="generated")


class GameData(BaseModel):
    answers: list[str] 

class ConfirmData(BaseModel):
    answers: list[str]
    prediction: str
    html_content: str


def safe_filename(prediction: str) -> str:
    """Tahmini dosya adı olarak güvenli hale getirir (/, :, ? gibi karakterleri temizler)."""
    name = re.sub(r'[\\/:*?"<>|\s]+', "_", prediction).strip("._")
    return (name or "tahmin")[:80]


def save_page(prediction: str, html_code: str) -> str:
    """Üretilen sahneyi diske yazar ve tarayıcıda açılacak adresi döner."""
    filename = safe_filename(prediction) + ".html"
    with open(os.path.join(GENERATED_DIR, filename), "w", encoding="utf-8") as f:
        f.write(html_code)
    print(f"💾 generated_pages/{filename} kaydedildi")
    return f"/generated_pages/{quote(filename)}"


@app.get("/start-game")
def start_game():
    """Oyun başlangıcında sabit 15 soruyu döner"""
    return {"questions": HARDCODED_QUESTIONS}

@app.post("/predict")
def predict_object(data: GameData):
    """
    15 cevap geldiğinde tahmin yapar.
    Önce Cache'e bakar, yoksa AI'a sorar.
    """
    print(f"\n📊 Tahmin Endpoint Çağrıldı ({len(data.answers)} cevap)")
    
    # 1. Cache Kontrolü
    cache_res = db_manager.get_verified_prediction(data.answers)
    if cache_res["found"]:
        print("⚡ Cache'den getirildi!")
        # Sayfa dosyası silinmiş olabilir, veritabanındaki koddan yeniden yaz
        url = save_page(cache_res["prediction"], cache_res["html_content"])
        return {
            "source": "cache",
            "prediction": cache_res["prediction"],
            "html_code": cache_res["html_content"],
            "url": url
        }

    print("🤖 AI Düşünüyor...")
    ai_res = ai_manager.generate_prediction_and_code(data.answers)
    url = save_page(ai_res["prediction"], ai_res["html_code"])
        
    return {
        "source": "ai",
        "prediction": ai_res["prediction"],
        "html_code": ai_res["html_code"],
        "url": url
    }

@app.post("/continue-game")
def continue_game(data: GameData):
    """
    Kullanıcı 'Yanlış, 5 Soru Daha Sor' dediğinde çalışır.
    Mevcut cevapları alır, 5 yeni soru üretir.
    """
    print(f"\n🔄 Continue Game: {len(data.answers)} cevap ile 5 yeni soru isteniyor...")
    new_questions = ai_manager.generate_followup_questions(data.answers)
    print(f"✅ {len(new_questions.get('questions', []))} Soru gönderiliyor...")
    return new_questions 

@app.post("/confirm-success")
def confirm_success(data: ConfirmData):
    """
    Kullanıcı 'Doğru Bildin' butonuna basınca çalışır.
    Kaydı veritabanına kalıcı olarak işler.
    """
    db_manager.save_verified_prediction(
        data.answers,
        data.prediction,
        data.html_content
    )
    print(f"✅ Başarı kaydedildi: {data.prediction}")
    return {"status": "saved"}


# Oyunun kendisi (frontend) da aynı sunucudan açılır: http://localhost:8000
# Bu satır en sonda olmalı, yoksa yukarıdaki API adreslerini gölgeler.
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

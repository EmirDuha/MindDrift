import os
import json
import traceback
from dotenv import load_dotenv
from google import genai

# .env dosyası backend klasöründe aranır (terminal hangi klasörde açılırsa açılsın)
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

if not API_KEY:
    print("⚠️  GEMINI_API_KEY bulunamadı! backend/.env dosyasını oluşturun (.env.example'a bakın).")
else:
    print(f"✅ API Key yüklendi. Model: {MODEL_NAME}")

_client = None

def _get_client():
    """Gemini istemcisini ilk ihtiyaç anında oluşturur."""
    global _client
    if _client is None:
        if not API_KEY:
            raise RuntimeError("GEMINI_API_KEY tanımlı değil. backend/.env dosyasına API anahtarınızı ekleyin.")
        _client = genai.Client(api_key=API_KEY)
    return _client

def _ask(prompt: str) -> str:
    """Modele bir prompt gönderir ve metin cevabı döner."""
    response = _get_client().models.generate_content(model=MODEL_NAME, contents=prompt)
    return (response.text or "").strip()

def generate_prediction_and_code(answers: list):
    """
    1. Cevapları analiz eder ve Tahmin Yapar.
    2. Tahmin edilen nesneyi Three.js koduyla yazar.
    """
    try:
        print("🔄 AI Tahmin Modeli başlatılıyor...")

        # ADIM 1: Tahmin
        guess_prompt = f"""
Kullanıcının sorulara verdiği cevaplar: {answers}

GÖREV: Sadece nesnenin adını tahmin et. BAŞKA HİÇBİR ŞEY YAZMA.
Örnek cevaplar: "Araba", "Kalem", "Köpek", "Bilgisayar"

CEVAP (sadece nesne adı):"""
        
        print("🤖 Tahmin yapılıyor...")
        prediction = _ask(guess_prompt)
        # Modelin eklediği tırnak, nokta vb. işaretleri temizle, sadece ilk satırı al
        lines = [l.strip().strip('"\'.!*` ') for l in prediction.splitlines() if l.strip()]
        prediction = lines[0] if lines and lines[0] else "Bilinmiyor"
        print(f"✅ AI Tahmini: {prediction}")

        code_prompt = f"""
        Sen uzman bir Three.js geliştiricisisin.
        HEDEF: "{prediction}" nesnesini temsil eden 3D bir sahne oluştur.
        
        KRİTİK JAVASCRIPT KURALLARI (BU SIRAYI BOZMA):
        1. HTML <head> kısmına IMPORT MAP ekle.
        2. <script type="module"> bloğunu aç.
        3. EN ÜSTE IMPORTLARI YAZ (Bunlar try-catch içinde OLAMAZ!):
           import * as THREE from 'three';
           import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';
        4. Importlardan SONRA 'try {{ ... }} catch(e) {{ ... }}' bloğunu başlat.
        5. Tüm sahne kurulumunu (Scene, Camera, Renderer, Object) bu try bloğunun içine yaz.
        
        TEKNİK DETAYLAR:
        - Import Map:
           <script type="importmap">
           {{ "imports": {{ "three": "https://unpkg.com/three@0.160.0/build/three.module.js", "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/" }} }}
           </script>
        - Sahne Arkaplanı: scene.background = new THREE.Color(0x333333);
        - Işıklar: AmbientLight ve DirectionalLight MUTLAKA ekle.
        - Nesne: "{prediction}" nesnesini basit geometrilerle (Group, Box, Sphere, Cylinder) benzeterek çiz. External model yükleme.
        - Animasyon: Nesne kendi etrafında yavaşça dönsün.
        - Hata Yönetimi: catch bloğunda hatayı ekrana bas: document.body.innerHTML = `<h1 style="color:red">${{e.message}}</h1>`;

        BUTON (SOL ÜST):
        Sadece 1 buton olacak: [ÇIKIŞ] -> ID: 'btn-quit' -> window.close();

        ÇIKTI FORMATI:
        Sadece saf HTML kodu ver. Markdown (```html) kullanma.
        """
        
        code_text = _ask(code_prompt)
        clean_code = code_text.replace("```html", "").replace("```", "").strip()
        
        return {"prediction": prediction, "html_code": clean_code}

    except Exception as e:
        print(f"❌ AI Hatası: {e}")
        traceback.print_exc()
        return {
            "prediction": "Hata", 
            "html_code": f"""<html><body style="background:#000;color:red;font-family:Arial">
<h1>❌ Hata Oluştu</h1>
<p>{str(e)}</p>
</body></html>"""
        }

def generate_followup_questions(answers: list):
    try:
        print("🔄 5 Yeni Soru üretiliyor...")

        prompt = f"""Kullanıcının cevapları: {answers}

5 YENİ ve AYIRT EDİCİ soru üret. Cevapları JSON formatında döndür.

FORMAT (sadece JSON):
{{"questions": [{{"id": 1, "text": "Soru 1?"}}, {{"id": 2, "text": "Soru 2?"}}]}}

JSON:"""
        
        # Markdown cleanup
        text = _ask(prompt)
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        result = json.loads(text)
        print(f"✅ {len(result.get('questions', []))} Yeni Soru Üretildi")
        return result
        
    except Exception as e:
        print(f"❌ Soru Üretme Hatası: {e}")
        traceback.print_exc()
        return {"questions": [{"id": 999, "text": "Bağlantı hatası - lütfen tekrar deneyin"}]}
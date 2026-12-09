# 🏎️ MindDrift: Generative 3D Guessing Game

**MindDrift**, klasik arcade sürüş mekaniklerini modern **Üretken Yapay Zeka (Generative AI)** ile birleştiren, web tabanlı etkileşimli bir simülasyon projesidir.

> **Konsept:** Kullanıcı, fiziksel bir nesneyi zihninde tutar ve 3D bir dünyada araba sürerek yapay zekanın sorularını cevaplar. Oyunun sonunda AI, tahmin ettiği nesneyi **canlı olarak kodlar** ve 3D bir sahne olarak render eder.

---

## 🎮 Nasıl Oynanır?

1. Aklından bir nesne tut ve **OYNA**'ya bas.
2. Araba sürekli ileri gider. Her sorunun önünde üç şerit vardır; geçtiğin şerit cevabın olur:

   | Şerit | Cevap | Tuş |
   |---|---|---|
   | Sol | **Hayır** | `A` / `←` |
   | Orta | **Kısmen** | şeridi değiştirme |
   | Sağ | **Evet** | `D` / `→` |

3. 15 sorunun ardından AI nesneni tahmin eder ve onu **Three.js koduyla sıfırdan çizer**.
4. Sonuç ekranında:
   - **👁️ 3D Görüntüle:** AI'ın ürettiği 3D sahneyi yeni sekmede açar.
   - **✅ Doğru Bildin:** Tahmin kaydedilir. Aynı cevaplar tekrar gelirse AI'a sorulmadan anında gösterilir.
   - **❌ Yanlış – 5 Soru Daha:** AI cevaplarına göre 5 yeni soru üretir ve yol uzar.

---

## ✨ Özellikler

- **3D sürüş:** Three.js ile hazırlanmış şeritli yol, soru tabelaları ve low-poly araba modeli
- **AI tahmini:** Google Gemini cevaplarına bakarak nesneyi tahmin eder
- **Canlı kod üretimi:** AI, tahmin ettiği nesne için çalışan bir Three.js sahnesi yazar
- **Dinamik sorular:** Tahmin yanlışsa AI yeni ve ayırt edici sorular üretir
- **Önbellek:** Doğrulanmış tahminler SQLite'a kaydedilir, aynı cevaplar AI'a tekrar sorulmaz
- **Ses ve müzik:** Arka plan müziği, cevap, düşünme ve kazanma efektleri

---

## 🛠️ Kurulum

**Gereksinimler**

- [Python 3.10+](https://www.python.org/downloads/)
- Bir **Google Gemini API anahtarı**. [Google AI Studio](https://aistudio.google.com/apikey)'dan ücretsiz alınabilir.
- Modern bir tarayıcı (Chrome, Edge, Firefox). Three.js internetten yüklendiği için internet bağlantısı gerekir.

**1. Projeyi indir**

```
git clone https://github.com/EmirDuha/MindDrift.git
cd MindDrift/backend
```

**2. Sanal ortam oluştur ve paketleri kur**

```
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

**3. API anahtarını ekle**

`backend/.env.example` dosyasını `backend/.env` adıyla kopyala ve anahtarını yaz:

```
GEMINI_API_KEY=senin_api_anahtarin
```

**4. Sunucuyu başlat**

```
uvicorn main:app --reload
```

**5. Oyna!**

Tarayıcıda **http://localhost:8000** adresini aç.

> `index.html` dosyasını çift tıklayarak açma. Tarayıcılar dosyadan açılan sayfalarda 3D modeli ve sesleri yüklemeyi engeller. Oyun sunucu üzerinden açılmalıdır.

---

## ⚙️ Ayarlar

`backend/.env` dosyasında:

| Değişken | Açıklama | Varsayılan |
|---|---|---|
| `GEMINI_API_KEY` | Gemini API anahtarı (zorunlu) | — |
| `GEMINI_MODEL` | Kullanılacak Gemini modeli | `gemini-3.8-flash` |

---

## 📁 Proje Yapısı

```
MindDrift/
├── backend/
│   ├── main.py            # FastAPI sunucusu: API + oyun dosyalarını sunar
│   ├── ai_manager.py      # Gemini ile tahmin, 3D kod ve yeni soru üretimi
│   ├── db_manager.py      # Doğrulanmış tahminlerin SQLite önbelleği
│   ├── questions_data.py  # Başlangıçtaki 15 sabit soru
│   ├── requirements.txt
│   └── .env.example       # API anahtarı şablonu
└── frontend/
    ├── index.html
    ├── style.css
    ├── js/
    │   ├── main.js          # Oyun akışı, soru bölgeleri, sonuç ekranları
    │   ├── scene.js         # Three.js sahnesi: yol, tabelalar, araba
    │   ├── car_controls.js  # Şerit değiştirme ve sürüş
    │   ├── audio_manager.js # Müzik ve ses efektleri
    │   └── api_client.js    # Backend ile iletişim
    └── assets/            # Araba modeli ve sesler
```

**API uç noktaları**

| Metot | Adres | Açıklama |
|---|---|---|
| `GET` | `/start-game` | İlk 15 soruyu döner |
| `POST` | `/predict` | Cevaplara göre tahmin ve 3D sahne üretir |
| `POST` | `/continue-game` | Yanlış tahminden sonra 5 yeni soru üretir |
| `POST` | `/confirm-success` | Doğru tahmini önbelleğe kaydeder |

---

## 🔧 Kullanılan Teknolojiler

- **Frontend:** JavaScript (ES Modules), [Three.js](https://threejs.org/)
- **Backend:** Python, [FastAPI](https://fastapi.tiangolo.com/), Uvicorn
- **Yapay Zeka:** Google Gemini ([google-genai](https://github.com/googleapis/python-genai) SDK)
- **Veritabanı:** SQLite

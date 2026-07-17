# 🛍️ E-Ticaret Trend Analizi & Karar Destek Sistemi
### Etsy Market Trend Analytics & Decision Support System

> **🇹🇷 Türkçe** | [🇬🇧 English below](#-english)

---

> ⚠️ **Veri Kaynağı Hakkında Şeffaflık Notu**
> Bu projedeki ürün verileri, canlı Etsy verisi **değildir**. Etsy API erişim
> kısıtlamaları nedeniyle, sistemin analiz ve görselleştirme katmanını uçtan uca
> gösterebilmek için **gerçekçi biçimde simüle edilmiş (sentetik) veriler**
> kullanılmaktadır. Fiyatlar, favori sayıları ve mağaza metrikleri programatik
> olarak üretilmiştir. Proje mimarisi, gerçek API onayı alındığında canlı veriye
> geçebilecek şekilde tasarlanmıştır (bkz. `etsy_toplayici.py`).

---

## 📌 Proje Özeti

Bu proje, bir e-ticaret satıcısının **veri odaklı ürün stratejisi** geliştirmesine
yardımcı olan uçtan uca bir karar destek sistemidir. Belirli tasarım nişlerindeki
(tarot kartları, düğün davetiyeleri, doğum günü kartları vb.) ürünleri analiz eder;
fiyat dağılımlarını, rakip mağaza gücünü ve ürünlerin potansiyelini ölçen özel bir
skorlama metriğini bir Power BI paneli üzerinden görselleştirir.

Proje, teknik bir kısıtlamayla (API erişiminin kapanması) karşılaşıldığında
**problemin nasıl yeniden çerçevelendiğini** ve çalışan bir alternatif çözümün
(simülasyon katmanı) nasıl üretildiğini gösteren bir vaka çalışması niteliği taşır.

## 🏗️ Sistem Mimarisi

Sistem, birbirinden bağımsız çalışabilen katmanlı bir yapıya sahiptir:

| Katman | Teknoloji | Görev |
|--------|-----------|-------|
| Veri Üretimi (Simülasyon) | Python | Gerçekçi sentetik ürün verisi üretir |
| Veri Toplama (Canlı — hazır) | Python + Requests | Etsy Open API v3'ten canlı veri çeker (onay bekliyor) |
| Skorlama Motoru | Python + Pandas | Özel `Bestseller_Score` metriğini hesaplar |
| Veri Depolama | Excel (openpyxl) | İki sayfalı yapı: ürün verisi + zaman damgası |
| Görselleştirme | Power BI | Etkileşimli analiz paneli |
| Otomasyon | Windows Task Scheduler + .bat | Zamanlanmış otomatik çalıştırma |
| Güvenlik | python-dotenv (.env) | API anahtarlarını koddan ayırır |

## 🎯 Öne Çıkan Özellik: Özel `Bestseller_Score` Metriği

Etsy'nin kendi "Bestseller" rozeti API üzerinden erişilebilir olmadığı için,
bir ürünün pazar potansiyelini ölçen **özel bir skorlama algoritması** tasarladım.
Bu, hazır bir etiketi kopyalamak yerine, ham metriklerden anlamlı bir sıralama
üretme becerisini yansıtır.

**Algoritmanın mantığı** (0–100 arası normalize skor):

- **Talep (%50):** Ürünün favori (beğeni) sayısı — doğrudan ilgi göstergesi.
- **İvme (%30):** Aylık favori kazanma hızı (favori ÷ listeleme yaşı). Bu faktör,
  yeni ama hızla yükselen ürünlerin, sırf eski oldukları için favori biriktirmiş
  ürünlerin gölgesinde kalmasını engeller.
- **Mağaza Gücü (%20):** Satıcının toplam yorum sayısı — güven ve satış hacmi vekili.

**Neden logaritmik normalizasyon?** Birkaç dev mağazanın (örn. 100.000 favorili)
skoru domine etmesini önlemek için tüm metriklere `log(1+x)` dönüşümü uygulanır.
Bu, dağılımı dengeleyerek küçük ama umut vadeden ürünlerin de görünür olmasını sağlar.

> Ağırlıklar (`0.50 / 0.30 / 0.20`) bilinçli tasarım tercihleridir ve
> `bestseller_skoru_ekle()` fonksiyonundan kolayca ayarlanabilir.

## 📊 Power BI Paneli

Panel şu bileşenleri içerir:

- **Ürün Görsel Galerisi:** `Image_URL` sütunu, "Image URL" veri kategorisiyle
  canlı görsel tablosuna dönüştürülmüştür.
- **Bestseller_Score Sıralaması:** En yüksek potansiyelli tasarımları öne çıkaran
  görsel; koşullu biçimlendirme ile desteklenir.
- **Fiyat Analizi:** Kategori bazlı fiyat dağılımı ve ortalama fiyat KPI kartı.
- **Kategori Dilimleyici (Slicer):** `Search_Keyword` üzerinden nişler arası
  dinamik filtreleme.
- **Son Güncelleme Kartı:** Ayrı `SonGuncelleme` tablosundan beslenen zaman damgası.

## 📁 Çıktı Veri Yapısı

Excel çıktısı iki sayfadan oluşur:

**Sheet1** — 10 sütun:
`Ürün Adı`, `Fiyat` (geriye dönük uyumluluk için), `Search_Keyword`, `Title`,
`Price`, `Bestseller_Score`, `Image_URL`, `Shop_Name`, `Shop_Review_Count`,
`Product_URL`

**SonGuncelleme** — güncelleme zaman damgası (`Güncelleme Tarihi`).

## 🚀 Kurulum ve Kullanım

```bash
# 1. Bağımlılıkları yükle
pip install -r requirements.txt

# 2. Simülasyon modunu çalıştır (API anahtarı GEREKMEZ)
python simulasyon_ureteci.py
# → Aranacak kelimeleri sorar, veriyi üretir, Excel'e yazar

# 3. (Opsiyonel) Gerçek API sürümü için:
#    .env dosyasına Etsy API anahtarını gir, sonra:
python ping_test.py         # anahtarı doğrula
python etsy_toplayici.py    # canlı veri çek
```

Ardından `Etsy_Tarot_Analizii.pbix` dosyasını açıp **Home → Refresh** ile
paneli güncelleyin.

## 🔒 Güvenlik

- API anahtarları `.env` dosyasında tutulur; `.gitignore` ile depo dışında bırakılır.
- Kod içinde hiçbir yerde düz metin anahtar bulunmaz.
- `.env.example` şablonu, gerçek anahtar içermeden paylaşım için sunulur.

## 🗂️ Proje Yapısı

```
├── simulasyon_ureteci.py   # Simülasyon veri üreteci (ana çalıştırma)
├── etsy_toplayici.py       # Canlı API sürümü (onay bekliyor)
├── ping_test.py            # API anahtarı doğrulama aracı
├── config.py               # Merkezi ayar/gizli anahtar yönetimi
├── requirements.txt        # Python bağımlılıkları
├── calistir.bat            # Windows otomasyon betiği
├── .env.example            # Anahtar şablonu (paylaşılabilir)
├── gorseller/              # Yerel görsel modu için klasör
└── Etsy_Tarot_Analizii.pbix # Power BI paneli
```

## 🖼️ Panel Görüntüsü

![Power BI Paneli](ekran_goruntuleri/panel.png)

> Panel; ürün görsel galerisi, Bestseller_Score sıralaması, kategori dilimleyici
> ve son güncelleme zaman damgasını bir arada sunar.

## 🔮 Gelecek Geliştirmeler

- **Canlı API entegrasyonu:** Etsy Open API onayı alındığında `etsy_toplayici.py`
  ile gerçek pazar verisine geçiş (mimari zaten hazır).
- **Trend zaman serisi:** Günlük çalıştırma verilerini biriktirerek ürün/kategori
  bazında zaman içindeki skor değişimini izleme.
- **Genişletilmiş kategori kapsamı:** Daha fazla niş (poster, dijital planlayıcı,
  özel gün ürünleri) ve otomatik kategori keşfi.
- **Skor modelinin iyileştirilmesi:** Ağırlıkların gerçek satış sonuçlarıyla
  kalibrasyonu; sezonluk etkilerin (tatil, özel günler) modele dahil edilmesi.
- **Fiyat öneri motoru:** Rakip fiyat dağılımına göre optimal fiyat aralığı önerisi.
- **Otomatik raporlama:** Panelin belirli aralıklarla PDF/e-posta olarak dağıtımı.

## 🧠 Bu Projeden Çıkarımlar

- Teknik kısıtlamalar karşısında **problemi yeniden çerçeveleme** ve çalışan
  alternatif üretme.
- Ham metriklerden **anlamlı bir skorlama metriği tasarlama** (özellik mühendisliği).
- Python, Pandas, Excel ve Power BI'ı **uçtan uca bir hat** olarak entegre etme.
- **Güvenli konfigürasyon** (secret management) ve temiz, modüler kod yapısı.

---
---

## 🇬🇧 English

> ⚠️ **Data Transparency Note**
> The product data in this project is **not** live Etsy data. Due to Etsy API
> access restrictions, the system uses **realistically simulated (synthetic) data**
> to demonstrate the full analytics and visualization pipeline end to end. Prices,
> favorite counts, and shop metrics are generated programmatically. The architecture
> is designed to switch to live data once real API approval is obtained
> (see `etsy_toplayici.py`).

## 📌 Overview

An end-to-end decision support system that helps an e-commerce seller build a
**data-driven product strategy**. It analyzes products in specific design niches
(tarot cards, wedding invitations, birthday cards, etc.), then visualizes price
distributions, competitor shop strength, and a custom potential-scoring metric
through a Power BI dashboard.

The project also serves as a case study in **reframing a problem** when hitting a
technical constraint (loss of API access) and building a working alternative
(the simulation layer).

## 🏗️ Architecture

| Layer | Technology | Role |
|-------|-----------|------|
| Data Generation (Simulation) | Python | Produces realistic synthetic product data |
| Data Collection (Live — ready) | Python + Requests | Pulls live data from Etsy Open API v3 (pending approval) |
| Scoring Engine | Python + Pandas | Computes the custom `Bestseller_Score` |
| Storage | Excel (openpyxl) | Two-sheet structure: product data + timestamp |
| Visualization | Power BI | Interactive analytics dashboard |
| Automation | Windows Task Scheduler + .bat | Scheduled automatic runs |
| Security | python-dotenv (.env) | Keeps API keys out of the code |

## 🎯 Highlight: The Custom `Bestseller_Score` Metric

Since Etsy's own "Bestseller" badge is not exposed via the API, I designed a
**custom scoring algorithm** to measure a product's market potential — reflecting
the ability to engineer a meaningful ranking from raw metrics rather than copying
a ready-made label.

**Algorithm logic** (normalized 0–100 score):

- **Demand (50%):** Favorite count — a direct signal of interest.
- **Momentum (30%):** Monthly favorite-gain rate (favorites ÷ listing age),
  preventing new-but-rising products from being overshadowed by older listings
  that merely accumulated favorites over time.
- **Shop Strength (20%):** Seller's total review count — a proxy for trust and volume.

**Why logarithmic normalization?** A `log(1+x)` transform is applied to all metrics
so that a few giant shops don't dominate the score, keeping smaller but promising
products visible.

> The weights (`0.50 / 0.30 / 0.20`) are deliberate design choices, easily tunable
> in `bestseller_skoru_ekle()`.

## 📊 Power BI Dashboard

- **Product Image Gallery:** `Image_URL` rendered as live images via the
  "Image URL" data category.
- **Bestseller_Score Ranking:** Highlights top-potential designs with conditional
  formatting.
- **Price Analysis:** Category-level price distribution and an average-price KPI card.
- **Category Slicer:** Dynamic cross-niche filtering via `Search_Keyword`.
- **Last-Updated Card:** Timestamp fed from a separate `SonGuncelleme` table.

## 🚀 Setup & Usage

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run simulation mode (NO API key required)
python simulasyon_ureteci.py

# 3. (Optional) For the live API version:
#    Add your Etsy API key to .env, then:
python ping_test.py         # validate the key
python etsy_toplayici.py    # fetch live data
```

Then open `Etsy_Tarot_Analizii.pbix` and refresh via **Home → Refresh**.

## 🔒 Security

- API keys live in `.env`, excluded from the repo via `.gitignore`.
- No plaintext keys anywhere in the code.
- `.env.example` is provided as a shareable template without real keys.

## 🖼️ Dashboard Preview

![Power BI Dashboard](ekran_goruntuleri/panel.png)

> The dashboard combines a product image gallery, Bestseller_Score ranking,
> a category slicer, and a last-updated timestamp.

## 🔮 Future Enhancements

- **Live API integration:** Switch to real market data via `etsy_toplayici.py`
  once Etsy Open API approval is granted (architecture already in place).
- **Trend time series:** Accumulate daily runs to track score changes over time
  per product/category.
- **Expanded category coverage:** More niches (posters, digital planners, occasion
  products) and automatic category discovery.
- **Scoring model refinement:** Calibrate weights against real sales outcomes;
  incorporate seasonal effects (holidays, special occasions).
- **Price recommendation engine:** Suggest an optimal price range based on
  competitor price distribution.
- **Automated reporting:** Scheduled PDF/email distribution of the dashboard.

## 🧠 Key Takeaways

- Reframing a problem under technical constraints and shipping a working alternative.
- Designing a meaningful scoring metric from raw signals (feature engineering).
- Integrating Python, Pandas, Excel, and Power BI into one end-to-end pipeline.
- Secure configuration (secret management) and clean, modular code.

---

*Bu proje eğitim ve portföy amaçlıdır. / This project is for educational and
portfolio purposes.*

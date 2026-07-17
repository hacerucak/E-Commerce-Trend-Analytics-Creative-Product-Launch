"""
simulasyon_ureteci.py
=====================================================================
  ⚠️  ÖNEMLİ / DÜRÜSTLÜK NOTU:
  Bu script GERÇEK Etsy verisi ÜRETMEZ. Etsy API erişimi kısıtlandığı
  için, projenin analitik ve görselleştirme katmanını uçtan uca
  gösterebilmek adına GERÇEKÇİ ŞEKİLDE SİMÜLE EDİLMİŞ (sentetik) veri
  üretir. Üretilen fiyatlar, favori sayıları ve mağaza metrikleri
  rastgeledir; gerçek pazar verisi değildir.

  Portföy/CV/GitHub'da bu proje sunulurken bu durum açıkça belirtilmelidir:
  "Etsy API kısıtlamaları nedeniyle gerçekçi simüle edilmiş verilerle ve
   özel olarak tasarlanmış bir Bestseller skorlama algoritmasıyla çalışır."
=====================================================================

Yapı olarak etsy_toplayici.py'nin mantığını taklit eder:
  * Aynı 10 sütunlu (geriye dönük uyumlu) çıktı yapısı.
  * Aynı logaritmik Bestseller_Score algoritması.
  * Aynı çıktı dosya adı (config.OUTPUT_FILE) -> Power BI bağlantısı bozulmaz.
"""

import time
import math
import random
import pandas as pd

import config  # OUTPUT_FILE ve (varsa) SEARCH_KEYWORDS buradan gelir


# --------------------------------------------------------------------------
# Simülasyon için gerçekçi kelime havuzları (kategoriye göre)
# --------------------------------------------------------------------------
GENEL_ONEKLER = ["Minimalist", "Modern", "Vintage", "Gothic", "Celestial",
                 "Mystical", "Handmade", "Gold Foil", "Holographic", "Watercolor",
                 "Boho", "Rustic", "Elegant", "Personalized", "Custom"]

GENEL_SONEKLER = ["with Guidebook", "for Beginners", "Gift Set", "with Velvet Bag",
                  "Luxury Edition", "Digital Download", "Set of 10", "Printable",
                  "Editable Template", "Handcrafted"]

# Anahtar kelimeye özel çekirdek isimler
KATEGORI_CEKIRDEK = {
    "tarot cards": ["Tarot Card Deck", "Oracle Cards", "Divination Deck",
                    "Rider Waite Tarot", "Pocket Tarot"],
    "birthday invitation": ["Birthday Invitation", "Party Invite",
                            "Kids Birthday Card", "Milestone Invitation"],
    "wedding card": ["Wedding Invitation", "Save the Date", "Wedding Suite",
                     "Bridal Card", "RSVP Card"],
    "birthday card": ["Birthday Card", "Greeting Card", "Funny Birthday Card"],
    "baby shower": ["Baby Shower Invitation", "Gender Reveal Card", "Nursery Print"],
}

# --------------------------------------------------------------------------
# GÖRSEL MODU — Power BI'da resmi gerçekten çekebilmek için iki seçenek:
#
#   "picsum" : İnternetten seed-tabanlı stabil placeholder görseli çeker.
#              Her ürüne benzersiz ama tutarlı bir görsel atanır.
#              (https://picsum.photos — yaygın, ücretsiz, stabil)
#
#   "local"  : Kendi görsellerini 'gorseller/' klasörüne koyarsın, script
#              yerel dosya yolu yazar. İnternet gerektirmez; Power BI
#              yerel dosyadan resmi kesin çeker. 403 riski YOKTUR.
#
# NOT: İnternet servisleri bazen erişim kısıtlar (403). Görsellerin Power
#      BI'da görünmezse "local" moduna geçmen en garantili yoldur.
# --------------------------------------------------------------------------
GORSEL_MODU = "picsum"   # "picsum" veya "local"

# local mod için: bu klasöre kendi görsellerini koy (1.jpg, 2.jpg, ...)
YEREL_GORSEL_KLASORU = "gorseller"
YEREL_GORSEL_SAYISI = 3   # gorseller/1.jpg ... gorseller/10.jpg

SAHTE_MAGAZALAR = ["MysticPaperCo", "GoldenLeafStudio", "TheCardNook",
                   "PaperWhimsy", "LunaDesignHouse", "InkAndPetal",
                   "VelvetCrowStudio", "HoneyBeePrints", "SageAndStone",
                   "WildFlowerPress"]

URUN_SAYISI_PER_KELIME = 50


def _cekirdek_sec(keyword: str) -> list[str]:
    """Kelimeye uygun çekirdek isim havuzunu döndürür; yoksa kelimeyi kullanır."""
    key = keyword.lower().strip()
    if key in KATEGORI_CEKIRDEK:
        return KATEGORI_CEKIRDEK[key]
    # Eşleşme yoksa kelimenin kendisini başlık çekirdeği yap
    return [keyword.title()]


import os

def _gorsel_sec(keyword: str, sira: int) -> str:
    """
    GORSEL_MODU'na göre bir görsel adresi döndürür.
      picsum -> internetten seed-tabanlı benzersiz görsel
      local  -> gorseller/ klasöründeki yerel bir dosyanın TAM yolu
    """
    if GORSEL_MODU == "local":
        # 1..YEREL_GORSEL_SAYISI arasında dönüşümlü dosya adı
        dosya_no = (sira % YEREL_GORSEL_SAYISI) + 1
        # Power BI yerel görsel için mutlak yol ister
        tam_yol = os.path.abspath(os.path.join(YEREL_GORSEL_KLASORU, f"{dosya_no}.jpg"))
        return tam_yol

    # Varsayılan: picsum — seed olarak kelime + sıra kullan (tutarlı + benzersiz)
    seed = f"{keyword.replace(' ', '')}{sira}"
    return f"https://picsum.photos/seed/{seed}/400/400"


def bir_kelime_uret(keyword: str, adet: int) -> list[dict]:
    """Tek bir anahtar kelime için 'adet' kadar gerçekçi simüle ürün üretir."""
    cekirdekler = _cekirdek_sec(keyword)
    now = time.time()
    kayitlar = []

    for i in range(adet):
        baslik = f"{random.choice(GENEL_ONEKLER)} {random.choice(cekirdekler)} {random.choice(GENEL_SONEKLER)}"
        fiyat = round(random.uniform(6.99, 59.99), 2)
        favori = random.randint(0, 3000)
        yorum = random.randint(5, 12000)          # mağaza toplam yorumu
        yas_gun = random.randint(15, 720)          # 15 gün - ~2 yıl
        created = now - (yas_gun * 24 * 60 * 60)

        kayitlar.append({
            "Search_Keyword": keyword,
            "Title": baslik,
            "Price": fiyat,
            "Image_URL": _gorsel_sec(keyword, i),
            "Shop_Name": random.choice(SAHTE_MAGAZALAR),
            "Shop_Review_Count": yorum,
            "Product_URL": f"https://www.etsy.com/listing/{random.randint(100000000, 999999999)}",
            "_num_favorers": favori,
            "_created": created,
        })
    return kayitlar


# --------------------------------------------------------------------------
# Bestseller_Score — etsy_toplayici.py ile AYNI algoritma
# --------------------------------------------------------------------------
def bestseller_skoru_ekle(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        df["Bestseller_Score"] = []
        return df

    now = time.time()
    yas_ay = ((now - df["_created"]) / (60 * 60 * 24 * 30)).clip(lower=1)
    favori = df["_num_favorers"].astype(float)
    yorum = df["Shop_Review_Count"].astype(float)
    favori_hiz = favori / yas_ay

    def normalize(seri: pd.Series) -> pd.Series:
        s = seri.apply(lambda x: math.log1p(max(x, 0)))
        rng = s.max() - s.min()
        if rng == 0:
            return pd.Series([50.0] * len(s), index=s.index)
        return (s - s.min()) / rng * 100

    n_favori = normalize(favori)
    n_yorum = normalize(yorum)
    n_hiz = normalize(favori_hiz)

    df["Bestseller_Score"] = (
        0.50 * n_favori +
        0.30 * n_hiz +
        0.20 * n_yorum
    ).round(1)
    return df


def kelimeleri_al() -> list[str]:
    """
    Kullanıcıdan dinamik olarak arama kelimelerini ister.
    Boş bırakılırsa config.SEARCH_KEYWORDS'e (yoksa varsayılana) düşer.
    """
    print("Aramak istediğin kelimeleri virgülle ayırarak gir.")
    print("Örnek: tarot cards, wedding card, birthday invitation")
    girdi = input("Kelimeler (boş = varsayılan): ").strip()

    if girdi:
        return [k.strip() for k in girdi.split(",") if k.strip()]

    # Boşsa config'ten oku, o da yoksa mantıklı bir varsayılan kullan
    varsayilan = getattr(config, "SEARCH_KEYWORDS", None) or ["tarot cards"]
    print(f"→ Varsayılan kullanılıyor: {', '.join(varsayilan)}")
    return varsayilan


def main():
    print("=" * 64)
    print("  SİMÜLASYON MODU — Gerçekçi Sentetik Etsy Verisi Üreteci")
    print("  ⚠️  Üretilen veriler GERÇEK DEĞİLDİR (simülasyondur).")
    print("=" * 64)

    kelimeler = kelimeleri_al()
    print("-" * 64)

    tum_kayitlar = []
    for keyword in kelimeler:
        print(f"🎲 '{keyword}' için {URUN_SAYISI_PER_KELIME} simüle ürün üretiliyor...")
        tum_kayitlar.extend(bir_kelime_uret(keyword, URUN_SAYISI_PER_KELIME))

    df = pd.DataFrame(tum_kayitlar)
    df = bestseller_skoru_ekle(df)
    df = df.drop(columns=[c for c in df.columns if c.startswith("_")])

    # --- Geriye dönük uyumluluk: eski .pbix raporunun beklediği sütunlar ---
    df["Ürün Adı"] = df["Title"]
    df["Fiyat"] = df["Price"]

    sutun_sirasi = [
        "Ürün Adı", "Fiyat",
        "Search_Keyword", "Title", "Price", "Bestseller_Score",
        "Image_URL", "Shop_Name", "Shop_Review_Count", "Product_URL",
    ]
    df = df[sutun_sirasi]
    df = df.sort_values("Bestseller_Score", ascending=False).reset_index(drop=True)

    # --- SonGuncelleme tablosu (eski .pbix'teki "Son Güncelleme Zamanı" kartı için) ---
    # Eski rapor 'SonGuncelleme' adlı ayrı bir tablodaki 'Güncelleme Tarihi'
    # sütununa bağlıydı. Onu ikinci bir Excel sayfası olarak yazıyoruz ki
    # kart hiç bozulmadan yeniden bağlansın.
    guncelleme_df = pd.DataFrame({
        "Güncelleme Tarihi": [time.strftime("%d.%m.%Y %H:%M:%S")]
    })

    # İki sayfayı tek Excel dosyasına yaz:
    #   Sheet1        -> ürün verisi (ana tablo)
    #   SonGuncelleme -> güncelleme zaman damgası
    with pd.ExcelWriter(config.OUTPUT_FILE, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Sheet1", index=False)
        guncelleme_df.to_excel(writer, sheet_name="SonGuncelleme", index=False)

    print("-" * 64)
    print(f"🎉 BAŞARILI! {len(df)} simüle ürün '{config.OUTPUT_FILE}' dosyasına yazıldı.")
    print(f"   Kategoriler: {', '.join(kelimeler)}")
    print(f"   En yüksek skorlu: {df.iloc[0]['Title'][:55]} "
          f"(skor: {df.iloc[0]['Bestseller_Score']})")
    print("\n   Not: Bu bir simülasyon çıktısıdır; gerçek Etsy verisi değildir.")


if __name__ == "__main__":
    main()

"""
etsy_toplayici.py
-----------------
Etsy resmi Open API v3 üzerinden, birden fazla anahtar kelime için
ürün verisi toplar ve Power BI'a hazır bir Excel dosyasına yazar.

Öne çıkanlar:
  * Anahtarlar .env dosyasından gelir (config.py aracılığıyla) — kodda gizli bilgi yok.
  * Dinamik çoklu-kelime araması (SEARCH_KEYWORDS).
  * includes=Images,Shop ile tek istekte görsel + mağaza bilgisi.
  * Bestseller_Score: gerçek API verilerinden türetilen kendi sıralama metriğimiz.
  * Sağlam hata yönetimi: eksik alanlar, rate limit (429), yetki hataları vb.

NOT: Bu script hiçbir bot korumasını aşmaz. Yalnızca Etsy'nin sana açık şekilde
     sunduğu resmi API uç noktalarını kullanır.
"""

import time
import math
import requests
import pandas as pd

import config


# --------------------------------------------------------------------------
# 1) API'ye tek bir anahtar kelime için istek atan yardımcı fonksiyon
# --------------------------------------------------------------------------
def anahtar_kelime_ara(keyword: str) -> list[dict]:
    """
    Verilen anahtar kelime için aktif listelemeleri çeker.
    includes=Images,Shop ile görsel ve mağaza bilgisini aynı yanıtta alır.
    Ham 'results' listesini (dict listesi) döndürür.
    """
    url = f"{config.BASE_URL}/listings/active"
    headers = {"x-api-key": config.api_anahtari_al()}
    params = {
        "keywords": keyword,
        "limit": config.RESULTS_PER_KEYWORD,
        "includes": "Images,Shop",   # görsel + mağaza tek istekte
    }

    try:
        resp = requests.get(url, headers=headers, params=params, timeout=30)
    except requests.exceptions.RequestException as e:
        print(f"   ⚠️  Ağ hatası ('{keyword}'): {e}")
        return []

    # --- Durum kodu yönetimi ---
    if resp.status_code == 200:
        return resp.json().get("results", [])

    if resp.status_code == 429:
        # Rate limit — kısa bir bekleyip bir kez daha dene
        print(f"   ⏳ Rate limit ('{keyword}'). 5 sn bekleniyor, tekrar denenecek...")
        time.sleep(5)
        retry = requests.get(url, headers=headers, params=params, timeout=30)
        if retry.status_code == 200:
            return retry.json().get("results", [])
        print(f"   ❌ Tekrar denemede de başarısız: {retry.status_code}")
        return []

    if resp.status_code in (401, 403):
        print(f"   ❌ Yetki hatası ({resp.status_code}). API anahtarın onaylı mı? "
              f"Bu uç noktaya erişimin var mı?")
        return []

    print(f"   ❌ Beklenmeyen hata ('{keyword}'): {resp.status_code} — {resp.text[:150]}")
    return []


# --------------------------------------------------------------------------
# 2) Ham API kaydını, bizim 8 sütunlu temiz yapımıza dönüştürür
# --------------------------------------------------------------------------
def kaydi_ayikla(item: dict, keyword: str) -> dict:
    """
    Tek bir ham listeleme kaydından ihtiyacımız olan alanları güvenli şekilde süzer.
    Eksik alanlar için makul varsayılanlar kullanır (KeyError fırlatmaz).
    """
    # --- Fiyat: Etsy fiyatı {amount, divisor} yapısında verir ---
    price_obj = item.get("price") or {}
    amount = price_obj.get("amount")
    divisor = price_obj.get("divisor") or 100
    if amount is not None and divisor:
        price = round(amount / divisor, 2)
    else:
        price = None

    # --- Görsel URL: includes=Images ile 'images' listesi gelir ---
    image_url = None
    images = item.get("images") or []
    if images:
        # En büyük boy alanı varsa onu, yoksa ilk bulduğunu al
        ilk = images[0]
        image_url = (ilk.get("url_fullxfull")
                     or ilk.get("url_570xN")
                     or ilk.get("url"))

    # --- Mağaza bilgisi: includes=Shop ile 'shop' objesi gelir ---
    shop = item.get("shop") or {}
    shop_name = shop.get("shop_name")
    shop_review_count = shop.get("review_count", 0) or 0

    return {
        "Search_Keyword": keyword,
        "Title": item.get("title", "").strip(),
        "Price": price,
        "Image_URL": image_url,
        "Shop_Name": shop_name,
        "Shop_Review_Count": shop_review_count,
        "Product_URL": item.get("url"),
        # Skor için ham metrikleri geçici olarak taşıyoruz (sonra düşürülecek)
        "_num_favorers": item.get("num_favorers", 0) or 0,
        "_created": item.get("created_timestamp") or item.get("original_creation_timestamp") or 0,
    }


# --------------------------------------------------------------------------
# 3) Türetilmiş Bestseller_Score — kendi sıralama metriğimiz
# --------------------------------------------------------------------------
def bestseller_skoru_ekle(df: pd.DataFrame) -> pd.DataFrame:
    """
    Etsy'nin hazır 'Bestseller' rozeti API'de olmadığı için,
    gerçek verilerden kendi skorumuzu türetiyoruz.

    Mantık (0-100 arası normalize edilmiş skor):
      * Favori sayısı (num_favorers): talebin ana göstergesi.
      * Mağaza yorum sayısı (review_count): satıcı güveni / hacmi.
      * Listeleme yaşı: eski bir üründe biriken favori, yeni bir üründekinden
        daha kolay toplanmıştır — bu yüzden 'favori / ay' oranına da bakıyoruz
        ki yeni ama hızlı yükselen ürünler cezalandırılmasın.

    Bu ağırlıklar bilinçli bir tasarım tercihidir; istediğin gibi ayarlayabilirsin.
    """
    if df.empty:
        df["Bestseller_Score"] = []
        return df

    now = time.time()

    # Listeleme yaşını AY cinsinden hesapla (en az ~1 ay kabul et ki bölme patlamasın)
    yas_ay = ((now - df["_created"]) / (60 * 60 * 24 * 30)).clip(lower=1)

    favori = df["_num_favorers"].astype(float)
    yorum = df["Shop_Review_Count"].astype(float)
    favori_hiz = favori / yas_ay   # aylık favori kazanma hızı

    def normalize(seri: pd.Series) -> pd.Series:
        # log dönüşümü: birkaç dev mağazanın skoru domine etmesini engeller
        s = seri.apply(lambda x: math.log1p(max(x, 0)))
        rng = s.max() - s.min()
        if rng == 0:
            return pd.Series([50.0] * len(s), index=s.index)  # hepsi eşitse nötr
        return (s - s.min()) / rng * 100

    n_favori = normalize(favori)
    n_yorum = normalize(yorum)
    n_hiz = normalize(favori_hiz)

    # Ağırlıklar: talep %50, ivme %30, mağaza gücü %20
    df["Bestseller_Score"] = (
        0.50 * n_favori +
        0.30 * n_hiz +
        0.20 * n_yorum
    ).round(1)

    return df


# --------------------------------------------------------------------------
# 4) Ana akış
# --------------------------------------------------------------------------
def main():
    print("=" * 60)
    print("Etsy Dinamik Ürün & Rakip Analiz Toplayıcısı")
    print("=" * 60)
    print(f"Aranacak kelimeler : {', '.join(config.SEARCH_KEYWORDS)}")
    print(f"Kelime başına limit: {config.RESULTS_PER_KEYWORD}")
    print(f"Çıktı dosyası      : {config.OUTPUT_FILE}")
    print("-" * 60)

    tum_kayitlar = []

    for keyword in config.SEARCH_KEYWORDS:
        print(f"🔎 '{keyword}' aranıyor...")
        ham_sonuclar = anahtar_kelime_ara(keyword)
        print(f"   → {len(ham_sonuclar)} ham kayıt alındı.")

        for item in ham_sonuclar:
            tum_kayitlar.append(kaydi_ayikla(item, keyword))

        # API'ye nazik davran: kelimeler arası kısa bekleme
        time.sleep(1)

    if not tum_kayitlar:
        print("\n❌ Hiç veri toplanamadı. Olası nedenler:")
        print("   • API anahtarın henüz onaylanmamış olabilir (24-48 saat).")
        print("   • Bu uç noktaya erişim iznin olmayabilir.")
        print("   • .env dosyasındaki anahtarlar hatalı olabilir.")
        print("   İpucu: önce ping_test.py ile anahtarını doğrula.")
        return

    # DataFrame'e dönüştür ve skoru ekle
    df = pd.DataFrame(tum_kayitlar)
    df = bestseller_skoru_ekle(df)

    # Geçici (_ ile başlayan) yardımcı sütunları düşür
    df = df.drop(columns=[c for c in df.columns if c.startswith("_")])

    # --- Eski Power BI raporuyla GERİYE DÖNÜK UYUMLULUK ---
    # Mevcut .pbix raporundaki grafik ve kartlar "Ürün Adı" ve "Fiyat"
    # sütunlarına bağlı. Bu sütunları yeni verilerden kopyalayarak ekliyoruz;
    # böylece eski görseller hiç bozulmadan çalışmaya devam eder,
    # yeni sütunlar da (Bestseller_Score, Image_URL...) tabloya eklenir.
    df["Ürün Adı"] = df["Title"]
    df["Fiyat"] = df["Price"]

    # Sütun sırasını sabitle: önce eski uyumlu sütunlar, sonra yeni sütunlar
    sutun_sirasi = [
        "Ürün Adı", "Fiyat",                       # <- eski raporun beklediği isimler
        "Search_Keyword", "Title", "Price", "Bestseller_Score",
        "Image_URL", "Shop_Name", "Shop_Review_Count", "Product_URL",
    ]
    df = df[sutun_sirasi]

    # Skora göre büyükten küçüğe sırala
    df = df.sort_values("Bestseller_Score", ascending=False).reset_index(drop=True)

    # SonGuncelleme tablosu (eski .pbix'teki "Son Güncelleme Zamanı" kartı için)
    guncelleme_df = pd.DataFrame({
        "Güncelleme Tarihi": [time.strftime("%d.%m.%Y %H:%M:%S")]
    })

    # İki sayfalı Excel: Sheet1 (veri) + SonGuncelleme (zaman damgası)
    with pd.ExcelWriter(config.OUTPUT_FILE, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Sheet1", index=False)
        guncelleme_df.to_excel(writer, sheet_name="SonGuncelleme", index=False)

    print("-" * 60)
    print(f"🎉 BAŞARILI! Toplam {len(df)} ürün '{config.OUTPUT_FILE}' dosyasına yazıldı.")
    print(f"   En yüksek skorlu ürün: {df.iloc[0]['Title'][:50]} "
          f"(skor: {df.iloc[0]['Bestseller_Score']})")


if __name__ == "__main__":
    main()

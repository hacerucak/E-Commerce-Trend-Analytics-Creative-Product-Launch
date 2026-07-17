"""
config.py
---------
Tüm ayarları ve gizli anahtarları .env dosyasından okuyan merkezi modül.
Kodun hiçbir yerinde API anahtarı düz metin olarak yazılmaz; her şey buradan gelir.

ÖNEMLİ TASARIM NOTU:
  API anahtarları IMPORT anında zorunlu DEĞİLDİR. Böylece simülasyon scripti
  (gerçek API'ye bağlanmayan) anahtar olmadan da çalışır. Anahtarlar yalnızca
  gerçek API çağrısı yapan etsy_toplayici.py 'api_anahtari_al()' çağırdığında
  kontrol edilir.
"""

import os
from dotenv import load_dotenv

# .env dosyasını yükle (bu dosyayla aynı klasörde aranır)
load_dotenv()


# --- Opsiyonel ayarlar (varsayılanlı) — anahtar GEREKTİRMEZ ---
_raw_keywords = os.getenv("SEARCH_KEYWORDS", "tarot cards")
SEARCH_KEYWORDS = [k.strip() for k in _raw_keywords.split(",") if k.strip()]

RESULTS_PER_KEYWORD = int(os.getenv("RESULTS_PER_KEYWORD", "100"))
# Etsy tek istekte en fazla 100 sonuç döndürür
RESULTS_PER_KEYWORD = max(1, min(RESULTS_PER_KEYWORD, 100))

OUTPUT_FILE = os.getenv("OUTPUT_FILE", "etsy_tarot_verileri.xlsx")

# Etsy API taban adresi
BASE_URL = "https://api.etsy.com/v3/application"


# --- Gizli anahtarlar — yalnızca GEREKTİĞİNDE kontrol edilir ---
def _oku(anahtar: str) -> str:
    """Bir ayarı okur; yoksa/doldurulmamışsa anlaşılır bir hata verir."""
    deger = os.getenv(anahtar)
    if not deger or deger.strip() == "" or deger.startswith("buraya_"):
        raise ValueError(
            f"'{anahtar}' ayarı .env dosyasında tanımlı değil ya da doldurulmamış.\n"
            f"Lütfen .env dosyanı açıp '{anahtar}' değerini gir.\n"
            f"(Not: Bu yalnızca GERÇEK API sürümü için gerekir; "
            f"simülasyon scripti anahtar olmadan çalışır.)"
        )
    return deger.strip()


def api_anahtari_al() -> str:
    """
    Gerçek API çağrısı için 'keystring:secret' formatında birleşik anahtar döndürür.
    Yalnızca etsy_toplayici.py bunu çağırır; simülasyon scripti çağırmaz.
    """
    key = _oku("ETSY_API_KEY")
    secret = _oku("ETSY_SHARED_SECRET")
    return f"{key}:{secret}"

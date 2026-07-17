"""
ping_test.py
------------
Ana scripti çalıştırmadan önce API anahtarının aktif olup olmadığını doğrular.
200 ve içinde application_id dönerse anahtarın hazır demektir.
"""

import requests
import config


def main():
    url = f"{config.BASE_URL}/openapi-ping"
    headers = {"x-api-key": config.api_anahtari_al()}

    print("Etsy API bağlantısı test ediliyor...")
    try:
        resp = requests.get(url, headers=headers, timeout=15)
    except requests.exceptions.RequestException as e:
        print(f"❌ Ağ hatası: {e}")
        return

    if resp.status_code == 200:
        print(f"✅ Anahtar aktif! Yanıt: {resp.json()}")
    elif resp.status_code == 403:
        print("⏳ Anahtar henüz onaylanmamış olabilir (genelde 24-48 saat).")
    else:
        print(f"❌ Hata: {resp.status_code} — {resp.text[:200]}")


if __name__ == "__main__":
    main()

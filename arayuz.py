"""
Akademik Uzmanlık Ağı — web arayüzünü açar.

    python arayuz.py                          # arayüzü tarayıcıda açar
    python arayuz.py akademisyenler_temiz.csv # başka bir veri dosyasıyla yeniden üretip açar
    python arayuz.py --yenile                 # verileri ve çizimleri baştan üretip açar

Arayüz docs/ klasöründeki sabit bir web sayfasıdır; sunucu gerekmez.
GitHub Pages'te de aynı klasör yayınlanır. Veriler (docs/veri.js) yoksa,
veri dosyası daha yeniyse ya da başka bir dosya verildiyse önce
site_olustur.py çalıştırılarak üretilir.
"""

import os
import sys
import webbrowser
from pathlib import Path

import site_olustur

KLASOR = Path(__file__).resolve().parent
SAYFA = KLASOR / "docs" / "index.html"
VERI_JS = KLASOR / "docs" / "veri.js"


def yeniden_uretilmeli(veri_dosyasi, verildi):
    if "--yenile" in sys.argv or verildi or not VERI_JS.exists():
        return True
    kaynak = KLASOR / veri_dosyasi
    return kaynak.exists() and kaynak.stat().st_mtime > VERI_JS.stat().st_mtime


def main():
    argumanlar = [a for a in sys.argv[1:] if not a.startswith("--")]
    veri_dosyasi = argumanlar[0] if argumanlar else "akademisyenler_temiz.json"
    os.chdir(KLASOR)                       # göreli yollar her yerden çalışsın

    if yeniden_uretilmeli(veri_dosyasi, bool(argumanlar)):
        cizimler_var = (KLASOR / "docs" / "gorseller").is_dir() and any((KLASOR / "docs" / "gorseller").glob("*.png"))
        tam = "--yenile" in sys.argv or bool(argumanlar) or not cizimler_var
        if not site_olustur.olustur(veri_dosyasi, gorseller=tam):
            return 1

    print(f"Arayüz açılıyor: {SAYFA}")
    if not webbrowser.open(SAYFA.as_uri()):
        print("Tarayıcı açılamadı. Bu dosyayı tarayıcıda açın:", SAYFA)
    return 0


if __name__ == "__main__":
    sys.exit(main())

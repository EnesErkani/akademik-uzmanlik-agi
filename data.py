"""
Veri katmanı: JSON / CSV dosyasından akademisyenleri okur, eksik ya da hatalı
satırları raporlar ve çalışma alanlarını normalize eder.
"""

import csv
import json
import os

from models import Akademisyen
from normalizasyon import alanlari_normalize_et


def _alanlari_temizle(ham):
    """Alan bilgisini listeye çevirir. JSON'da liste, CSV'de 'A|B|C' metni gelir."""
    if ham is None:
        return []
    if isinstance(ham, str):
        parcalar = ham.split("|")
    elif isinstance(ham, list):
        parcalar = ham
    else:
        return []
    sonuc = []
    for p in parcalar:
        if isinstance(p, str) and p.strip():
            sonuc.append(p.strip())
    return sonuc


def _satiri_cevir(kayit):
    """Tek bir ham kaydı Akademisyen nesnesine çevirir; sorun varsa ValueError."""
    if not isinstance(kayit, dict):
        raise ValueError("satır bir kayıt (sözlük) değil")

    ad = kayit.get("ad_soyad")
    uni = kayit.get("universite_tr")
    unvan = kayit.get("unvan")

    if not isinstance(ad, str) or not ad.strip():
        raise ValueError("ad_soyad eksik")
    if not isinstance(uni, str) or not uni.strip():
        raise ValueError("universite_tr eksik")

    alanlar = _alanlari_temizle(kayit.get("calisma_alanlari"))
    if not alanlar:
        raise ValueError("calisma_alanlari eksik veya boş")

    if not isinstance(unvan, str):
        unvan = ""

    return Akademisyen(ad.strip(), unvan.strip(), uni.strip(), alanlar)


def _json_oku(yol):
    with open(yol, encoding="utf-8") as f:
        veri = json.load(f)
    if not isinstance(veri, list):
        raise ValueError("JSON dosyasının en dışı bir liste olmalı")
    return veri


def _csv_oku(yol):
    # utf-8-sig: Excel'in eklediği BOM karakterini de temizler
    with open(yol, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def veri_oku(yol, normalize=True, sessiz=False):
    """Dosyayı okur; (akademisyenler, hatalar) döndürür.

    hatalar: [(satır_no, sebep), ...]. Dosya hiç okunamazsa boş liste ve
    satır_no=0 olan tek bir hata döner; program çökmez.
    """
    akademisyenler = []
    hatalar = []

    uzanti = os.path.splitext(yol)[1].lower()
    try:
        if uzanti == ".json":
            kayitlar = _json_oku(yol)
        elif uzanti == ".csv":
            kayitlar = _csv_oku(yol)
        else:
            print(f"[HATA] Desteklenmeyen dosya türü: {uzanti} (.json veya .csv olmalı)")
            return [], [(0, "desteklenmeyen dosya türü")]
    except FileNotFoundError:
        print(f"[HATA] Dosya bulunamadı: {yol}")
        return [], [(0, "dosya bulunamadı")]
    except (json.JSONDecodeError, ValueError, UnicodeDecodeError, csv.Error) as e:
        print(f"[HATA] Dosya okunamadı: {e}")
        return [], [(0, f"dosya okunamadı: {e}")]

    gorulen = {}                       # ad (küçük harf) -> üniversite
    for no, kayit in enumerate(kayitlar, start=1):
        try:
            h = _satiri_cevir(kayit)
        except ValueError as e:
            hatalar.append((no, str(e)))
            continue
        anahtar = h.ad.lower()
        if anahtar in gorulen:
            if gorulen[anahtar] == h.universite:
                hatalar.append((no, f"tekrarlı kayıt: {h.ad} ({h.universite})"))
                continue
            # Aynı ad, farklı üniversite: graf düğümleri karışmasın diye ayırt et
            h.ad = f"{h.ad} ({h.universite})"
            hatalar.append((no, f"aynı ad başka üniversitede de var, '{h.ad}' olarak eklendi"))
        gorulen[h.ad.lower()] = h.universite
        akademisyenler.append(h)

    norm = alanlari_normalize_et(akademisyenler) if normalize else None
    if not sessiz:
        _rapor_yaz(len(kayitlar), akademisyenler, hatalar, norm)
    return akademisyenler, hatalar


def _rapor_yaz(toplam, akademisyenler, hatalar, norm=None):
    print(f"Okunan kayıt: {toplam} | geçerli: {len(akademisyenler)} | hatalı: {len(hatalar)}")
    for no, sebep in hatalar:
        print(f"  [UYARI] satır {no}: {sebep}")
    if norm:
        print(f"Alan normalizasyonu: {norm['once']} farklı yazım -> {norm['sonra']} alan "
              f"({len(norm['birlesenler'])} alan birden çok yazımdan birleştirildi)")


if __name__ == "__main__":
    import sys
    yol = sys.argv[1] if len(sys.argv) > 1 else "akademisyenler_temiz.json"
    liste, hatali = veri_oku(yol)
    if liste:
        print("İlk kayıt:", liste[0])
        print("Üniversite sayısı:", len({a.universite for a in liste}))

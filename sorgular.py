"""
Sorgular (proje tanımı 4.2): temel sorgular ve 6–10 numaralı sorgular.
1–5 arası graf algoritmaları algoritmalar.py içindedir.

Bütün fonksiyonlar bir AkademikAg nesnesi alır ve düz Python verisi
(liste / sözlük) döndürür; ekrana yazma işi main.py'dedir.
"""

import math
import re

from graflar import jaccard
from hiyerarsi import ANAHTAR_KELIMELER, AlanHiyerarsisi
from normalizasyon import alan_anahtari


# ---------------------------------------------------------------- 1. Temel sorgular
def alandaki_hocalar(ag, alan):
    """Bir alanda çalışan akademisyenler: [(ad, üniversite), ...]"""
    komsular = ag.g_aa.neighbors(("alan", alan))
    liste = [(d[1], ag.kisiler[d[1]].universite) for d in komsular if d[0] == "kisi"]
    return sorted(liste)


def hocanin_alanlari(ag, ad):
    """Bir akademisyenin alanları (alfabetik)."""
    return sorted(d[1] for d in ag.g_aa.neighbors(("kisi", ad)))


def universitedeki_hocalar(ag, uni):
    """Bir üniversitedeki akademisyenler: [(ad, unvan, alan_sayısı), ...]"""
    return sorted((h.ad, h.unvan, len(h.alanlar)) for h in ag.universiteler.get(uni, []))


# ---------------------------------------------------------------- 6. Güçlü alanlar
def universite_guclu_alanlar(ag, uni, n=5):
    """Üniversite–Alan grafında üniversitenin en ağır kenarları: [(alan, kişi_sayısı)]"""
    komsular = ag.g_ua.neighbors(("uni", uni))
    liste = [(d[1], w) for d, w in komsular.items()]
    liste.sort(key=lambda x: (-x[1], x[0]))
    return liste[:n]


def tum_universiteler_guclu_alanlar(ag, n=5):
    return {uni: universite_guclu_alanlar(ag, uni, n) for uni in sorted(ag.universiteler)}


# ---------------------------------------------------------------- 7. Benzer üniversiteler
def _kosinus(p, q):
    """İki {alan: ağırlık} profilinin kosinüs benzerliği."""
    ortak = set(p) & set(q)
    pay = sum(p[a] * q[a] for a in ortak)
    if pay == 0:
        return 0.0
    np_ = math.sqrt(sum(v * v for v in p.values()))
    nq = math.sqrt(sum(v * v for v in q.values()))
    return pay / (np_ * nq)


def benzer_universiteler(ag, n=10, olcu="jaccard"):
    """Alan profili en çok benzeyen üniversite çiftleri.

    Her üniversitenin profili Üniversite–Alan grafındaki kenar ağırlıklarıdır
    ({alan: o alandaki kişi sayısı}). İki ölçü hesaplanır:
      - alan kümelerinin Jaccard benzerliği (hangi alanlar ortak),
      - ağırlıklı profillerin kosinüs benzerliği (alanlara kaç kişiyle
        yatırım yapıldığı; kadro büyüklüğünden etkilenmez).
    Sıralama `olcu` ile seçilir: "jaccard" (varsayılan) ya da "kosinus".
    Dönüş: [(uni1, uni2, jaccard, kosinüs, ortak_alan_sayısı), ...]
    """
    profiller = {}
    for uni in ag.universiteler:
        profiller[uni] = {d[1]: w for d, w in ag.g_ua.neighbors(("uni", uni)).items()}
    unis = sorted(profiller)
    sonuc = []
    for i in range(len(unis)):
        for j in range(i + 1, len(unis)):
            p, q = profiller[unis[i]], profiller[unis[j]]
            sonuc.append((unis[i], unis[j], jaccard(set(p), set(q)), _kosinus(p, q),
                          len(set(p) & set(q))))
    sira = 2 if olcu == "jaccard" else 3
    sonuc.sort(key=lambda x: (-x[sira], -x[4], x[0], x[1]))
    return sonuc[:n]


# ---------------------------------------------------------------- 8. İşbirliği önerisi
def isbirligi_onerileri(ag, n=10, en_az_ortak=2):
    """Farklı üniversitelerdeki en benzer akademisyen çiftleri.

    Benzerlik grafının kenarları gezilir, aynı üniversitedeki çiftler atlanır.
    Tek ortak alanı olan ve bu yüzden 1.0 çıkan küçük profilli çiftlerin
    listeyi doldurmaması için en az `en_az_ortak` ortak alan şartı aranır.
    Dönüş: [(ad1, uni1, ad2, uni2, jaccard, ortak_alanlar), ...]
    """
    sonuc = []
    for (_, a), (_, b), w in ag.g_benzerlik.edges():
        ha, hb = ag.kisiler[a], ag.kisiler[b]
        if ha.universite == hb.universite:
            continue
        ortak = ha.alanlar & hb.alanlar
        if len(ortak) < en_az_ortak:
            continue
        if a > b:
            ha, hb = hb, ha
        sonuc.append((ha.ad, ha.universite, hb.ad, hb.universite, w, sorted(ortak)))
    sonuc.sort(key=lambda x: (-x[4], -len(x[5]), x[0], x[2]))
    return sonuc[:n]


# ---------------------------------------------------------------- 9. Nadir alanlar
def nadir_alanlar(ag, en_fazla_uni=2):
    """Yalnızca 1 veya 2 üniversitede çalışılan alanlar.

    Üniversite–Alan grafında bir alan düğümünün derecesi, o alanın kaç
    farklı üniversitede çalışıldığıdır.
    Dönüş: {üniversite_sayısı: [(alan, [üniversiteler], kişi_sayısı), ...]}
    """
    sonuc = {k: [] for k in range(1, en_fazla_uni + 1)}
    for d in ag.g_ua.nodes():
        if d[0] != "alan":
            continue
        derece = ag.g_ua.degree(d)
        if derece <= en_fazla_uni:
            komsu = ag.g_ua.neighbors(d)
            unis = sorted(u[1] for u in komsu)
            kisi = sum(komsu.values())
            sonuc[derece].append((d[1], unis, kisi))
    for k in sonuc:
        sonuc[k].sort()
    return sonuc


# ---------------------------------------------------------------- 10. Danışman önerisi
def _kelime_icinde(aranan, metin):
    return re.search(r"(?<![a-z0-9])" + re.escape(aranan) + r"(?![a-z0-9])", metin) is not None


def ilgi_eslesen_alanlar(ilgi, alanlar):
    """Kullanıcının yazdığı bir ilgi alanına doğrudan uyan veri alanları.

    Eşleşme: aynı anahtar, ya da ilginin alan adında bütün kelime olarak
    geçmesi ("machine learning" -> "Machine Learning in Healthcare"),
    ya da kelime kümelerinin Jaccard benzerliğinin 0.5 ve üstü olması.
    """
    k = alan_anahtari(ilgi)
    if not k:
        return set()
    k_kelime = set(k.split())
    sonuc = set()
    for alan in alanlar:
        ak = alan_anahtari(alan)
        if ak == k or _kelime_icinde(k, ak) or jaccard(k_kelime, set(ak.split())) >= 0.5:
            sonuc.add(alan)
    return sonuc


def ilgi_kategorileri(ilgi, hiyerarsi):
    """İlginin denk geldiği hiyerarşi kategorileri (ad ya da anahtar kelime eşleşmesi)."""
    k = alan_anahtari(ilgi)
    if not k:
        return set()
    sonuc = set()
    for kat in hiyerarsi.kategoriler():
        kk = alan_anahtari(kat)
        if kk == k or _kelime_icinde(k, kk):
            sonuc.add(kat)
        elif k in (x.strip() for x in ANAHTAR_KELIMELER.get(kat, [])):
            sonuc.add(kat)
    return sonuc


def danisman_onerisi(ag, ilgiler, n=10, universite=None, hiyerarsi=None):
    """Kullanıcının ilgi alanlarına göre akademisyenleri skorlayıp sıralar.

    Her ilgi için:
      - doğrudan eşleşen alanlardan birinde çalışıyorsa       -> 1.0
      - yalnızca hiyerarşide alt alan olarak eşleşiyorsa       -> 0.5
      - hiç eşleşmiyorsa                                       -> 0
    kapsama = bu puanların ortalaması  (ilgilerin ne kadarı karşılanıyor)
    odak    = hocanın alanlarından ilgilerle eşleşenlerin oranı
    skor    = 0.7 * kapsama + 0.3 * odak

    `universite` verilirse sonuçlar o üniversiteyle sınırlanır.
    Dönüş: (sonuçlar, eşleşme_bilgisi)
        sonuçlar: [(skor, ad, üniversite, [eşleşen alanlar]), ...]
        eşleşme_bilgisi: {ilgi: (doğrudan_alan_sayısı, hiyerarşi_alan_sayısı, kategoriler)}
    """
    if hiyerarsi is None:
        hiyerarsi = AlanHiyerarsisi(ag.alanlar)

    ilgiler = [i.strip() for i in ilgiler if i and i.strip()]
    eslesme = {}
    dogrudan, dolayli = {}, {}
    for ilgi in ilgiler:
        d = ilgi_eslesen_alanlar(ilgi, ag.alanlar)
        katlar = ilgi_kategorileri(ilgi, hiyerarsi)
        h = set()
        for kat in katlar:
            h |= hiyerarsi.kategori_alanlari(kat)
        h -= d
        dogrudan[ilgi], dolayli[ilgi] = d, h
        eslesme[ilgi] = (len(d), len(h), sorted(katlar))

    if not ilgiler:
        return [], eslesme
    tum_eslesen = set().union(*dogrudan.values(), *dolayli.values())

    adaylar = ag.akademisyenler
    if universite:
        adaylar = ag.universiteler.get(universite, [])

    sonuc = []
    for h in adaylar:
        puanlar = []
        for ilgi in ilgiler:
            if h.alanlar & dogrudan[ilgi]:
                puanlar.append(1.0)
            elif h.alanlar & dolayli[ilgi]:
                puanlar.append(0.5)
            else:
                puanlar.append(0.0)
        kapsama = sum(puanlar) / len(puanlar)
        if kapsama == 0:
            continue
        eslesen = sorted(h.alanlar & tum_eslesen)
        odak = len(eslesen) / len(h.alanlar)
        skor = 0.7 * kapsama + 0.3 * odak
        sonuc.append((round(skor, 4), h.ad, h.universite, eslesen))

    sonuc.sort(key=lambda x: (-x[0], x[1]))
    return sonuc[:n], eslesme

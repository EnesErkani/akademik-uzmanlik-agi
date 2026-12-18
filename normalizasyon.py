"""
Çalışma alanı (keyword) normalizasyonu.

OpenAlex ve bölüm sayfalarından gelen alan adları aynı kavram için farklı
yazımlar içerebiliyor:
    "Data Mining"  /  "data mining"
    "Natural Language Processing (NLP)"  /  "Natural Language Processing"
    "Distributed Computing."  (sonda nokta)
    "Edcuational Technology Systems"  (yazım hatası)

Bu modül her alan için bir "anahtar" üretir; anahtarı aynı olan yazımlar tek
bir alanda birleştirilir. Birleşen alanın görünen adı, veride en çok kullanılan
yazım olarak seçilir (eşitlikte büyük harfle başlayan yazım tercih edilir).
"""

import re
from collections import Counter, defaultdict

# Açık yazım hataları -> doğru yazım (anahtar düzeyinde, küçük harfle)
YAZIM_DUZELTME = {
    "edcuational technology systems": "Educational Technology Systems",
    "high perfomance computing": "High Performance Computing",
    "computer aritmetic": "Computer Arithmetic",
}

# Aynı kavramın farklı adları -> tek ad
ES_ANLAMLI = {
    "ai": "Artificial Intelligence",
    "cyber security": "Cybersecurity",
    "bigdata analysis": "Big Data Analysis",
}


def alan_anahtari(metin):
    """Bir alan adını karşılaştırma anahtarına çevirir.

    - baştaki/sondaki boşluk ve sondaki nokta silinir,
    - parantez içindeki kısaltma silinir: "NLP (NLP)" -> "nlp",
    - birden çok boşluk teke indirilir, her şey küçük harfe çevrilir.
    """
    s = metin.strip().rstrip(".").strip()
    s = re.sub(r"\s*\([^)]*\)\s*", " ", s)      # "(NLP)", "(LLM)" vb.
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def _parcala(alan):
    """'A. B. C.' gibi tek hücreye yazılmış birden çok alanı ayırır."""
    if ". " in alan.strip().rstrip("."):
        return [p for p in (x.strip() for x in alan.split(". ")) if p]
    return [alan]


def _gorunen_ad_sec(yazimlar):
    """En sık kullanılan yazımı seçer; eşitlikte büyük harfle başlayanı."""
    return max(yazimlar.items(),
               key=lambda kv: (kv[1], kv[0][:1].isupper(), sum(c.isupper() for c in kv[0])))[0]


def alanlari_normalize_et(akademisyenler):
    """Tüm akademisyenlerin alanlarını yerinde normalize eder.

    İki geçişli çalışır: önce bütün veride hangi yazımın ne kadar
    kullanıldığı sayılır, sonra her alan seçilen görünen ada çevrilir.
    Geriye bir rapor sözlüğü döner.
    """
    yazimlar = defaultdict(Counter)            # anahtar -> {yazım: adet}
    oncesi = set()

    def anahtar_ve_yazim(ham):
        k = alan_anahtari(ham)
        if k in YAZIM_DUZELTME:
            dogru = YAZIM_DUZELTME[k]
            return alan_anahtari(dogru), dogru
        if k in ES_ANLAMLI:
            hedef = ES_ANLAMLI[k]
            return alan_anahtari(hedef), hedef
        return k, ham.strip().rstrip(".").strip()

    # 1. geçiş: yazımları say
    for h in akademisyenler:
        for ham in h.alanlar:
            oncesi.add(ham)
            for parca in _parcala(ham):
                k, yazim = anahtar_ve_yazim(parca)
                yazimlar[k][yazim] += 1

    kanonik = {k: _gorunen_ad_sec(c) for k, c in yazimlar.items()}

    # 2. geçiş: dönüştür
    for h in akademisyenler:
        yeni = set()
        for ham in h.alanlar:
            for parca in _parcala(ham):
                k, _ = anahtar_ve_yazim(parca)
                yeni.add(kanonik[k])
        h.alanlar = yeni

    birlesenler = {kanonik[k]: sorted(c) for k, c in yazimlar.items() if len(c) > 1}
    return {
        "once": len(oncesi),
        "sonra": len(kanonik),
        "birlesenler": birlesenler,
    }

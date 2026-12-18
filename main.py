"""
Akademik Uzmanlık Ağı — komut satırı menüsü (proje tanımı 4.6).

Çalıştırma:
    python main.py                          # akademisyenler_temiz.json okunur
    python main.py akademisyenler_temiz.csv # CSV de olur

Hatalı girişlerde (olmayan isim, harf yerine sayı vb.) program çökmez;
kullanıcıya açıklama ve, varsa, benzer adlar önerilir.
"""

import os
import sys

from ag import AkademikAg
from algoritmalar import (bilesenler, en_benzer, en_cok_alanli_hocalar,
                          en_kalabalik_alanlar, en_kisa_yol, yol_metni)
from data import veri_oku
from hiyerarsi import AlanHiyerarsisi
import sorgular as S

CIZGI = "─" * 70


# ================================================================ giriş yardımcıları
def sor(mesaj):
    """input() sarmalayıcısı. Girdi akışı biterse (Ctrl+D / Ctrl+Z) program
    hata vermeden kapanır."""
    try:
        return input(mesaj).strip()
    except EOFError:
        print("\nGirdi sona erdi, çıkılıyor.")
        sys.exit(0)


def sayi_sor(mesaj, varsayilan, en_az=1, en_fazla=1000):
    """Sayı ister; boş bırakılırsa varsayılan, geçersizse uyarıp varsayılanı kullanır."""
    metin = sor(f"{mesaj} [{varsayilan}]: ")
    if not metin:
        return varsayilan
    try:
        deger = int(metin)
    except ValueError:
        print(f"  '{metin}' bir sayı değil, {varsayilan} kullanılıyor.")
        return varsayilan
    if not en_az <= deger <= en_fazla:
        print(f"  Değer {en_az}–{en_fazla} aralığında olmalı, {varsayilan} kullanılıyor.")
        return varsayilan
    return deger


def secim_yap(bulucu, tur_adi, mesaj=None):
    """Kullanıcıdan isim alır, eşler; birden çok aday varsa numarayla seçtirir.
    Bulunamazsa None döner (program devam eder)."""
    metin = sor(mesaj or f"{tur_adi} adı: ")
    if not metin:
        print(f"  Boş giriş. İşlem iptal edildi.")
        return None
    bulunan, oneriler = bulucu(metin)
    if bulunan:
        return bulunan
    if not oneriler:
        print(f"  '{metin}' adında bir {tur_adi.lower()} bulunamadı.")
        return None
    print(f"  '{metin}' tam eşleşmedi. Şunlardan birini mi kastettiniz?")
    for i, o in enumerate(oneriler, 1):
        print(f"    {i}) {o}")
    n = sor("  Numara (vazgeçmek için Enter): ")
    if n.isdigit() and 1 <= int(n) <= len(oneriler):
        return oneriler[int(n) - 1]
    print("  Seçim yapılmadı.")
    return None


def baslik(metin):
    print(f"\n{CIZGI}\n{metin}\n{CIZGI}")


# ================================================================ menü işlemleri
def m_alandaki_hocalar(ag, _):
    alan = secim_yap(ag.alan_bul, "Alan")
    if alan:
        liste = S.alandaki_hocalar(ag, alan)
        baslik(f"{alan} alanında çalışan {len(liste)} akademisyen")
        for ad, uni in liste:
            print(f"  - {ad}  ({uni})")


def m_hocanin_alanlari(ag, _):
    ad = secim_yap(ag.kisi_bul, "Akademisyen")
    if ad:
        h = ag.kisiler[ad]
        baslik(f"{h.unvan} {h.ad} — {h.universite}".strip())
        for alan in S.hocanin_alanlari(ag, ad):
            print(f"  - {alan}")


def m_universitedeki_hocalar(ag, _):
    uni = secim_yap(ag.universite_bul, "Üniversite", "Üniversite adı (ODTÜ, İTÜ gibi kısaltma da olur): ")
    if uni:
        liste = S.universitedeki_hocalar(ag, uni)
        baslik(f"{uni} — {len(liste)} akademisyen")
        for ad, unvan, n in liste:
            print(f"  - {(unvan + ' ' + ad).strip():45s} {n} alan")


def m_en_kisa_yol(ag, _):
    a = secim_yap(ag.kisi_bul, "Akademisyen", "Birinci akademisyen: ")
    if not a:
        return
    b = secim_yap(ag.kisi_bul, "Akademisyen", "İkinci akademisyen: ")
    if not b:
        return
    yol = en_kisa_yol(ag.g_aa, a, b)
    if yol is None:
        print(f"\n  {a} ile {b} arasında Akademisyen–Alan grafında bağlantı yok.")
    else:
        kisi_sayisi = (len(yol) + 1) // 2
        print(f"\n  En kısa yol ({len(yol) - 1} kenar, {kisi_sayisi} kişi):\n  {yol_metni(yol)}")


def m_merkezi(ag, _):
    n = sayi_sor("Kaç sonuç", 10)
    baslik("En çok alanda çalışan akademisyenler")
    for ad, d in en_cok_alanli_hocalar(ag.g_aa, n):
        print(f"  {d:3d} alan  {ad}  ({ag.kisiler[ad].universite})")
    baslik("En çok akademisyenin çalıştığı alanlar")
    for alan, d in en_kalabalik_alanlar(ag.g_aa, n):
        print(f"  {d:3d} kişi  {alan}")


def m_bilesenler(ag, _):
    gruplar = bilesenler(ag.g_benzerlik)
    yalniz = [g for g in gruplar if len(g) == 1]
    baslik("Akademisyen benzerlik grafının bağlantılı bileşenleri")
    print(f"  Bileşen sayısı      : {len(gruplar)}")
    print(f"  En büyük bileşen    : {len(gruplar[0])} kişi (toplam {len(ag.akademisyenler)})")
    print(f"  Yalnız kalan kişiler: {len(yalniz)}")
    print("  Boyut dağılımı      :", ", ".join(str(len(g)) for g in gruplar))
    for g in gruplar[1:]:
        if len(g) > 1:
            adlar = ", ".join(sorted(d[1] for d in g)[:6])
            print(f"   · {len(g)} kişilik grup: {adlar}{' …' if len(g) > 6 else ''}")
    if yalniz:
        print("  Hiç kimseyle ortak alanı olmayanlar:",
              ", ".join(sorted(g[0][1] for g in yalniz)))


def m_benzer(ag, _):
    ad = secim_yap(ag.kisi_bul, "Akademisyen")
    if not ad:
        return
    k = sayi_sor("Kaç kişi", 5)
    liste = en_benzer(ag.g_benzerlik, ad, k)
    baslik(f"{ad} kişisine en benzer {k} akademisyen (Jaccard)")
    if not liste:
        print("  Bu kişiyle ortak alanı olan kimse yok.")
    for diger, w in liste:
        ortak = sorted(ag.kisiler[ad].alanlar & ag.kisiler[diger].alanlar)
        print(f"  {w:.3f}  {diger} ({ag.kisiler[diger].universite})")
        print(f"         ortak: {', '.join(ortak)}")


def m_guclu_alanlar(ag, _):
    print("  Boş bırakırsanız tüm üniversiteler listelenir.")
    metin = sor("Üniversite adı: ")
    if metin:
        uni, oneriler = ag.universite_bul(metin)
        if not uni:
            print("  Bulunamadı." + (f" Öneriler: {', '.join(oneriler)}" if oneriler else ""))
            return
        sonuc = {uni: S.universite_guclu_alanlar(ag, uni)}
    else:
        sonuc = S.tum_universiteler_guclu_alanlar(ag)
    for uni, alanlar in sonuc.items():
        baslik(f"{uni} ({len(ag.universiteler[uni])} akademisyen) — en güçlü 5 alan")
        for alan, w in alanlar:
            print(f"  {w:3d} kişi  {alan}")


def m_benzer_universiteler(ag, _):
    n = sayi_sor("Kaç çift", 10)
    olcu = sor("Sıralama ölçüsü: 1) Jaccard (alan kümeleri)  2) Kosinüs (kişi sayılarıyla) [1]: ")
    olcu = "kosinus" if olcu == "2" else "jaccard"
    baslik(f"Alan profili en çok benzeyen üniversite çiftleri ({olcu})")
    print(f"  {'Jaccard':>8} {'Kosinüs':>8}")
    for u1, u2, j, k, ortak in S.benzer_universiteler(ag, n, olcu):
        print(f"  {j:8.3f} {k:8.3f}  {u1}  ↔  {u2}   ({ortak} ortak alan)")


def m_isbirligi(ag, _):
    n = sayi_sor("Kaç öneri", 10)
    k = sayi_sor("En az kaç ortak alan", 2, 1, 20)
    baslik("Üniversiteler arası işbirliği önerileri")
    for a, ua, b, ub, w, ortak in S.isbirligi_onerileri(ag, n, k):
        print(f"  {w:.3f}  {a} ({ua})  ↔  {b} ({ub})")
        print(f"         ortak alanlar: {', '.join(ortak)}")


def m_nadir(ag, _):
    sonuc = S.nadir_alanlar(ag)
    goster = sayi_sor("Her grupta en fazla kaç alan gösterilsin", 30, 1, 2000)
    for k in sorted(sonuc):
        baslik(f"Yalnızca {k} üniversitede çalışılan alanlar: {len(sonuc[k])}")
        for alan, unis, kisi in sonuc[k][:goster]:
            print(f"  - {alan}  [{', '.join(unis)}]  ({kisi} kişi)")
        if len(sonuc[k]) > goster:
            print(f"  … ve {len(sonuc[k]) - goster} alan daha")


def m_danisman(ag, H):
    print("  İlgi alanlarınızı virgülle ayırarak yazın.")
    print("  Örnek: machine learning, natural language processing, security")
    metin = sor("İlgi alanları: ")
    ilgiler = [x for x in metin.split(",") if x.strip()]
    if not ilgiler:
        print("  En az bir ilgi alanı girmelisiniz.")
        return
    uni = None
    if sor("Tek bir üniversiteyle sınırlansın mı? (e/H): ").lower().startswith("e"):
        uni = secim_yap(ag.universite_bul, "Üniversite")
        if not uni:
            print("  Üniversite seçilmedi, tüm üniversitelerde aranıyor.")
    n = sayi_sor("Kaç öneri", 10)
    sonuc, eslesme = S.danisman_onerisi(ag, ilgiler, n, uni, H)

    baslik("İlgi alanlarının eşleşmesi")
    for ilgi, (d, h, katlar) in eslesme.items():
        kat = f", hiyerarşi: {', '.join(katlar)}" if katlar else ""
        print(f"  '{ilgi.strip()}': {d} doğrudan alan, {h} alt alan{kat}")
    baslik(f"Danışman önerileri{' — ' + uni if uni else ''}")
    if not sonuc:
        print("  Uygun akademisyen bulunamadı. Daha genel bir ifade deneyin.")
    for skor, ad, u, alanlar in sonuc:
        print(f"  {skor:.3f}  {ad} ({u})")
        print(f"         eşleşen: {', '.join(alanlar[:5])}{' …' if len(alanlar) > 5 else ''}")


def m_performans(ag, _):
    from performans import grafik_kaydet, olcum_yap
    print("  Ölçüm birkaç saniye sürebilir…\n")
    satirlar = olcum_yap(ag.akademisyenler)
    print("\n  Grafik kaydedildi:", grafik_kaydet(satirlar))


def m_gorsellestir(ag, _):
    import gorsel as G
    print("  1) Akademisyen–Alan grafı (tümü)    2) Benzerlik grafı (tümü)")
    print("  3) Alan grafı (tümü)                4) Üniversite–Alan grafı (tümü)")
    print("  5) Bir akademisyenin çevresi        6) Bir alanın çevresi")
    print("  7) Bir üniversitenin çevresi")
    s = sor("Seçim: ")
    dosya = None
    if s == "1":
        dosya = G.genel_gorunum(ag.g_aa, "Akademisyen–Alan grafı", "cikti/genel_akademisyen_alan.png")
    elif s == "2":
        dosya = G.genel_gorunum(ag.g_benzerlik, "Akademisyen benzerlik grafı", "cikti/genel_benzerlik.png")
    elif s == "3":
        dosya = G.genel_gorunum(ag.g_alan, "Alan grafı", "cikti/genel_alan.png")
    elif s == "4":
        dosya = G.genel_gorunum(ag.g_ua, "Üniversite–Alan grafı", "cikti/genel_universite_alan.png")
    elif s == "5":
        ad = secim_yap(ag.kisi_bul, "Akademisyen")
        if ad:
            dosya = G.kisi_cevresi(ag, ad, G.dosya_adi("kisi", ad))
    elif s == "6":
        alan = secim_yap(ag.alan_bul, "Alan")
        if alan:
            dosya = G.alan_cevresi(ag, alan, G.dosya_adi("alan", alan))
    elif s == "7":
        uni = secim_yap(ag.universite_bul, "Üniversite")
        if uni:
            dosya = G.universite_cevresi(ag, uni, G.dosya_adi("uni", uni))
    else:
        print("  Geçersiz seçim.")
        return
    if dosya:
        print(f"  Çizim kaydedildi: {os.path.abspath(dosya)}")


def m_etkilesimli(ag, _):
    from etkilesimli import etkilesimli_html
    print("  1) Akademisyen–Alan grafı   2) Benzerlik grafı (eşikli)   3) Üniversite–Alan grafı")
    s = sor("Seçim: ")
    if s == "1":
        sonuc = etkilesimli_html(ag, ag.g_aa, "cikti/etkilesimli_akademisyen_alan.html", "Akademisyen–Alan grafı")
    elif s == "2":
        print("  Benzerlik grafında ~29.000 kenar var; tarayıcı yavaşlamasın diye eşik önerilir.")
        esik = sor("Jaccard eşiği (0–1) [0.4]: ") or "0.4"
        try:
            esik = float(esik.replace(",", "."))
        except ValueError:
            print("  Geçersiz sayı, 0.4 kullanılıyor.")
            esik = 0.4
        sonuc = etkilesimli_html(ag, ag.g_benzerlik, "cikti/etkilesimli_benzerlik.html",
                                 f"Benzerlik grafı (Jaccard ≥ {esik})", esik)
    elif s == "3":
        sonuc = etkilesimli_html(ag, ag.g_ua, "cikti/etkilesimli_universite_alan.html", "Üniversite–Alan grafı")
    else:
        print("  Geçersiz seçim.")
        return
    dosya, yontem = sonuc
    print(f"  Kaydedildi ({yontem}): {os.path.abspath(dosya)}")
    print("  Dosyayı tarayıcıda açın.")


def m_topluluk(ag, _):
    from topluluk import topluluk_cizimi, topluluk_ozeti, topluluklari_bul
    topluluklar, mod = topluluklari_bul(ag)
    if not topluluklar:
        print("  3 veya daha fazla kişilik topluluk bulunamadı.")
        return
    oz = topluluk_ozeti(topluluklar)
    baslik(f"Louvain toplulukları (benzerlik grafı) — modülerlik {mod:.3f}")
    print(f"  {oz['topluluk']} topluluk (3+ kişi); {oz['birden_cok_uni']} tanesi birden çok üniversiteyi kapsıyor.")
    print(f"  Ortalama: {oz['ort_uni_sayisi']:.1f} üniversite / topluluk, "
          f"en kalabalık üniversitenin payı %{100 * oz['ort_baskin_pay']:.0f}")
    for i, t in enumerate(topluluklar, 1):
        alanlar = ", ".join(f"{a} ({n})" for a, n in t["ust_alanlar"])
        print(f"\n  #{i}: {t['boyut']} kişi, {t['uni_sayisi']} üniversite; "
              f"en kalabalık: {t['baskin_uni']} (%{100 * t['baskin_pay']:.0f})")
        print(f"      öne çıkan alanlar: {alanlar}")
    if sor("\nTopluluk çizimi kaydedilsin mi? (e/H): ").lower().startswith("e"):
        print("  Kaydedildi:", os.path.abspath(topluluk_cizimi(ag, topluluklar, "cikti/topluluklar.png")))


def m_hiyerarsi(ag, H):
    baslik("Alan hiyerarşisi (parantez: kategoriye ve alt kategorilerine düşen veri alanı sayısı)")
    for satir in H.agac_satirlari():
        print("  " + satir)
    print(f"\n  Hiçbir kategoriye girmeyen {len(H.siniflanmayan)} alan var "
          f"(çoğu bilgisayar bilimi dışı, OpenAlex'ten gelen konular).")
    kat = sor("Bir kategorinin alanlarını görmek için adını yazın (Enter: geç): ")
    if kat:
        from ag import eslestir
        bulunan, oneriler = eslestir(kat, H.kategoriler())
        if not bulunan and len(oneriler) == 1:
            bulunan = oneriler[0]
        if not bulunan:
            print("  Kategori bulunamadı." + (f" Öneriler: {', '.join(oneriler)}" if oneriler else ""))
            return
        alanlar = sorted(H.kategori_alanlari(bulunan))
        baslik(f"{bulunan}: {len(alanlar)} alan")
        for a in alanlar:
            print(f"  - {a} ({ag.g_aa.degree(('alan', a))} kişi)")


def m_ozet(ag, _):
    o = ag.ozet()
    baslik("Veri ve graf özeti")
    print(f"  Akademisyen : {o['akademisyen']}")
    print(f"  Üniversite  : {o['universite']}")
    print(f"  Alan        : {o['alan']}")
    print(f"  Akademisyen–Alan grafı : {o['aa_dugum']} düğüm, {o['aa_kenar']} kenar")
    print(f"  Benzerlik grafı        : {o['akademisyen']} düğüm, {o['benzerlik_kenar']} kenar")
    print(f"  Alan grafı             : {o['alan']} düğüm, {o['alan_kenar']} kenar")
    print(f"  Üniversite–Alan grafı  : {o['universite'] + o['alan']} düğüm, {o['ua_kenar']} kenar")


MENU = [
    ("Bir alanda çalışan akademisyenler", m_alandaki_hocalar),
    ("Bir akademisyenin alanları", m_hocanin_alanlari),
    ("Bir üniversitedeki akademisyenler", m_universitedeki_hocalar),
    ("İki akademisyen arası en kısa yol (BFS)", m_en_kisa_yol),
    ("Merkezi düğümler (derece)", m_merkezi),
    ("Bağlantılı bileşenler", m_bilesenler),
    ("Bir akademisyene en benzer kişiler", m_benzer),
    ("Üniversitelerin güçlü olduğu alanlar", m_guclu_alanlar),
    ("Benzer üniversiteler", m_benzer_universiteler),
    ("Üniversiteler arası işbirliği önerisi", m_isbirligi),
    ("Nadir alanlar", m_nadir),
    ("Danışman önerisi", m_danisman),
    ("Performans ölçümü (tüm çiftler vs inverted index)", m_performans),
    ("Görselleştirme (PNG)", m_gorsellestir),
    ("Etkileşimli graf (HTML)  [bonus]", m_etkilesimli),
    ("Topluluk tespiti  [bonus]", m_topluluk),
    ("Alan hiyerarşisi  [bonus]", m_hiyerarsi),
    ("Veri ve graf özeti", m_ozet),
]


def menu_yaz():
    print(f"\n{CIZGI}\n  AKADEMİK UZMANLIK AĞI\n{CIZGI}")
    for i, (ad, _) in enumerate(MENU, 1):
        print(f"  {i:2d}) {ad}")
    print("   0) Çıkış")


def calistir(yol):
    akademisyenler, _ = veri_oku(yol)
    if not akademisyenler:
        print("Geçerli kayıt yok, program kapanıyor.")
        return 1
    print("Graflar kuruluyor…")
    ag = AkademikAg(akademisyenler)
    H = AlanHiyerarsisi(ag.alanlar)
    print(f"Hazır: {len(ag.akademisyenler)} akademisyen, {len(ag.universiteler)} üniversite, "
          f"{len(ag.alanlar)} alan.")

    while True:
        menu_yaz()
        try:
            secim = sor("Seçiminiz: ")
            if secim == "0":
                print("Güle güle.")
                return 0
            if not secim.isdigit() or not 1 <= int(secim) <= len(MENU):
                print(f"  Lütfen 0–{len(MENU)} arasında bir sayı girin.")
                continue
            MENU[int(secim) - 1][1](ag, H)
            sor("\n(Devam etmek için Enter)")
        except KeyboardInterrupt:
            print("\n  İşlem iptal edildi.")
        except ModuleNotFoundError as e:
            print(f"  Bu işlem için '{e.name}' kütüphanesi gerekiyor ama kurulu değil.")
            print(f"  Kurmak için:  {sys.executable} -m pip install {e.name}")
        except Exception as e:          # son güvenlik ağı: menü asla çökmesin
            print(f"  Beklenmeyen bir hata oluştu: {type(e).__name__}: {e}")


if __name__ == "__main__":
    yol = sys.argv[1] if len(sys.argv) > 1 else "akademisyenler_temiz.json"
    sys.exit(calistir(yol))

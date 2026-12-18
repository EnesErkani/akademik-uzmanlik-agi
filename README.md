# Akademik Uzmanlık Ağı

Türkiye'deki 41 üniversitenin Bilgisayar Mühendisliği bölümlerinden 684 akademisyenin
çalışma alanlarını dört farklı graf ile modelleyen Python uygulaması.

**Web arayüzü:** [eneserkani.github.io/akademik-uzmanlik-agi](https://eneserkani.github.io/akademik-uzmanlik-agi/)

**Proje ekibi:** Enes Erkani · Arda Nural · Yiğit Berat Kılıç

## Kurulum

```bash
pip install networkx matplotlib scipy    # zorunlu (çizimler ve topluluk tespiti)
# veya: pip install -r requirements.txt
pip install pyvis                        # isteğe bağlı (etkileşimli graf)
```

`scipy`, NetworkX'in 500'den fazla düğümlü grafları yerleştirirken kullandığı bir kütüphanedir;
kurulu olmazsa büyük grafların genel görünüm çizimi çalışmaz. `pyvis` kurulu değilse etkileşimli graf, aynı kütüphaneyle (vis-network) kendi yazdığımız
HTML ile üretilir. Hesaplamaların tamamı kendi `Graph` sınıfımızla yapılır; NetworkX yalnızca
çizim ve topluluk tespiti için kullanılır.

## Çalıştırma

```bash
python main.py                              # akademisyenler_temiz.json
python main.py akademisyenler_temiz.csv     # CSV ile
python main.py bozuk_ornek.json             # hatalı satır raporlamasını görmek için
python performans.py                        # yalnızca performans ölçümü
```

Çizimler ve HTML dosyaları `cikti/` klasörüne kaydedilir.

## Web arayüzü

Arayüz `docs/` klasöründeki sabit bir web sayfasıdır, sunucu gerektirmez. Üç yolla açılabilir:

- **İnternetten:** yukarıdaki GitHub Pages bağlantısı.
- **Bilgisayarda:** `python arayuz.py` (sayfayı tarayıcıda açar) ya da doğrudan `docs/index.html` dosyasına çift tıklamak.
- **Verileri yeniden üretmek için:** `python site_olustur.py` (başka bir dosyayla: `python site_olustur.py akademisyenler_temiz.csv`).

Komut satırı menüsündeki 18 işlemin hepsi arayüzde var:

| Menü | Arayüzde |
|---|---|
| 1–3 alandaki / akademisyenin / üniversitedeki kişiler ve alanlar | Alan, akademisyen ve üniversite sayfaları |
| 4 en kısa yol (BFS) | En kısa yol (zincir olarak çizilir) |
| 5 merkezi düğümler | Merkezi düğümler |
| 6 bağlantılı bileşenler | Bağlantılı bileşenler |
| 7 en benzer kişiler | Benzer akademisyenler, akademisyen sayfası |
| 8 güçlü alanlar | Güçlü alanlar, üniversite sayfası |
| 9 benzer üniversiteler | Benzer üniversiteler (Jaccard / kosinüs) |
| 10 işbirliği önerisi | İşbirliği önerileri |
| 11 nadir alanlar | Nadir alanlar |
| 12 danışman önerisi | Danışman önerisi |
| 13 performans ölçümü | Performans (tablo ve grafik) |
| 14 görselleştirme (PNG) | Çizimler (genel görünümler, 41 üniversite, kalabalık alanlar, örnek kişiler) |
| 15 etkileşimli graf (HTML) | Etkileşimli graflar (4 graf) |
| 16 topluluk tespiti | Topluluklar |
| 17 alan hiyerarşisi | Alan hiyerarşisi |
| 18 veri ve graf özeti | Genel bakış, veri raporu (hatalı satırlar, normalizasyon, `bozuk_ornek.json`) |

Sayfalar birbirine bağlıdır: her akademisyen, alan ve üniversite adı kendi sayfasını açar. Bu sayfalarda
ilgili düğümün çevresini gösteren etkileşimli bir çizim vardır. Üstteki arama kutusu (kısayol: `/`)
kişi, alan ve üniversitelerde birlikte arar; ODTÜ, İTÜ gibi kısaltmaları da tanır.

**Nasıl çalışır?** `site_olustur.py` veriyi okuyup dört grafı kurar. Sabit sonuçları (topluluklar,
bileşenler, nadir alanlar, üniversite benzerlikleri, hiyerarşi, performans ölçümü, veri raporu) hesaplar
ve `docs/veri.js` dosyasına yazar. Matplotlib çizimlerini `docs/gorseller/`, etkileşimli grafları
`docs/etkilesimli/` klasörüne kaydeder. Kullanıcının girdisine bağlı sorgular (en kısa yol, benzer kişiler,
işbirliği, danışman önerisi) tarayıcıda, `algoritmalar.py` ve `sorgular.py` fonksiyonlarının JavaScript
karşılıklarıyla (`docs/uygulama.js`) hesaplanır. Bu karşılıkların Python'la aynı sonucu verdiği test edildi.
Etkileşimli graflar vis-network kütüphanesini internetten yükler.

### GitHub Pages'i açmak

Depoda **Settings → Pages** bölümünde *Source* olarak **Deploy from a branch** seçin.
*Branch* olarak `main`, klasör olarak `/docs` seçip kaydedin. Bir iki dakika sonra arayüz
yayınlanır. Bu depo için adres: https://eneserkani.github.io/akademik-uzmanlik-agi/

## Dosyalar

| Dosya | Görevi |
|---|---|
| `models.py` | `Akademisyen` sınıfı |
| `data.py` | JSON/CSV okuma, eksik/hatalı/tekrarlı satır raporu |
| `normalizasyon.py` | Alan adlarının normalizasyonu (büyük/küçük harf, kısaltma, yazım hatası) |
| `graph.py` | Kendi yönsüz, ağırlıklı graf sınıfımız (komşuluk sözlüğü) |
| `graflar.py` | Dört grafın kurulması, Jaccard, inverted index |
| `ag.py` | `AkademikAg`: veri + graflar + isim arama (Türkçe karakter, kısaltma, öneri) |
| `algoritmalar.py` | BFS en kısa yol, derece, bağlantılı bileşenler, en benzer kişiler |
| `sorgular.py` | Temel sorgular ve 6–10 numaralı sorgular |
| `hiyerarsi.py` | Bonus: alan hiyerarşisi (AI → ML → DL …) |
| `performans.py` | Tüm çiftler ve inverted index yöntemlerinin süre ölçümü |
| `gorsel.py` | NetworkX + Matplotlib çizimleri (genel görünüm, alt graflar) |
| `etkilesimli.py` | Bonus: tarayıcıda açılan etkileşimli graf |
| `topluluk.py` | Bonus: Louvain topluluk tespiti |
| `main.py` | Komut satırı menüsü |
| `arayuz.py` | Web arayüzünü tarayıcıda açar (gerekirse önce verileri üretir) |
| `site_olustur.py` | Arayüzün verilerini, çizimlerini ve etkileşimli graflarını `docs/` içine üretir |
| `docs/` | Web arayüzü (GitHub Pages bu klasörü yayınlar): `index.html`, `stil.css`, `uygulama.js`, `veri.js` |

## Menü

```
 1) Bir alanda çalışan akademisyenler        10) Üniversiteler arası işbirliği önerisi
 2) Bir akademisyenin alanları               11) Nadir alanlar
 3) Bir üniversitedeki akademisyenler        12) Danışman önerisi
 4) İki akademisyen arası en kısa yol (BFS)  13) Performans ölçümü
 5) Merkezi düğümler (derece)                14) Görselleştirme (PNG)
 6) Bağlantılı bileşenler                    15) Etkileşimli graf (HTML)   [bonus]
 7) Bir akademisyene en benzer kişiler       16) Topluluk tespiti          [bonus]
 8) Üniversitelerin güçlü olduğu alanlar     17) Alan hiyerarşisi          [bonus]
 9) Benzer üniversiteler                     18) Veri ve graf özeti
```

İsimler büyük/küçük harf ve Türkçe karakter farkı gözetmeden aranır (`attila gursoy`),
yarım yazılabilir (`aykut`), üniversiteler kısaltmayla girilebilir (`ODTÜ`, `İTÜ`, `YTÜ`).
Tam eşleşme yoksa benzer adlar önerilir; program hatalı girişte çökmez.

## Proje Ekibi

| Ad Soyad |
|---|
| Enes Erkani |
| Arda Nural |
| Yiğit Berat Kılıç |

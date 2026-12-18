/* Akademik Uzmanlık Ağı — web arayüzü

   Sunucu gerektirmez: veriler veri.js içindedir (site_olustur.py üretir).
   - Sabit sonuçlar (topluluklar, bileşenler, nadir alanlar, üniversite benzerlikleri,
     hiyerarşi, performans, veri raporu) Python'da önceden hesaplanmıştır.
   - Kullanıcının girdisine bağlı sorgular (en kısa yol, en benzer kişiler, işbirliği,
     danışman önerisi, merkezi düğümler, güçlü alanlar) burada, Python'daki
     fonksiyonların (algoritmalar.py, sorgular.py) birebir karşılıklarıyla hesaplanır.
   Sayfa adresi #/... kısmına göre çizilir; her kişi, alan ve üniversite adı kendi
   sayfasına bağlantıdır. */

"use strict";

const V = window.VERI;
const icerik = document.getElementById("icerik");

// ================================================================ veri modeli
const ALAN = V.alanlar;                     // alan adları (indeksle)
const UNI = V.universiteler;                // üniversite adları
const KISI = V.kisiler.map(([ad, unvan, uni, alanlar], i) => ({ i, ad, unvan, uni, alanlar, kume: new Set(alanlar) }));

const alanKisileri = ALAN.map(() => []);     // Akademisyen–Alan grafı: alan -> kişiler
const uniKisileri = UNI.map(() => []);
const uniAlan = UNI.map(() => new Map());    // Üniversite–Alan grafı: ağırlık = kişi sayısı
const alanUni = ALAN.map(() => new Map());
KISI.forEach((k) => {
  uniKisileri[k.uni].push(k.i);
  k.alanlar.forEach((a) => {
    alanKisileri[a].push(k.i);
    uniAlan[k.uni].set(a, (uniAlan[k.uni].get(a) || 0) + 1);
    alanUni[a].set(k.uni, (alanUni[a].get(k.uni) || 0) + 1);
  });
});

/* Python'daki string sıralamasıyla aynı (kod noktasına göre); eşitlik bozmalarda kullanılır. */
const pyKarsilastir = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
const trSirala = (a, b) => a.localeCompare(b, "tr");

// ================================================================ isim eşleştirme (ag.py'nin karşılığı)
function sadelestir(metin) {
  return String(metin).replace(/I/g, "ı").replace(/İ/g, "i").toLowerCase().trim()
    .replace(/[çğıöşüâî]/g, (c) => ({ ç: "c", ğ: "g", ı: "i", ö: "o", ş: "s", ü: "u", â: "a", î: "i" }[c]))
    .split(/\s+/).filter(Boolean).join(" ");
}

function benzerlikOrani(a, b) {         // difflib benzeri oran: 2·LCS / (|a|+|b|)
  if (!a.length || !b.length) return 0;
  let onceki = new Array(b.length + 1).fill(0);
  for (let i = 1; i <= a.length; i++) {
    const simdi = [0];
    for (let j = 1; j <= b.length; j++) {
      simdi[j] = a[i - 1] === b[j - 1] ? onceki[j - 1] + 1 : Math.max(onceki[j], simdi[j - 1]);
    }
    onceki = simdi;
  }
  return (2 * onceki[b.length]) / (a.length + b.length);
}

/* Dönüş: [kesin eşleşme ya da null, öneriler]  — ag.eslestir ile aynı kurallar */
function eslestir(metin, adaylar, enFazla = 8) {
  if (!metin || !String(metin).trim()) return [null, []];
  const aranan = sadelestir(metin);
  const sozluk = new Map();
  adaylar.forEach((a) => { const s = sadelestir(a); if (!sozluk.has(s)) sozluk.set(s, a); });
  if (sozluk.has(aranan)) return [sozluk.get(aranan), []];
  const parca = [...sozluk].filter(([s]) => s.includes(aranan)).map(([, a]) => a).sort(pyKarsilastir);
  if (parca.length === 1) return [parca[0], []];
  if (parca.length) return [null, parca.slice(0, enFazla)];
  const yakin = [...sozluk].map(([s, a]) => [benzerlikOrani(aranan, s), a])
    .filter(([o]) => o >= 0.6).sort((x, y) => y[0] - x[0]).slice(0, enFazla).map(([, a]) => a);
  return [null, yakin];
}

const KISI_ADLARI = KISI.map((k) => k.ad);
const kisiNo = new Map(KISI.map((k) => [k.ad, k.i]));
const alanNo = new Map(ALAN.map((a, i) => [a, i]));
const uniNo = new Map(UNI.map((u, i) => [u, i]));

const kisaltma = (u) => sadelestir(u).split(" ").map((w) => w[0]).join("");
function uniBul(metin) {             // ODTÜ, İTÜ, YTÜ gibi kısaltmalar da olur
  const aranan = sadelestir(metin || "").replace(/\./g, "");
  const uyan = UNI.filter((u) => kisaltma(u) === aranan);
  if (uyan.length === 1) return [uyan[0], []];
  return eslestir(metin, UNI);
}
const kisiBul = (m) => eslestir(m, KISI_ADLARI);
const alanBul = (m) => eslestir(m, ALAN);

// ================================================================ algoritmalar (algoritmalar.py)
/* Benzerlik grafındaki komşular: en az bir ortak alanı olan kişiler ve Jaccard değeri. */
function benzerlikKomsulari(ki) {
  const k = KISI[ki], ortak = new Map();
  k.alanlar.forEach((a) => alanKisileri[a].forEach((j) => { if (j !== ki) ortak.set(j, (ortak.get(j) || 0) + 1); }));
  return [...ortak].map(([j, o]) => [j, o / (k.alanlar.length + KISI[j].alanlar.length - o)]);
}

/* en_benzer: Jaccard'a göre azalan, eşitlikte alfabetik */
function enBenzer(ki, n = 5) {
  return benzerlikKomsulari(ki)
    .sort((x, y) => y[1] - x[1] || pyKarsilastir(KISI[x[0]].ad, KISI[y[0]].ad))
    .slice(0, n)
    .map(([j, w]) => ({ k: KISI[j], jaccard: w, ortak: KISI[ki].alanlar.filter((a) => KISI[j].kume.has(a)) }));
}

/* en_kisa_yol: Akademisyen–Alan grafında BFS. Düğümler: ["k", kişi] / ["a", alan] */
function enKisaYol(a, b) {
  if (a === b) return [["k", a]];
  const anahtar = (d) => d[0] + d[1];
  const ebeveyn = new Map([[anahtar(["k", a]), null]]);
  const dugum = new Map([[anahtar(["k", a]), ["k", a]]]);
  const kuyruk = [["k", a]];
  for (let bas = 0; bas < kuyruk.length; bas++) {
    const u = kuyruk[bas];
    const komsular = u[0] === "k" ? KISI[u[1]].alanlar.map((x) => ["a", x]) : alanKisileri[u[1]].map((x) => ["k", x]);
    for (const v of komsular) {
      const kv = anahtar(v);
      if (ebeveyn.has(kv)) continue;
      ebeveyn.set(kv, anahtar(u)); dugum.set(kv, v);
      if (v[0] === "k" && v[1] === b) {          // hedefe ulaşıldı: geriye doğru yolu kur
        const yol = []; let x = kv;
        while (x !== null) { yol.push(dugum.get(x)); x = ebeveyn.get(x); }
        return yol.reverse();
      }
      kuyruk.push(v);
    }
  }
  return null;
}

const enCokAlanliHocalar = (n) => KISI.map((k) => [k, k.alanlar.length])
  .sort((x, y) => y[1] - x[1] || pyKarsilastir(x[0].ad, y[0].ad)).slice(0, n);
const enKalabalikAlanlar = (n) => ALAN.map((a, i) => [i, alanKisileri[i].length])
  .sort((x, y) => y[1] - x[1] || pyKarsilastir(ALAN[x[0]], ALAN[y[0]])).slice(0, n);

// ================================================================ sorgular (sorgular.py)
function universiteGucluAlanlar(u, n = 5) {
  return [...uniAlan[u]].sort((x, y) => y[1] - x[1] || pyKarsilastir(ALAN[x[0]], ALAN[y[0]])).slice(0, n);
}

/* Alan grafı: bir alanla aynı kişide birlikte görülen alanlar ve birlikte görülme sayısı */
function birlikteAlanlar(a) {
  const sayac = new Map();
  alanKisileri[a].forEach((k) => KISI[k].alanlar.forEach((b) => { if (b !== a) sayac.set(b, (sayac.get(b) || 0) + 1); }));
  return [...sayac].sort((x, y) => y[1] - x[1] || pyKarsilastir(ALAN[x[0]], ALAN[y[0]]));
}

/* isbirligi_onerileri: farklı üniversitelerdeki en benzer çiftler */
function isbirligiOnerileri(n = 10, enAzOrtak = 2) {
  const sonuc = [];
  KISI.forEach((ka) => {
    benzerlikKomsulari(ka.i).forEach(([j, w]) => {
      const kb = KISI[j];
      if (ka.ad >= kb.ad || ka.uni === kb.uni) return;          // her çift bir kez
      const ortak = ka.alanlar.filter((x) => kb.kume.has(x)).map((x) => ALAN[x]).sort(pyKarsilastir);
      if (ortak.length < enAzOrtak) return;
      sonuc.push({ a: ka, b: kb, jaccard: w, ortak });
    });
  });
  sonuc.sort((x, y) => y.jaccard - x.jaccard || y.ortak.length - x.ortak.length ||
    pyKarsilastir(x.a.ad, y.a.ad) || pyKarsilastir(x.b.ad, y.b.ad));
  return sonuc.slice(0, n);
}

/* --- danışman önerisi --- */
function alanAnahtari(metin) {           // normalizasyon.alan_anahtari
  let s = metin.trim().replace(/\.+$/, "").trim();
  s = s.replace(/\s*\([^)]*\)\s*/g, " ");
  return s.replace(/\s+/g, " ").trim().toLowerCase();
}
const kacis = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const kelimeIcinde = (aranan, metin) => new RegExp("(?<![a-z0-9])" + kacis(aranan) + "(?![a-z0-9])").test(metin);
function jaccard(a, b) {
  let ortak = 0; a.forEach((x) => { if (b.has(x)) ortak++; });
  return ortak === 0 ? 0 : ortak / (a.size + b.size - ortak);
}
const ALAN_ANAHTAR_KELIMELERI = V.alan_anahtar.map((k) => new Set(k.split(" ")));

function ilgiEslesenAlanlar(ilgi) {
  const k = alanAnahtari(ilgi); if (!k) return new Set();
  const kKelime = new Set(k.split(" "));
  const sonuc = new Set();
  V.alan_anahtar.forEach((ak, i) => {
    if (ak === k || kelimeIcinde(k, ak) || jaccard(kKelime, ALAN_ANAHTAR_KELIMELERI[i]) >= 0.5) sonuc.add(i);
  });
  return sonuc;
}
function ilgiKategorileri(ilgi) {
  const k = alanAnahtari(ilgi); if (!k) return new Set();
  const sonuc = new Set();
  V.hiyerarsi.kategoriler.forEach((kat) => {
    const kk = alanAnahtari(kat);
    if (kk === k || kelimeIcinde(k, kk)) sonuc.add(kat);
    else if ((V.hiyerarsi.anahtar_kelimeler[kat] || []).includes(k)) sonuc.add(kat);
  });
  return sonuc;
}
/* skor = 0,7 × kapsama + 0,3 × odak  (sorgular.danisman_onerisi) */
function danismanOnerisi(ilgiler, n = 10, universite = null) {
  ilgiler = ilgiler.map((x) => x.trim()).filter(Boolean);
  const eslesme = new Map(), dogrudan = new Map(), dolayli = new Map();
  ilgiler.forEach((ilgi) => {
    const d = ilgiEslesenAlanlar(ilgi), katlar = ilgiKategorileri(ilgi), h = new Set();
    katlar.forEach((kat) => V.hiyerarsi.kategori_alanlari[kat].forEach((a) => { if (!d.has(a)) h.add(a); }));
    dogrudan.set(ilgi, d); dolayli.set(ilgi, h);
    eslesme.set(ilgi, { dogrudan: d.size, dolayli: h.size, kategoriler: [...katlar].sort(pyKarsilastir) });
  });
  if (!ilgiler.length) return [[], eslesme];
  const tum = new Set(); [...dogrudan.values(), ...dolayli.values()].forEach((s) => s.forEach((a) => tum.add(a)));
  const adaylar = universite === null ? KISI : uniKisileri[universite].map((i) => KISI[i]);
  const sonuc = [];
  adaylar.forEach((k) => {
    const puanlar = ilgiler.map((ilgi) =>
      k.alanlar.some((a) => dogrudan.get(ilgi).has(a)) ? 1 : k.alanlar.some((a) => dolayli.get(ilgi).has(a)) ? 0.5 : 0);
    const kapsama = puanlar.reduce((x, y) => x + y, 0) / puanlar.length;
    if (kapsama === 0) return;
    const eslesen = k.alanlar.filter((a) => tum.has(a)).map((a) => ALAN[a]).sort(pyKarsilastir);
    const odak = eslesen.length / k.alanlar.length;
    sonuc.push({ skor: Math.round((0.7 * kapsama + 0.3 * odak) * 1e4) / 1e4, k, eslesen });
  });
  sonuc.sort((x, y) => y.skor - x.skor || pyKarsilastir(x.k.ad, y.k.ad));
  return [sonuc.slice(0, n), eslesme];
}

// ================================================================ html yardımcıları
const h = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const kod = encodeURIComponent;
const sayiYaz = (n) => Number(n).toLocaleString("tr-TR");
const ondalik = (x, b = 3) => Number(x).toFixed(b);
const yuzde = (x) => "%" + Math.round(x * 100);

const kisiL = (ad) => `<a class="b" href="#/kisi/${kod(ad)}">${h(ad)}</a>`;
const alanL = (ad) => `<a class="b" href="#/alan/${kod(ad)}">${h(ad)}</a>`;
const uniL = (ad) => `<a class="b" href="#/universite/${kod(ad)}">${h(ad)}</a>`;
const etiketler = (adlar) => `<div class="etiketler">${adlar.map((a) => `<a class="etiket" href="#/alan/${kod(a)}">${h(a)}</a>`).join("")}</div>`;
const kisiEtiketleri = (kisiler) => `<div class="etiketler">${kisiler.map((k) =>
  `<a class="etiket" href="#/kisi/${kod(k.ad)}" title="${h(UNI[k.uni])}">${h(k.ad)}</a>`).join("")}</div>`;
const cubuk = (oran) => `<div class="cubuk"><i style="width:${Math.max(1, oran * 100).toFixed(1)}%"></i></div>`;
const sayilar = (ciftler) => `<div class="sayilar">${ciftler.map(([n, ad]) =>
  `<div><b>${typeof n === "number" ? sayiYaz(n) : h(n)}</b><span>${h(ad)}</span></div>`).join("")}</div>`;
const baslik = (ust, metin, aciklama) => `<p class="ust-baslik">${h(ust)}</p><h1>${h(metin)}</h1>${aciklama ? `<p class="aciklama">${aciklama}</p>` : ""}`;

class Bulunamadi extends Error {
  constructor(mesaj, oneriler, bagla) { super(mesaj); this.oneriler = oneriler; this.bagla = bagla; }
}
function cozumle(bulucu, metin, tur, sayfa) {
  const [bulunan, oneriler] = bulucu(metin);
  if (bulunan) return bulunan;
  throw new Bulunamadi(`'${metin}' adında bir ${tur} bulunamadı.`, oneriler, sayfa && ((o) => `#/${sayfa}/${kod(o)}`));
}
function hataKutusu(e, alanAdi) {
  const oneriler = (e.oneriler || []).map((o) =>
    `<a href="${e.bagla ? e.bagla(o) : "#"}" data-oneri="${h(o)}">${h(o)}</a>`).join("");
  return `<div class="uyari"${alanAdi ? ` data-alan="${alanAdi}"` : ""}>${h(e.message)}` +
    (oneriler ? `<div style="margin-top:6px">Şunlardan birini mi kastettiniz? ${oneriler}</div>` : "") + `</div>`;
}

// ================================================================ sıralanabilir, süzülebilir tablo
/* kolonlar: [{ad, deger: satir => sıralama değeri, hucre: satir => html, sayi, soluk}] */
function tablo(kap, kolonlar, satirlar, ayar = {}) {
  let sira = ayar.sira ?? 0, artan = ayar.artan ?? !kolonlar[ayar.sira ?? 0].sayi, suzgec = "";
  const anahtar = ayar.ara || ((s) => kolonlar.map((k) => k.deger(s)).join(" "));
  const sadeAnahtar = satirlar.map((s) => sadelestir(anahtar(s)));
  kap.innerHTML = (ayar.filtre === false ? "" :
    `<div class="filtre"><input type="search" placeholder="${h(ayar.yer || "Listede süz…")}"><span></span></div>`) +
    `<table><thead><tr></tr></thead><tbody></tbody></table>`;
  const girdi = kap.querySelector(".filtre input"), bilgi = kap.querySelector(".filtre span");
  const bas = kap.querySelector("thead tr"), govde = kap.querySelector("tbody");
  function ciz() {
    bas.innerHTML = kolonlar.map((k, i) =>
      `<th class="sirala${k.sayi ? " s" : ""}" data-i="${i}">${h(k.ad)}<span class="ok">${i === sira ? (artan ? "↑" : "↓") : ""}</span></th>`).join("");
    const aranan = sadelestir(suzgec);
    const gorunen = satirlar.map((s, i) => [s, i]).filter(([, i]) => !aranan || sadeAnahtar[i].includes(aranan));
    const k = kolonlar[sira];
    gorunen.sort(([a], [b]) => {
      const x = k.deger(a), y = k.deger(b);
      const f = typeof x === "number" ? x - y : trSirala(String(x), String(y));
      return artan ? f : -f;
    });
    const sinir = ayar.sinir || 400;
    govde.innerHTML = gorunen.slice(0, sinir).map(([s]) => `<tr>${kolonlar.map((k) =>
      `<td class="${k.sayi ? "s" : ""}${k.soluk ? " soluk" : ""}">${k.hucre ? k.hucre(s) : h(k.deger(s))}</td>`).join("")}</tr>`).join("");
    if (bilgi) bilgi.textContent = gorunen.length > sinir
      ? `${sayiYaz(gorunen.length)} sonuçtan ilk ${sinir} tanesi gösteriliyor` : `${sayiYaz(gorunen.length)} sonuç`;
  }
  bas.addEventListener("click", (e) => {
    const th = e.target.closest("th"); if (!th) return;
    const i = +th.dataset.i;
    if (i === sira) artan = !artan; else { sira = i; artan = !kolonlar[i].sayi; }
    ciz();
  });
  if (girdi) girdi.addEventListener("input", () => { suzgec = girdi.value; ciz(); });
  ciz();
}

// ================================================================ çevre çizimi (SVG)
/* Ortada bir düğüm, iç halkada ona bağlı düğümler, dış halkada iç halkadaki
   düğümlere bağlanan ikinci derece komşular. Dış halkadaki her düğüm, bağlı olduğu
   iç düğümlerin açılarının ortalamasına en yakın boş yere konur.
   ic: [{ad, tur, git, kalinlik}]   dis: [{ad, tur, git, baglar: [iç düğüm adları], ipucu}] */
function cevreCizimi({ merkez, ic, dis, not }) {
  const W = 900, H = 500, cx = W / 2, cy = H / 2;
  const kisalt = (s, n) => (s.length > n ? s.slice(0, n - 1) + "…" : s);
  const sekil = (tur, r) => tur === "alan" ? `<rect x="${-r}" y="${-r}" width="${2 * r}" height="${2 * r}"/>`
    : tur === "uni" ? `<path d="M0 ${-r - 1.5}L${r + 1.5} 0L0 ${r + 1.5}L${-r - 1.5} 0Z"/>` : `<circle r="${r}"/>`;

  const icd = ic.map((d, i) => {
    const aci = -Math.PI / 2 + (2 * Math.PI * i) / ic.length;
    return { ...d, aci, x: cx + 165 * Math.cos(aci), y: cy + 112 * Math.sin(aci) };
  });
  const konum = new Map(icd.map((d) => [d.ad, d]));

  const disd = dis.map((d) => {
    let sx = 0, sy = 0;
    d.baglar.forEach((b) => { sx += Math.cos(konum.get(b).aci); sy += Math.sin(konum.get(b).aci); });
    return { ...d, ideal: Math.atan2(sy, sx) };
  }).sort((a, b) => a.ideal - b.ideal);
  const n = disd.length;
  const yerler = Array.from({ length: n }, (_, i) => -Math.PI / 2 + Math.PI / Math.max(ic.length, 1) + (2 * Math.PI * i) / n)
    .map((a) => Math.atan2(Math.sin(a), Math.cos(a))).sort((a, b) => a - b);
  const sapma = (a, b) => { const d = Math.abs(a - b) % (2 * Math.PI); return Math.min(d, 2 * Math.PI - d); };
  let enIyi = 0, enAz = Infinity;
  for (let s = 0; s < n; s++) {
    const t = disd.reduce((top, d, i) => top + sapma(d.ideal, yerler[(i + s) % n]), 0);
    if (t < enAz) { enAz = t; enIyi = s; }
  }
  disd.forEach((d, i) => { d.aci = yerler[(i + enIyi) % n]; d.x = cx + 362 * Math.cos(d.aci); d.y = cy + 205 * Math.sin(d.aci); });

  const kenarlar = [];
  icd.forEach((d, i) => kenarlar.push(`<line class="kenar ana" data-i="${i}" x1="${cx}" y1="${cy}" x2="${d.x}" y2="${d.y}"${d.kalinlik ? ` style="stroke-width:${d.kalinlik}"` : ""}/>`));
  disd.forEach((d, j) => d.baglar.forEach((b) =>
    kenarlar.push(`<line class="kenar" data-d="${j}" data-i="${icd.indexOf(konum.get(b))}" x1="${d.x}" y1="${d.y}" x2="${konum.get(b).x}" y2="${konum.get(b).y}"/>`)));

  const icDugum = icd.map((d, i) => {
    const c = Math.cos(d.aci), yon = c > 0.25 ? "start" : c < -0.25 ? "end" : "middle";
    const tx = yon === "start" ? 10 : yon === "end" ? -10 : 0;
    const ty = yon === "middle" ? (Math.sin(d.aci) < 0 ? -10 : 18) : 4;
    return `<g class="dugum ${d.tur}" data-i="${i}" data-git="${h(d.git)}" transform="translate(${d.x},${d.y})">
      <title>${h(d.ipucu || d.ad)}</title>${sekil(d.tur, 4.5)}
      <text x="${tx}" y="${ty}" text-anchor="${yon}">${h(kisalt(d.ad, 25))}</text></g>`;
  });
  const disDugum = disd.map((d, j) => `<g class="dugum ${d.tur}" data-d="${j}" data-git="${h(d.git)}" transform="translate(${d.x},${d.y})">
      <title>${h(d.ipucu || d.ad)}</title>${sekil(d.tur, 4.5)}
      <text y="${Math.sin(d.aci) < -0.3 ? -11 : 19}" text-anchor="middle">${h(kisalt(d.ad, 26))}</text></g>`);
  const orta = `<g class="dugum ${merkez.tur} merkez" transform="translate(${cx},${cy})">${sekil(merkez.tur, 7)}
      <text y="26" text-anchor="middle">${h(kisalt(merkez.ad, 44))}</text></g>`;
  return `<div class="graf-kutu"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${h(merkez.ad)} çevresi">
    ${kenarlar.join("")}${icDugum.join("")}${disDugum.join("")}${orta}</svg><p class="not">${not}</p></div>`;
}

function cizimEtkilesimi() {
  const svg = icerik.querySelector(".graf-kutu svg"); if (!svg) return;
  const temizle = () => svg.querySelectorAll(".soluk,.parlak").forEach((x) => x.classList.remove("soluk", "parlak"));
  svg.addEventListener("click", (e) => { const g = e.target.closest("[data-git]"); if (g) location.hash = g.dataset.git; });
  svg.addEventListener("mouseover", (e) => {
    const g = e.target.closest(".dugum"); temizle();
    if (!g || g.classList.contains("merkez")) return;
    const kenarlar = [...svg.querySelectorAll(".kenar")];
    const ilgili = g.dataset.d !== undefined ? kenarlar.filter((x) => x.dataset.d === g.dataset.d)
      : kenarlar.filter((x) => x.dataset.i === g.dataset.i);
    const icler = new Set(ilgili.map((x) => x.dataset.i)), dislar = new Set(ilgili.map((x) => x.dataset.d));
    if (g.dataset.d !== undefined) ilgili.push(...kenarlar.filter((x) => x.classList.contains("ana") && icler.has(x.dataset.i)));
    kenarlar.forEach((x) => x.classList.add(ilgili.includes(x) ? "parlak" : "soluk"));
    svg.querySelectorAll(".dugum[data-i]").forEach((d) => { if (!icler.has(d.dataset.i) && d !== g) d.classList.add("soluk"); });
    svg.querySelectorAll(".dugum[data-d]").forEach((d) => { if (!dislar.has(d.dataset.d) && d !== g) d.classList.add("soluk"); });
  });
  svg.addEventListener("mouseleave", temizle);
}

const pngKutusu = (dosya, aciklama) => dosya ? `<details class="png"><summary>Matplotlib çizimi<span class="sag">gorsel.py</span></summary>
  <div class="ic"><a href="gorseller/${kod(dosya)}" target="_blank" rel="noopener"><img loading="lazy" src="gorseller/${kod(dosya)}" alt="${h(aciklama)}"></a></div></details>` : "";

// ================================================================ son bakılanlar
const gecmis = [];
function gecmiseEkle(tur, ad) {
  const i = gecmis.findIndex((g) => g.tur === tur && g.ad === ad);
  if (i >= 0) gecmis.splice(i, 1);
  gecmis.unshift({ tur, ad }); gecmis.length = Math.min(gecmis.length, 7);
  document.getElementById("gecmis").innerHTML = `<p class="grup">Son bakılanlar</p>` +
    gecmis.map((g) => `<a href="#/${g.tur}/${kod(g.ad)}" title="${h(g.ad)}">${h(g.ad)}</a>`).join("");
}

// ================================================================ formlar
const datalist = (id, adlar) => `<datalist id="${id}">${adlar.map((a) => `<option value="${h(a)}">`).join("")}</datalist>`;
const sayiAl = (q, ad, vars, enAz = 1, enCok = 1000) => {
  const n = parseInt(q.get(ad), 10);
  return Number.isNaN(n) ? vars : Math.max(enAz, Math.min(enCok, n));
};
/* Form gönderilince adres güncellenir; sayfa adresten yeniden çizilir (geri tuşu çalışır). */
function formuBagla(sayfa) {
  const f = icerik.querySelector("form"); if (!f) return;
  f.addEventListener("submit", (e) => {
    e.preventDefault();
    const q = new URLSearchParams();
    new FormData(f).forEach((v, k) => { if (String(v).trim()) q.set(k, String(v).trim()); });
    const yeni = `#/${sayfa}?${q}`;
    if (location.hash === yeni) yonlendir(); else location.hash = yeni;
  });
}
icerik.addEventListener("click", (e) => {       // "şunu mu kastettiniz?" önerisi kutuyu doldurur
  const o = e.target.closest("[data-oneri]"), f = icerik.querySelector("form");
  if (!o || !f || o.getAttribute("href") !== "#") return;
  e.preventDefault();
  const kutu = f.querySelector(`input[name="${o.closest("[data-alan]")?.dataset.alan}"]`);
  if (kutu) { kutu.value = o.dataset.oneri; f.requestSubmit(); }
});

// ================================================================ sayfalar
const S = {};

S[""] = () => {
  const o = V.ozet;
  const kisiler = enCokAlanliHocalar(8), alanlar = enKalabalikAlanlar(8);
  const unis = UNI.map((u, i) => [i, uniKisileri[i].length]).sort((x, y) => y[1] - x[1] || pyKarsilastir(UNI[x[0]], UNI[y[0]])).slice(0, 8);
  return `${baslik("Genel bakış", "Türkiye'de bilgisayar mühendisliği akademisyenlerinin uzmanlık ağı",
    `${o.universite} üniversitenin bilgisayar mühendisliği bölümlerindeki ${o.akademisyen} akademisyen ve çalıştıkları ${o.alan} alan,
     dört farklı graf olarak modellendi. Yukarıdaki kutudan arama yapabilir, herhangi bir ada tıklayarak onun sayfasına geçebilirsiniz.`)}
    ${sayilar([[o.akademisyen, "akademisyen"], [o.universite, "üniversite"], [o.alan, "çalışma alanı"], [o.benzerlik_kenar, "benzerlik bağlantısı"]])}
    <div class="uc">
      <section><h2>En çok alanda çalışanlar</h2><ol class="sirali">
        ${kisiler.map(([k, d]) => `<li><span>${kisiL(k.ad)}</span><span class="sayi">${d} alan</span><span class="ek">${h(UNI[k.uni])}</span></li>`).join("")}
      </ol><p class="not"><a class="b" href="#/merkezi">Tümü</a></p></section>
      <section><h2>En kalabalık alanlar</h2><ol class="sirali">
        ${alanlar.map(([a, d]) => `<li><span>${alanL(ALAN[a])}</span><span class="sayi">${d}</span>${cubuk(d / alanlar[0][1])}</li>`).join("")}
      </ol></section>
      <section><h2>En büyük kadrolar</h2><ol class="sirali">
        ${unis.map(([u, d]) => `<li><span>${uniL(UNI[u])}</span><span class="sayi">${d}</span>${cubuk(d / unis[0][1])}</li>`).join("")}
      </ol></section>
    </div>
    <h2>Dört graf</h2>
    <table><thead><tr><th>Graf</th><th>Düğümler</th><th>Kenar ağırlığı</th><th class="s">Düğüm</th><th class="s">Kenar</th></tr></thead><tbody>
      <tr><td>Akademisyen–Alan</td><td class="soluk">kişiler ve alanlar</td><td class="soluk">ağırlıksız</td><td class="s">${sayiYaz(o.aa_dugum)}</td><td class="s">${sayiYaz(o.aa_kenar)}</td></tr>
      <tr><td>Akademisyen benzerliği</td><td class="soluk">kişiler</td><td class="soluk">Jaccard benzerliği</td><td class="s">${sayiYaz(o.akademisyen)}</td><td class="s">${sayiYaz(o.benzerlik_kenar)}</td></tr>
      <tr><td>Alan</td><td class="soluk">alanlar</td><td class="soluk">birlikte görülme sayısı</td><td class="s">${sayiYaz(o.alan)}</td><td class="s">${sayiYaz(o.alan_kenar)}</td></tr>
      <tr><td>Üniversite–Alan</td><td class="soluk">üniversiteler ve alanlar</td><td class="soluk">kişi sayısı</td><td class="s">${sayiYaz(o.universite + o.alan)}</td><td class="s">${sayiYaz(o.ua_kenar)}</td></tr>
    </tbody></table>
    <p class="not">Veri: ${h(V.kaynak)} · site ${h(V.olusturma)} tarihinde <code>site_olustur.py</code> ile üretildi.</p>`;
};

// ---------------------------------------------------------------- listeler
S.akademisyenler = () => ({
  html: `${baslik("Keşfet", "Akademisyenler")}<div id="t"></div>`,
  sonra: () => tablo(document.getElementById("t"), [
    { ad: "Ad", deger: (k) => k.ad, hucre: (k) => kisiL(k.ad) },
    { ad: "Unvan", deger: (k) => k.unvan, soluk: true },
    { ad: "Üniversite", deger: (k) => UNI[k.uni], hucre: (k) => uniL(UNI[k.uni]) },
    { ad: "Alan", deger: (k) => k.alanlar.length, sayi: true },
  ], KISI, { yer: "Ad, unvan ya da üniversiteye göre süz…" }),
});

S.alanlar = () => ({
  html: `${baslik("Keşfet", "Alanlar", `Normalizasyondan sonra kalan ${sayiYaz(ALAN.length)} çalışma alanı. Sütun başlığına tıklayarak sıralayabilirsiniz.`)}<div id="t"></div>`,
  sonra: () => tablo(document.getElementById("t"), [
    { ad: "Alan", deger: (a) => ALAN[a], hucre: (a) => alanL(ALAN[a]) },
    { ad: "Akademisyen", deger: (a) => alanKisileri[a].length, sayi: true },
    { ad: "Üniversite", deger: (a) => alanUni[a].size, sayi: true },
  ], ALAN.map((_, i) => i), { sira: 1, artan: false, yer: "Alan adına göre süz…", ara: (a) => ALAN[a] }),
});

S.universiteler = () => ({
  html: `${baslik("Keşfet", "Üniversiteler")}<div id="t"></div>`,
  sonra: () => tablo(document.getElementById("t"), [
    { ad: "Üniversite", deger: (u) => UNI[u], hucre: (u) => uniL(UNI[u]) },
    { ad: "Akademisyen", deger: (u) => uniKisileri[u].length, sayi: true },
    { ad: "Farklı alan", deger: (u) => uniAlan[u].size, sayi: true },
  ], UNI.map((_, i) => i), { sira: 1, artan: false, yer: "Üniversite adına göre süz…", ara: (u) => UNI[u] }),
});

// ---------------------------------------------------------------- detay sayfaları
S.kisi = (ad) => {
  const k = KISI[kisiNo.get(cozumle(kisiBul, ad, "akademisyen", "kisi"))];
  gecmiseEkle("kisi", k.ad);
  const benzerler = enBenzer(k.i, 8);
  const komsu = benzerlikKomsulari(k.i).length;
  const enCok = Math.max(...k.alanlar.map((a) => alanKisileri[a].length));
  const meslektas = uniKisileri[k.uni].filter((i) => i !== k.i).map((i) => KISI[i]);
  const cizim = benzerler.length ? cevreCizimi({
    merkez: { ad: k.ad, tur: "kisi" },
    ic: k.alanlar.map((a) => ({ ad: ALAN[a], tur: "alan", git: `#/alan/${kod(ALAN[a])}` })),
    dis: benzerler.slice(0, 6).map((b) => ({ ad: b.k.ad, tur: "kisi", git: `#/kisi/${kod(b.k.ad)}`,
      baglar: b.ortak.map((a) => ALAN[a]), ipucu: `${b.k.ad} — ${UNI[b.k.uni]} (Jaccard ${ondalik(b.jaccard)})` })),
    not: "Kareler kişinin alanları, noktalar ona en çok benzeyen akademisyenler. Bir düğümün üzerine gelince bağlantıları belirginleşir; tıklayınca sayfası açılır.",
  }) : "";
  return {
    html: `<p class="ust-baslik">${h(k.unvan || "Akademisyen")}</p><h1>${h(k.ad)}</h1>
      <p class="alt">${uniL(UNI[k.uni])} · ${k.alanlar.length} çalışma alanı · benzerlik grafında ${sayiYaz(komsu)} komşu</p>
      ${cizim}${pngKutusu(V.gorseller.kisi[k.i], k.ad + " çevresi")}
      <div class="iki">
        <section><h2>Çalışma alanları</h2><ul class="sirali">
          ${[...k.alanlar].sort((x, y) => pyKarsilastir(ALAN[x], ALAN[y])).map((a) => `<li><span>${alanL(ALAN[a])}</span>
            <span class="sayi">${alanKisileri[a].length} kişi</span>${cubuk(alanKisileri[a].length / enCok)}</li>`).join("")}
        </ul></section>
        <section><h2>En benzer akademisyenler <small>Jaccard</small></h2>
          ${benzerler.length ? `<ol class="sirali">${benzerler.map((b) => `<li><span>${kisiL(b.k.ad)}</span><span class="sayi">${ondalik(b.jaccard)}</span>
            <span class="ek">${h(UNI[b.k.uni])} · ortak: ${b.ortak.map((a) => h(ALAN[a])).join(", ")}</span>${cubuk(b.jaccard)}</li>`).join("")}</ol>
            <p class="not"><a class="b" href="#/benzer?ad=${kod(k.ad)}&n=20">Daha fazla benzer kişi</a></p>`
          : `<p class="not">Bu kişiyle ortak alanı olan kimse yok.</p>`}
        </section>
      </div>
      <h2>Bağlantılar</h2>
      <p><a class="b" href="#/yol?a=${kod(k.ad)}">Başka bir akademisyene en kısa yolu bul</a>
         &nbsp;·&nbsp; <a class="b" href="#/danisman?ilgi=${kod(k.alanlar.slice(0, 3).map((a) => ALAN[a]).join(", "))}">Bu alanlarda danışman ara</a></p>
      <details><summary>${h(UNI[k.uni])} kadrosundaki diğer akademisyenler<span class="sag">${meslektas.length} kişi</span></summary>
        <div class="ic">${kisiEtiketleri(meslektas)}</div></details>`,
    sonra: cizimEtkilesimi,
  };
};

S.alan = (ad) => {
  const a = alanNo.get(cozumle(alanBul, ad, "alan", "alan"));
  gecmiseEkle("alan", ALAN[a]);
  const kisiler = alanKisileri[a].map((i) => KISI[i]);
  const unis = [...alanUni[a]].sort((x, y) => y[1] - x[1] || pyKarsilastir(UNI[x[0]], UNI[y[0]]));
  const ilgili = birlikteAlanlar(a);
  const katlar = V.hiyerarsi.kategoriler.filter((kat) => {
    const bul = (d) => d.ad === kat ? d : d.cocuklar.map(bul).find(Boolean);
    const d = bul(V.hiyerarsi.agac); return d && d.alanlar.includes(a);
  });
  // çizim: ortada alan, iç halkada bu alanda çalışanlar (başka alanı en çok olan 8 kişi),
  // dış halkada bu kişilerde en sık birlikte görülen alanlar
  const ickiler = [...kisiler].sort((x, y) => y.alanlar.length - x.alanlar.length || pyKarsilastir(x.ad, y.ad)).slice(0, 8);
  const disAlanlar = ilgili.filter(([b]) => ickiler.some((k) => k.kume.has(b))).slice(0, 6);
  const cizim = ickiler.length > 1 && disAlanlar.length ? cevreCizimi({
    merkez: { ad: ALAN[a], tur: "alan" },
    ic: ickiler.map((k) => ({ ad: k.ad, tur: "kisi", git: `#/kisi/${kod(k.ad)}`, ipucu: `${k.ad} — ${UNI[k.uni]}` })),
    dis: disAlanlar.map(([b, w]) => ({ ad: ALAN[b], tur: "alan", git: `#/alan/${kod(ALAN[b])}`,
      baglar: ickiler.filter((k) => k.kume.has(b)).map((k) => k.ad), ipucu: `${ALAN[b]} — ${w} kişide birlikte` })),
    not: `Noktalar bu alanda çalışan akademisyenler${kisiler.length > 8 ? " (en çok alanı olan 8 kişi)" : ""}, dıştaki kareler onlarda en sık birlikte görülen alanlar.`,
  }) : "";
  return {
    html: `<p class="ust-baslik">Çalışma alanı</p><h1>${h(ALAN[a])}</h1>
      <p class="alt">${kisiler.length} akademisyen · ${unis.length} üniversite${katlar.length
        ? ` · hiyerarşide: ${katlar.map((k) => `<a class="b" href="#/hiyerarsi?ac=${kod(k)}">${h(k)}</a>`).join(", ")}` : ""}</p>
      ${cizim}${pngKutusu(V.gorseller.alan[a], ALAN[a] + " çevresi")}
      <div class="iki">
        <section><h2>Üniversitelere dağılım</h2><ol class="sirali">
          ${unis.slice(0, 12).map(([u, w]) => `<li><span>${uniL(UNI[u])}</span><span class="sayi">${w} kişi</span>${cubuk(w / unis[0][1])}</li>`).join("")}
        </ol>${unis.length > 12 ? `<p class="not">ve ${unis.length - 12} üniversite daha</p>` : ""}</section>
        <section><h2>Birlikte görülen alanlar <small>Alan grafı</small></h2>
          ${ilgili.length ? `<ol class="sirali">${ilgili.slice(0, 12).map(([b, w]) => `<li><span>${alanL(ALAN[b])}</span>
            <span class="sayi">${w} kişide</span>${cubuk(w / ilgili[0][1])}</li>`).join("")}</ol>`
          : `<p class="not">Bu alan başka bir alanla aynı kişide görülmüyor.</p>`}
        </section>
      </div>
      <h2>Bu alanda çalışanlar</h2><div id="t"></div>`,
    sonra: () => {
      cizimEtkilesimi();
      tablo(document.getElementById("t"), [
        { ad: "Ad", deger: (k) => k.ad, hucre: (k) => kisiL(k.ad) },
        { ad: "Üniversite", deger: (k) => UNI[k.uni], hucre: (k) => uniL(UNI[k.uni]) },
        { ad: "Alan", deger: (k) => k.alanlar.length, sayi: true },
      ], kisiler, { filtre: kisiler.length > 12 });
    },
  };
};

S.universite = (ad) => {
  const u = uniNo.get(cozumle(uniBul, ad, "üniversite", "universite"));
  gecmiseEkle("universite", UNI[u]);
  const kisiler = uniKisileri[u].map((i) => KISI[i]);
  const guclu = universiteGucluAlanlar(u, 10);
  const benzer = V.uni_ciftleri.filter((c) => c[0] === u || c[1] === u).slice(0, 5)
    .map(([x, y, j, k, o]) => ({ u: x === u ? y : x, j, k, o }));
  const icAlanlar = guclu.slice(0, 8), icSet = new Set(icAlanlar.map(([a]) => a));
  const disKisiler = kisiler.map((k) => [k, k.alanlar.filter((a) => icSet.has(a))]).filter(([, l]) => l.length)
    .sort((x, y) => y[1].length - x[1].length || pyKarsilastir(x[0].ad, y[0].ad)).slice(0, 8);
  const cizim = icAlanlar.length > 1 ? cevreCizimi({
    merkez: { ad: UNI[u], tur: "uni" },
    ic: icAlanlar.map(([a, w]) => ({ ad: ALAN[a], tur: "alan", git: `#/alan/${kod(ALAN[a])}`,
      kalinlik: 1 + Math.min(w, 6) * 0.6, ipucu: `${ALAN[a]} — ${w} kişi` })),
    dis: disKisiler.map(([k, l]) => ({ ad: k.ad, tur: "kisi", git: `#/kisi/${kod(k.ad)}`, baglar: l.map((a) => ALAN[a]) })),
    not: "Kareler üniversitenin en güçlü alanları (çizgi kalınlığı kişi sayısı), noktalar bu alanlarda çalışan akademisyenler.",
  }) : "";
  return {
    html: `<p class="ust-baslik">Üniversite</p><h1>${h(UNI[u])}</h1>
      <p class="alt">${kisiler.length} akademisyen · ${uniAlan[u].size} farklı çalışma alanı</p>
      ${cizim}${pngKutusu(V.gorseller.uni[u], UNI[u] + " çevresi")}
      <div class="iki">
        <section><h2>En güçlü alanlar</h2><ol class="sirali">
          ${guclu.map(([a, w]) => `<li><span>${alanL(ALAN[a])}</span><span class="sayi">${w} kişi</span>${cubuk(w / guclu[0][1])}</li>`).join("")}
        </ol></section>
        <section><h2>Alan profili en benzer üniversiteler</h2><ol class="sirali">
          ${benzer.map((b) => `<li><span>${uniL(UNI[b.u])}</span><span class="sayi">${ondalik(b.j)}</span>
            <span class="ek">${b.o} ortak alan · kosinüs ${ondalik(b.k)}</span>${cubuk(b.j / benzer[0].j)}</li>`).join("")}
        </ol></section>
      </div>
      <h2>Akademisyenler</h2><div id="t"></div>`,
    sonra: () => {
      cizimEtkilesimi();
      tablo(document.getElementById("t"), [
        { ad: "Ad", deger: (k) => k.ad, hucre: (k) => kisiL(k.ad) },
        { ad: "Unvan", deger: (k) => k.unvan, soluk: true },
        { ad: "Alan", deger: (k) => k.alanlar.length, sayi: true },
      ], kisiler, { filtre: kisiler.length > 12 });
    },
  };
};

// ---------------------------------------------------------------- sorgular
S.yol = (_, q) => {
  let sonuc = "";
  if (q.get("a") && q.get("b")) {
    try {
      const a = kisiNo.get(cozumle(kisiBul, q.get("a"), "akademisyen"));
      let b;
      try { b = kisiNo.get(cozumle(kisiBul, q.get("b"), "akademisyen")); } catch (e) { e.alan = "b"; throw e; }
      const yol = enKisaYol(a, b);
      if (!yol) {
        sonuc = `<p class="uyari">${h(KISI[a].ad)} ile ${h(KISI[b].ad)} arasında Akademisyen–Alan grafında bağlantı yok.
          İkisi benzerlik grafında farklı <a class="b" href="#/bilesenler">bileşenlerde</a>.</p>`;
      } else {
        const kisi = yol.filter((d) => d[0] === "k").length;
        sonuc = `<h2>${yol.length - 1} kenar <small>${kisi} kişi, ${yol.length - kisi} alan üzerinden</small></h2>
          <div class="zincir">${yol.map(([t, i], j) => (j ? `<span class="bag"></span>` : "") + (t === "k"
            ? `<a class="halka kisi" href="#/kisi/${kod(KISI[i].ad)}">${h(KISI[i].ad)}<small>${h(UNI[KISI[i].uni])}</small></a>`
            : `<a class="halka alan" href="#/alan/${kod(ALAN[i])}">${h(ALAN[i])}</a>`)).join("")}</div>
          <p class="not">Yol, Akademisyen–Alan grafında BFS ile bulundu: her kişi bir sonrakine ortak bir alan üzerinden bağlanır.
            Aynı uzunlukta başka yollar da olabilir.</p>`;
      }
    } catch (e) { if (!(e instanceof Bulunamadi)) throw e; sonuc = hataKutusu(e, e.alan || "a"); }
  }
  return {
    html: `${baslik("Sorgu", "İki akademisyen arası en kısa yol", "İki kişi ortak alanlar üzerinden birbirine en az kaç adımda bağlanıyor? Ad yarım ya da Türkçe karakter olmadan yazılabilir.")}
      <form class="satir">
        <label>Birinci akademisyen<input class="genis" name="a" list="kisiler" value="${h(q.get("a") || "")}" required></label>
        <label>İkinci akademisyen<input class="genis" name="b" list="kisiler" value="${h(q.get("b") || "")}" required></label>
        <button>Yolu bul</button>
      </form>${datalist("kisiler", KISI_ADLARI)}${sonuc}`,
    sonra: () => formuBagla("yol"),
  };
};

S.benzer = (_, q) => {
  const n = sayiAl(q, "n", 10, 1, 683);
  let sonuc = "";
  if (q.get("ad")) {
    try {
      const k = KISI[kisiNo.get(cozumle(kisiBul, q.get("ad"), "akademisyen"))];
      const liste = enBenzer(k.i, n);
      sonuc = `<h2>${kisiL(k.ad)} kişisine en benzer ${n} akademisyen <small>${h(UNI[k.uni])}</small></h2>` + (liste.length
        ? `<table><thead><tr><th class="s">Jaccard</th><th>Akademisyen</th><th>Üniversite</th><th>Ortak alanlar</th></tr></thead><tbody>
          ${liste.map((b) => `<tr><td class="s">${ondalik(b.jaccard)}</td><td>${kisiL(b.k.ad)}</td><td>${uniL(UNI[b.k.uni])}</td>
            <td>${etiketler(b.ortak.map((a) => ALAN[a]))}</td></tr>`).join("")}</tbody></table>`
        : `<p class="uyari">Bu kişiyle ortak alanı olan kimse yok.</p>`);
    } catch (e) { if (!(e instanceof Bulunamadi)) throw e; sonuc = hataKutusu(e, "ad"); }
  }
  return {
    html: `${baslik("Sorgu", "Bir akademisyene en benzer kişiler", "Benzerlik grafında kişinin komşuları Jaccard benzerliğine göre sıralanır: ortak alan sayısı / iki kişinin alanlarının birleşimi.")}
      <form class="satir">
        <label>Akademisyen<input class="genis" name="ad" list="kisiler" value="${h(q.get("ad") || "")}" required></label>
        <label>Kaç kişi<input name="n" type="number" min="1" max="683" value="${n}" style="width:100px"></label>
        <button>Göster</button>
      </form>${datalist("kisiler", KISI_ADLARI)}${sonuc}`,
    sonra: () => formuBagla("benzer"),
  };
};

S.merkezi = (_, q) => {
  const n = sayiAl(q, "n", 15, 1, 766);
  const kisiler = enCokAlanliHocalar(n), alanlar = enKalabalikAlanlar(n);
  return {
    html: `${baslik("Sorgu", "Merkezi düğümler", "Akademisyen–Alan grafında derecesi en yüksek düğümler: en çok alanda çalışan akademisyenler ve en çok akademisyenin çalıştığı alanlar.")}
      <form class="satir"><label>Kaç sonuç<input name="n" type="number" min="1" max="766" value="${n}" style="width:100px"></label>
        <button class="ikincil">Güncelle</button></form>
      <div class="iki">
        <section><h2>En çok alanda çalışan akademisyenler</h2><ol class="sirali">
          ${kisiler.map(([k, d]) => `<li><span>${kisiL(k.ad)}</span><span class="sayi">${d} alan</span><span class="ek">${h(UNI[k.uni])}</span></li>`).join("")}
        </ol></section>
        <section><h2>En çok akademisyenin çalıştığı alanlar</h2><ol class="sirali">
          ${alanlar.map(([a, d]) => `<li><span>${alanL(ALAN[a])}</span><span class="sayi">${d} kişi</span>${cubuk(d / alanlar[0][1])}</li>`).join("")}
        </ol></section>
      </div>`,
    sonra: () => formuBagla("merkezi"),
  };
};

S.guclu = () => ({
  html: `${baslik("Sorgu", "Üniversitelerin güçlü olduğu alanlar", "Üniversite–Alan grafında her üniversitenin en ağır beş kenarı: o üniversitede en çok kişinin çalıştığı alanlar.")}
    <div class="filtre"><input type="search" id="gs" placeholder="Üniversite süz…"></div>
    <div class="iki kartlar" id="gl">${UNI.map((u, i) => [u, i]).sort((x, y) => trSirala(x[0], y[0])).map(([u, i]) => {
      const g = universiteGucluAlanlar(i, 5);
      return `<section data-ad="${h(sadelestir(u))}"><h2>${uniL(u)} <small>${uniKisileri[i].length} akademisyen</small></h2><ol class="sirali">
        ${g.map(([a, w]) => `<li><span>${alanL(ALAN[a])}</span><span class="sayi">${w} kişi</span></li>`).join("")}</ol></section>`;
    }).join("")}</div>`,
  sonra: () => {
    const g = document.getElementById("gs");
    g.addEventListener("input", () => {
      const q = sadelestir(g.value);
      document.querySelectorAll("#gl section").forEach((s) => (s.hidden = q && !s.dataset.ad.includes(q)));
    });
  },
});

S["benzer-universiteler"] = (_, q) => {
  const olcu = q.get("olcu") === "kosinus" ? "kosinus" : "jaccard", n = sayiAl(q, "n", 20, 1, 820);
  const sira = olcu === "jaccard" ? 2 : 3;
  const liste = [...V.uni_ciftleri].sort((x, y) => y[sira] - x[sira] || y[4] - x[4] ||
    pyKarsilastir(UNI[x[0]], UNI[y[0]]) || pyKarsilastir(UNI[x[1]], UNI[y[1]])).slice(0, n);
  return {
    html: `${baslik("Sorgu", "Benzer üniversiteler", `Her üniversitenin alan profili Üniversite–Alan grafındaki kenarlarıdır. Jaccard hangi alanların ortak olduğuna,
        kosinüs ise alanlara kaç kişiyle yatırım yapıldığına bakar ve kadro büyüklüğünden etkilenmez.`)}
      <form class="satir">
        <label>Sıralama ölçüsü<select name="olcu">
          <option value="jaccard"${olcu === "jaccard" ? " selected" : ""}>Jaccard (alan kümeleri)</option>
          <option value="kosinus"${olcu === "kosinus" ? " selected" : ""}>Kosinüs (kişi sayılarıyla)</option></select></label>
        <label>Çift sayısı<input name="n" type="number" min="1" max="820" value="${n}" style="width:100px"></label>
        <button class="ikincil">Güncelle</button>
      </form>
      <table><thead><tr><th>Üniversite</th><th>Üniversite</th><th class="s">Ortak alan</th><th class="s">Jaccard</th><th class="s">Kosinüs</th></tr></thead>
      <tbody>${liste.map(([a, b, j, k, o]) => `<tr><td>${uniL(UNI[a])}</td><td>${uniL(UNI[b])}</td><td class="s">${o}</td>
        <td class="s">${ondalik(j)}</td><td class="s">${ondalik(k)}</td></tr>`).join("")}</tbody></table>`,
    sonra: () => formuBagla("benzer-universiteler"),
  };
};

S.isbirligi = (_, q) => {
  const n = sayiAl(q, "n", 20, 1, 500), ortak = sayiAl(q, "ortak", 2, 1, 20);
  const liste = isbirligiOnerileri(n, ortak);
  return {
    html: `${baslik("Sorgu", "Üniversiteler arası işbirliği önerileri", "Farklı üniversitelerde olup çalışma alanları en çok örtüşen akademisyen çiftleri. Tek ortak alanı olan küçük profillerin listeyi doldurmaması için en az ortak alan şartı konabilir.")}
      <form class="satir">
        <label>Öneri sayısı<input name="n" type="number" min="1" max="500" value="${n}" style="width:100px"></label>
        <label>En az ortak alan<input name="ortak" type="number" min="1" max="20" value="${ortak}" style="width:100px"></label>
        <button class="ikincil">Güncelle</button>
      </form>
      ${liste.length ? `<ol class="sirali">${liste.map((c) => `<li>
        <span>${kisiL(c.a.ad)} <span class="sayi">${h(UNI[c.a.uni])}</span> &nbsp;↔&nbsp; ${kisiL(c.b.ad)} <span class="sayi">${h(UNI[c.b.uni])}</span></span>
        <span class="sayi">${ondalik(c.jaccard)}</span>${cubuk(c.jaccard)}<span class="ek">${etiketler(c.ortak)}</span></li>`).join("")}</ol>`
        : `<p class="uyari">Bu şartla öneri bulunamadı.</p>`}`,
    sonra: () => formuBagla("isbirligi"),
  };
};

S.nadir = () => {
  const kolonlar = [
    { ad: "Alan", deger: (s) => ALAN[s[0]], hucre: (s) => alanL(ALAN[s[0]]) },
    { ad: "Üniversite", deger: (s) => s[1].map((u) => UNI[u]).join(", "), hucre: (s) => s[1].map((u) => uniL(UNI[u])).join(", ") },
    { ad: "Kişi", deger: (s) => s[2], sayi: true },
  ];
  return {
    html: `${baslik("Sorgu", "Nadir alanlar", "Üniversite–Alan grafında bir alanın derecesi, o alanın kaç üniversitede çalışıldığını verir. Aşağıda derecesi 1 ve 2 olan alanlar var.")}
      ${sayilar([[V.nadir["1"].length, "yalnızca 1 üniversitede"], [V.nadir["2"].length, "yalnızca 2 üniversitede"]])}
      <h2>Yalnızca bir üniversitede çalışılan alanlar</h2><div id="t1"></div>
      <h2>Yalnızca iki üniversitede çalışılan alanlar</h2><div id="t2"></div>`,
    sonra: () => {
      tablo(document.getElementById("t1"), kolonlar, V.nadir["1"], { sinir: 150 });
      tablo(document.getElementById("t2"), kolonlar, V.nadir["2"], { sinir: 150 });
    },
  };
};

S.danisman = (_, q) => {
  let sonuc = "";
  const n = sayiAl(q, "n", 15, 1, 100);
  if (q.get("ilgi")) {
    try {
      const ilgiler = q.get("ilgi").split(",").filter((x) => x.trim());
      const uni = q.get("uni") ? uniNo.get(cozumle(uniBul, q.get("uni"), "üniversite")) : null;
      const [liste, eslesme] = danismanOnerisi(ilgiler, n, uni);
      sonuc = `<h2>İlgi alanlarının eşleşmesi</h2><ol class="sirali">
        ${[...eslesme].map(([ilgi, e]) => `<li><span>${h(ilgi)}</span><span class="sayi">${e.dogrudan} doğrudan alan, ${e.dolayli} alt alan</span>
          ${e.kategoriler.length ? `<span class="ek">hiyerarşide: ${e.kategoriler.map((k) => `<a class="b" href="#/hiyerarsi?ac=${kod(k)}">${h(k)}</a>`).join(", ")}</span>` : ""}</li>`).join("")}
        </ol>
        <h2>Danışman önerileri${uni !== null ? ` <small>${h(UNI[uni])}</small>` : ""}</h2>
        ${liste.length ? `<ol class="sirali">${liste.map((s) => `<li><span>${kisiL(s.k.ad)} <span class="sayi">· ${h(UNI[s.k.uni])}</span></span>
          <span class="sayi">${ondalik(s.skor)}</span>${cubuk(s.skor)}<span class="ek">${etiketler(s.eslesen.slice(0, 6))}</span></li>`).join("")}</ol>`
          : `<p class="uyari">Uygun akademisyen bulunamadı. Daha genel bir ifade deneyin.</p>`}
        <p class="not">Skor = 0,7 × kapsama + 0,3 × odak. Kapsama, ilgilerin ne kadarının karşılandığıdır (doğrudan eşleşme 1, yalnızca hiyerarşiden 0,5);
          odak, hocanın alanlarından ilgilerle eşleşenlerin oranıdır.</p>`;
    } catch (e) { if (!(e instanceof Bulunamadi)) throw e; sonuc = hataKutusu(e, "uni"); }
  }
  return {
    html: `${baslik("Sorgu", "Danışman önerisi", "İlgi alanlarınızı virgülle ayırarak yazın. Program alanları doğrudan ve alan hiyerarşisi üzerinden eşleştirip akademisyenleri puanlar.")}
      <form class="satir">
        <label>İlgi alanları<input class="cok-genis" name="ilgi" value="${h(q.get("ilgi") || "")}" placeholder="machine learning, natural language processing, security" required></label>
        <label>Üniversite (isteğe bağlı)<input class="genis" name="uni" list="unis" value="${h(q.get("uni") || "")}" placeholder="Tümü"></label>
        <label>Kaç öneri<input name="n" type="number" min="1" max="100" value="${n}" style="width:90px"></label>
        <button>Öner</button>
      </form>${datalist("unis", UNI)}${sonuc}`,
    sonra: () => formuBagla("danisman"),
  };
};

// ---------------------------------------------------------------- graf yapısı
S.bilesenler = () => {
  const g = V.bilesenler, boy = g.map((x) => x.length), toplam = KISI.length;
  const yalniz = boy.filter((x) => x === 1).length, sayac = {};
  boy.forEach((x) => (sayac[x] = (sayac[x] || 0) + 1));
  return `${baslik("Graf yapısı", "Bağlantılı bileşenler", "Akademisyen benzerlik grafında BFS ile bulunan bileşenler. Aynı bileşendeki iki kişi, ortak alanları olan kişiler zinciriyle birbirine ulaşabilir.")}
    ${sayilar([[g.length, "bileşen"], [boy[0], `kişilik en büyük bileşen (${yuzde(boy[0] / toplam)})`], [yalniz, "yalnız kalan kişi"]])}
    <p class="not">Boyut dağılımı: ${Object.entries(sayac).sort((x, y) => y[0] - x[0]).map(([b, a]) => `${a} × ${b} kişi`).join(" · ")}</p>
    <h2>Ana bileşenin dışında kalanlar</h2>
    ${g.slice(1).map((grup) => {
      const kisiler = grup.map((i) => KISI[i]);
      return `<details><summary>${grup.length === 1 ? h(kisiler[0].ad) : `${grup.length} kişilik grup`}
        <span class="sag">${grup.length === 1 ? "hiç kimseyle ortak alanı yok" : new Set(kisiler.map((k) => k.uni)).size + " üniversite"}</span></summary>
        <div class="ic"><ul class="sirali">${kisiler.map((k) => `<li><span>${kisiL(k.ad)}</span><span class="sayi">${h(UNI[k.uni])}</span></li>`).join("")}</ul></div></details>`;
    }).join("")}`;
};

S.topluluklar = () => {
  const t = V.topluluk;
  if (!t) return `${baslik("Graf yapısı", "Topluluklar")}<p class="uyari">Site oluşturulurken networkx kurulu değildi; topluluk tespiti yapılamadı.</p>`;
  return `${baslik("Graf yapısı", "Topluluklar", `Benzerlik grafında Louvain algoritmasıyla (kenar ağırlığı Jaccard) bulunan topluluklar. En kalabalık üniversitenin payı düşükse
      topluluk üniversite sınırlarını aşıyor demektir.`)}
    ${sayilar([[t.ozet.topluluk, "topluluk (3+ kişi)"], [ondalik(t.modulerlik), "modülerlik"],
      [ondalik(t.ozet.ort_uni_sayisi, 1), "ortalama üniversite sayısı"], [yuzde(t.ozet.ort_baskin_pay), "en kalabalık üniversitenin ortalama payı"]])}
    <p class="not">${t.ozet.birden_cok_uni} topluluk birden çok üniversiteyi kapsıyor.
      ${V.gorseller.genel.some((g) => g[0] === "topluluklar.png") ? `<a class="b" href="gorseller/topluluklar.png" target="_blank" rel="noopener">Topluluk çizimini aç</a>` : ""}</p>
    <div style="margin-top:20px">${t.liste.map((k, i) => `<details><summary><span><span class="serif">Topluluk ${i + 1}</span>
        &nbsp;<span class="soluk">${k.ust_alanlar.map(([a]) => h(ALAN[a])).join(" · ")}</span></span>
        <span class="sag">${k.boyut} kişi · ${k.uni_sayisi} üniversite</span></summary>
      <div class="ic">
        <p class="not">En kalabalık üniversite: ${uniL(UNI[k.baskin_uni])} (${yuzde(k.baskin_pay)})</p>
        <p>Öne çıkan alanlar</p><div class="etiketler">${k.ust_alanlar.map(([a, n]) => `<a class="etiket" href="#/alan/${kod(ALAN[a])}">${h(ALAN[a])} · ${n}</a>`).join("")}</div>
        <p style="margin-top:14px">Üyeler</p>${kisiEtiketleri(k.uyeler.map((x) => KISI[x]))}
      </div></details>`).join("")}</div>`;
};

S.hiyerarsi = (_, q) => {
  const H = V.hiyerarsi, ac = q.get("ac");
  const toplam = (kat) => H.kategori_alanlari[kat].length;
  const icerir = (d) => d.ad === ac || d.cocuklar.some(icerir);
  const dugum = (d, kok) => `<details${kok || (ac && icerir(d)) ? " open" : ""}${d.ad === ac ? ' class="hedef" id="hedef"' : ""}>
    <summary>${h(d.ad)}<span class="sag">${toplam(d.ad)} alan</span></summary>
    <div class="ic">${d.alanlar.length ? `<div class="etiketler" style="margin:4px 0 10px">${d.alanlar.map((a) =>
      `<a class="etiket" href="#/alan/${kod(ALAN[a])}" title="${alanKisileri[a].length} kişi">${h(ALAN[a])}</a>`).join("")}</div>` : ""}
      ${d.cocuklar.map((c) => dugum(c, false)).join("")}</div></details>`;
  return {
    html: `${baslik("Graf yapısı", "Alan hiyerarşisi", `Veri alanları anahtar kelimelere göre bir kategori ağacına yerleştirildi (örneğin AI → ML → DL).
      Sayılar, kategoriye ve alt kategorilerine düşen veri alanı sayısıdır. Hiçbir kategoriye girmeyen ${H.siniflanmayan} alan var.`)}
      <div class="agac">${dugum(H.agac, true)}</div>`,
    sonra: () => document.getElementById("hedef")?.scrollIntoView({ block: "center" }),
  };
};

// ---------------------------------------------------------------- görseller ve ölçüm
S.etkilesimli = (_, q) => {
  const liste = V.etkilesimli;
  if (!liste.length) return `${baslik("Görseller", "Etkileşimli graflar")}<p class="uyari">Etkileşimli graflar üretilmemiş. <code>python site_olustur.py</code> çalıştırın.</p>`;
  const secili = liste.find((e) => e[0] === q.get("g")) || liste[0];
  return `${baslik("Görseller", "Etkileşimli graflar", "Graflar vis-network ile çizildi (etkilesimli.py). Tekerlekle yakınlaştırın, sürükleyerek kaydırın, bir düğüme tıklayınca komşuları sağdaki panelde listelenir. Kütüphane internetten yüklendiği için bağlantı gerekir; büyük graflarda yerleşim birkaç saniye sürebilir.")}
    <div class="sekmeler">${liste.map((e) => `<a href="#/etkilesimli?g=${kod(e[0])}" class="${e === secili ? "secili" : ""}">${h(e[1])}</a>`).join("")}</div>
    <p class="not">${h(secili[2])} <a class="b" href="etkilesimli/${kod(secili[0])}" target="_blank" rel="noopener">Tam ekran aç</a></p>
    <iframe class="cerceve" src="etkilesimli/${kod(secili[0])}" title="${h(secili[1])}"></iframe>`;
};

S.cizimler = () => {
  const g = V.gorseller;
  const kart = (dosya, ad, alt, bag) => `<figure><a href="gorseller/${kod(dosya)}" target="_blank" rel="noopener">
    <img loading="lazy" src="gorseller/${kod(dosya)}" alt="${h(ad)}"></a><figcaption>${bag ? bag : h(ad)}${alt ? `<span>${h(alt)}</span>` : ""}</figcaption></figure>`;
  const bolum = (sozluk, ad, l) => Object.entries(sozluk).sort((x, y) => trSirala(ad(+x[0]), ad(+y[0])))
    .map(([i, d]) => kart(d, ad(+i), "", l(ad(+i)))).join("");
  return `${baslik("Görseller", "Çizimler", "NetworkX ve Matplotlib ile çizilen grafikler (gorsel.py). Büyütmek için resme tıklayın. Bir kişinin, alanın ya da üniversitenin sayfasında da etkileşimli bir çevre çizimi bulunur.")}
    <h2>Genel görünümler</h2><div class="galeri">${g.genel.map(([d, ad, alt]) => kart(d, ad, alt)).join("")}</div>
    <h2>Üniversitelerin çevresi <small>${Object.keys(g.uni).length}</small></h2><div class="galeri kucuk">${bolum(g.uni, (i) => UNI[i], uniL)}</div>
    <h2>En kalabalık alanların çevresi <small>${Object.keys(g.alan).length}</small></h2><div class="galeri kucuk">${bolum(g.alan, (i) => ALAN[i], alanL)}</div>
    <h2>Örnek akademisyenlerin çevresi <small>${Object.keys(g.kisi).length}</small></h2><div class="galeri kucuk">${bolum(g.kisi, (i) => KISI[i].ad, kisiL)}</div>
    <p class="not">Diğer kişiler ve alanlar için de çizim üretmek isterseniz: <code>python main.py</code> → 14) Görselleştirme.</p>`;
};

S.performans = () => {
  const p = V.performans;
  const gercek = p.filter((s) => s.kaynak === "gerçek").at(-1);
  return `${baslik("Ölçüm", "Performans: tüm çiftler ve inverted index", `Benzerlik grafı iki yöntemle kuruldu. (a) her akademisyen çiftini karşılaştırır, (b) önce alan → akademisyenler
      sözlüğü (inverted index) kurup yalnızca en az bir ortak alanı olan çiftlere bakar. Sentetik satırlarda veri çoğaltılarak büyütüldü. Süreler siteyi oluşturan bilgisayarda ölçüldü.`)}
    ${gercek ? sayilar([[`${ondalik(gercek.hizlanma, 1)}×`, `gerçek veride hızlanma (n = ${gercek.n})`],
      [gercek.ciftler_a, "(a) karşılaştırılan çift"], [gercek.ciftler_b, "(b) karşılaştırılan çift"]]) : ""}
    <table><thead><tr><th class="s">n</th><th>Veri</th><th class="s">(a) çift</th><th class="s">(b) çift</th>
      <th class="s">(a) süre (sn)</th><th class="s">(b) süre (sn)</th><th class="s">Hızlanma</th><th>Sonuç aynı mı</th></tr></thead><tbody>
      ${p.map((s) => `<tr><td class="s">${sayiYaz(s.n)}</td><td class="soluk">${h(s.kaynak)}</td><td class="s">${sayiYaz(s.ciftler_a)}</td>
        <td class="s">${sayiYaz(s.ciftler_b)}</td><td class="s">${ondalik(s.sure_a, 4)}</td><td class="s">${ondalik(s.sure_b, 4)}</td>
        <td class="s">${ondalik(s.hizlanma, 1)}×</td><td>${s.ayni ? "evet" : "HAYIR"}</td></tr>`).join("")}
    </tbody></table>
    ${V.gorseller.genel.some((g) => g[0] === "performans.png") ? `<figure class="tek"><img src="gorseller/performans.png" alt="Performans grafiği"></figure>` : ""}`;
};

S.veri = () => {
  const r = V.rapor, b = V.bozuk_ornek;
  const rapor = (x) => `${sayilar([[x.toplam, "okunan kayıt"], [x.gecerli, "geçerli"], [x.hatalar.length, "hatalı ya da düzeltilen"]])}
    ${x.hatalar.length ? `<table><thead><tr><th class="s">Satır</th><th>Sebep</th></tr></thead><tbody>
      ${x.hatalar.map((e) => `<tr><td class="s">${e.satir}</td><td>${h(e.sebep)}</td></tr>`).join("")}</tbody></table>`
      : `<p class="not">Hatalı satır yok.</p>`}`;
  const n = r.normalizasyon;
  return `${baslik("Veri", "Veri raporu", "Veri okunurken eksik, hatalı ve tekrarlı satırlar ayıklanır (data.py); aynı alanın farklı yazımları birleştirilir (normalizasyon.py).")}
    <h2>${h(r.dosya)}</h2>${rapor(r)}
    ${n ? `<h2>Alan normalizasyonu <small>${n.once} farklı yazım → ${n.sonra} alan</small></h2>
      <table><thead><tr><th>Birleşen alan</th><th>Veride geçen yazımlar</th></tr></thead><tbody>
      ${n.birlesenler.map((x) => `<tr><td>${alanNo.has(x.ad) ? alanL(x.ad) : h(x.ad)}</td><td class="soluk">${x.yazimlar.map(h).join(" · ")}</td></tr>`).join("")}
      </tbody></table>` : ""}
    ${b ? `<h2>Hata yakalama örneği: ${h(b.dosya)}</h2>
      <p class="aciklama">Bilerek bozulmuş örnek dosya. Program bu satırları atlayıp nedenini raporlar, çökmez.</p>${rapor(b)}` : ""}`;
};

// ================================================================ yönlendirme
function yonlendir() {
  const [yol, sorgu = ""] = location.hash.replace(/^#\/?/, "").split("?");
  const parcalar = yol.split("/"), sayfa = parcalar[0];
  let arguman = "";
  try { arguman = parcalar.length > 1 ? decodeURIComponent(parcalar.slice(1).join("/")) : ""; } catch { arguman = parcalar.slice(1).join("/"); }
  const q = new URLSearchParams(sorgu);
  const ana = { kisi: "akademisyenler", alan: "alanlar", universite: "universiteler" }[sayfa] ?? sayfa;
  document.querySelectorAll(".yan nav a").forEach((a) => a.classList.toggle("secili", a.dataset.sayfa === ana));

  const fonk = S[sayfa];
  if (!fonk) { icerik.innerHTML = `<h1>Sayfa bulunamadı</h1><p><a class="b" href="#/">Genel bakışa dön</a></p>`; return; }
  try {
    const sonuc = fonk(arguman, q);
    icerik.innerHTML = typeof sonuc === "string" ? sonuc : sonuc.html;
    if (sonuc.sonra) sonuc.sonra();
  } catch (e) {
    if (!(e instanceof Bulunamadi)) { console.error(e); icerik.innerHTML = `<h1>Bir hata oluştu</h1><p class="uyari">${h(e.message)}</p>`; return; }
    icerik.innerHTML = `<h1>Bulunamadı</h1>` + hataKutusu(e);
  }
  if (!sorgu || !q.has("ac")) window.scrollTo(0, 0);
  document.title = (icerik.querySelector("h1")?.textContent || "") + " — Akademik Uzmanlık Ağı";
}
window.addEventListener("hashchange", yonlendir);
yonlendir();

// ================================================================ üst arama kutusu
(() => {
  const girdi = document.getElementById("arama"), kutu = document.getElementById("arama-sonuc");
  let zamanlayici, secili = -1;
  const kapat = () => { kutu.hidden = true; secili = -1; };
  const baglantilar = () => [...kutu.querySelectorAll("a")];
  function isaretle(i) {
    const l = baglantilar(); if (!l.length) return;
    secili = (i + l.length) % l.length;
    l.forEach((a, j) => a.classList.toggle("aktif", j === secili));
    l[secili].scrollIntoView({ block: "nearest" });
  }
  function icerenler(adaylar, aranan) {      // önce yazılanla başlayanlar, sonra içinde geçenler
    const bas = [], ic = [];
    adaylar.forEach((a) => {
      const s = sadelestir(a);
      if (s.startsWith(aranan) || s.includes(" " + aranan)) bas.push(a); else if (s.includes(aranan)) ic.push(a);
    });
    return [...bas.sort(trSirala), ...ic.sort(trSirala)];
  }
  function ara() {
    const metin = girdi.value.trim();
    if (metin.length < 2) return kapat();
    const aranan = sadelestir(metin);
    let kisiler = icerenler(KISI_ADLARI, aranan), alanlar = icerenler(ALAN, aranan), unis = icerenler(UNI, aranan);
    const [kisa] = uniBul(metin);
    if (kisa && !unis.includes(kisa)) unis.unshift(kisa);
    if (!kisiler.length && !alanlar.length && !unis.length) { kisiler = kisiBul(metin)[1]; alanlar = alanBul(metin)[1]; }
    const grup = (ad, liste, satir) => liste.length ? `<div class="tur">${ad}</div>` + liste.map(satir).join("") : "";
    const html =
      grup("Akademisyenler", kisiler.slice(0, 6), (a) => `<a href="#/kisi/${kod(a)}"><span>${h(a)}</span><span>${h(UNI[KISI[kisiNo.get(a)].uni])}</span></a>`) +
      grup("Alanlar", alanlar.slice(0, 6), (a) => `<a href="#/alan/${kod(a)}"><span>${h(a)}</span><span>${alanKisileri[alanNo.get(a)].length} kişi</span></a>`) +
      grup("Üniversiteler", unis.slice(0, 4), (u) => `<a href="#/universite/${kod(u)}"><span>${h(u)}</span><span>${uniKisileri[uniNo.get(u)].length} kişi</span></a>`);
    kutu.innerHTML = html || `<div class="bos">“${h(metin)}” için sonuç yok.</div>`;
    kutu.hidden = false; secili = -1;
    if (html) isaretle(0);
  }
  girdi.addEventListener("input", () => { clearTimeout(zamanlayici); zamanlayici = setTimeout(ara, 100); });
  girdi.addEventListener("focus", () => { if (girdi.value.trim().length >= 2) ara(); });
  girdi.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown") { e.preventDefault(); isaretle(secili + 1); }
    else if (e.key === "ArrowUp") { e.preventDefault(); isaretle(secili - 1); }
    else if (e.key === "Enter") { const a = baglantilar()[secili]; if (a) { location.hash = a.getAttribute("href"); girdi.value = ""; girdi.blur(); kapat(); } }
    else if (e.key === "Escape") { kapat(); girdi.blur(); }
  });
  kutu.addEventListener("click", () => { kapat(); girdi.value = ""; });
  document.addEventListener("mousedown", (e) => { if (!e.target.closest(".arama")) kapat(); });
  document.addEventListener("keydown", (e) => {
    if (e.key === "/" && !["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement.tagName)) { e.preventDefault(); girdi.focus(); }
  });
})();

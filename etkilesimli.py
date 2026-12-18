"""
Bonus: Etkileşimli graf (tarayıcıda açılır, yakınlaştırılabilir, düğümlere tıklanabilir).

pyvis kuruluysa pyvis kullanılır (pip install pyvis). Kurulu değilse aynı
işi yapan vis-network JavaScript kütüphanesiyle kendi HTML dosyamızı yazarız;
pyvis de arka planda bu kütüphaneyi kullanır. İnternet bağlantısı yalnızca
HTML açılırken kütüphaneyi indirmek için gerekir.
"""

import html
import json
import os

RENK = {"kisi": "#2e86c1", "alan": "#e67e22", "uni": "#27ae60"}
VIS_JS = "https://unpkg.com/vis-network@9.1.9/standalone/umd/vis-network.min.js"


def _dugum_bilgisi(ag, d):
    """Düğümün üzerine gelince / tıklayınca görünecek açıklama."""
    tur, ad = d
    if tur == "kisi":
        h = ag.kisiler.get(ad)
        if h:
            return f"{h.unvan} {h.ad}".strip() + f"\n{h.universite}\nAlanlar:\n- " + "\n- ".join(sorted(h.alanlar))
    if tur == "alan":
        return f"Alan: {ad}\n{ag.g_aa.degree(d)} akademisyen"
    if tur == "uni":
        return f"Üniversite: {ad}\n{len(ag.universiteler.get(ad, []))} akademisyen"
    return ad


def _veri_hazirla(ag, g, esik=0.0):
    """Kendi grafımızdan vis-network için düğüm/kenar listeleri."""
    kenarlar = [(u, v, w) for u, v, w in g.edges() if w >= esik]
    kullanilan = {u for u, _, _ in kenarlar} | {v for _, v, _ in kenarlar}
    kimlik = {d: i for i, d in enumerate(sorted(kullanilan))}
    derece = {}
    for u, v, _ in kenarlar:
        derece[u] = derece.get(u, 0) + 1
        derece[v] = derece.get(v, 0) + 1
    dugumler = [{
        "id": kimlik[d], "label": d[1], "group": d[0],
        "title": _dugum_bilgisi(ag, d),
        "color": RENK.get(d[0], "#888"),
        "value": derece[d],
    } for d in kimlik]
    kenar_listesi = [{"from": kimlik[u], "to": kimlik[v], "value": round(w, 3),
                      "title": f"ağırlık: {w:.3g}"} for u, v, w in kenarlar]
    return dugumler, kenar_listesi


def _pyvis_ile(dugumler, kenarlar, dosya, baslik):
    from pyvis.network import Network
    net = Network(height="850px", width="100%", heading=baslik, cdn_resources="remote")
    for d in dugumler:
        net.add_node(d["id"], label=d["label"], title=d["title"], color=d["color"], value=d["value"])
    for k in kenarlar:
        net.add_edge(k["from"], k["to"], value=k["value"], title=k["title"])
    net.barnes_hut()
    net.write_html(dosya)


def _kendi_html(dugumler, kenarlar, dosya, baslik):
    sablon = """<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><title>__BASLIK__</title>
<script src="__VIS__"></script>
<style>
 body{margin:0;font-family:system-ui,sans-serif;display:flex;height:100vh}
 #ag{flex:1} #panel{width:320px;padding:14px;border-left:1px solid #ddd;overflow:auto;font-size:13px}
 #panel pre{white-space:pre-wrap;font-family:inherit} input{width:100%;padding:6px;box-sizing:border-box}
 .r{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:4px}
</style></head><body>
<div id="ag"></div>
<div id="panel">
 <h3 style="margin-top:0">__BASLIK__</h3>
 <input id="ara" placeholder="Düğüm ara (ad yazıp Enter)">
 <p><span class="r" style="background:#2e86c1"></span>akademisyen
    <span class="r" style="background:#e67e22"></span>alan
    <span class="r" style="background:#27ae60"></span>üniversite</p>
 <p>Tekerlek: yakınlaştır · sürükle: kaydır · düğüme tıkla: ayrıntı</p>
 <pre id="bilgi">Bir düğüme tıklayın.</pre>
</div>
<script>
const nodes = new vis.DataSet(__DUGUMLER__);
const edges = new vis.DataSet(__KENARLAR__);
const net = new vis.Network(document.getElementById("ag"), {nodes, edges}, {
  nodes:{shape:"dot", scaling:{min:4,max:40}, font:{size:12}},
  edges:{color:{opacity:0.25}, scaling:{min:0.5,max:4}},
  physics:{solver:"barnesHut", stabilization:{iterations:200}},
  interaction:{hover:true, tooltipDelay:120}
});
net.on("click", p => {
  if (!p.nodes.length) return;
  const n = nodes.get(p.nodes[0]);
  const komsu = net.getConnectedNodes(n.id).map(i => nodes.get(i).label).sort();
  document.getElementById("bilgi").textContent =
    n.title + "\\n\\nKomşular (" + komsu.length + "):\\n- " + komsu.join("\\n- ");
});
document.getElementById("ara").addEventListener("keydown", e => {
  if (e.key !== "Enter") return;
  const q = e.target.value.toLocaleLowerCase("tr");
  const n = nodes.get().find(x => x.label.toLocaleLowerCase("tr").includes(q));
  if (n) { net.selectNodes([n.id]); net.focus(n.id, {scale:1.2, animation:true});
           net.body.emitter.emit("click", {nodes:[n.id]}); }
});
</script></body></html>"""
    metin = (sablon.replace("__BASLIK__", html.escape(baslik))
                   .replace("__VIS__", VIS_JS)
                   .replace("__DUGUMLER__", json.dumps(dugumler, ensure_ascii=False))
                   .replace("__KENARLAR__", json.dumps(kenarlar, ensure_ascii=False)))
    with open(dosya, "w", encoding="utf-8") as f:
        f.write(metin)


def etkilesimli_html(ag, g, dosya, baslik, esik=0.0):
    """Grafı etkileşimli HTML olarak kaydeder. `esik`: bu ağırlığın altındaki
    kenarlar atlanır (benzerlik grafını sadeleştirmek için). Dönüş: (dosya, yöntem)"""
    os.makedirs(os.path.dirname(dosya) or ".", exist_ok=True)
    dugumler, kenarlar = _veri_hazirla(ag, g, esik)
    try:
        _pyvis_ile(dugumler, kenarlar, dosya, baslik)
        return dosya, "pyvis"
    except ImportError:
        _kendi_html(dugumler, kenarlar, dosya, baslik)
        return dosya, "vis-network (pyvis kurulu değil)"

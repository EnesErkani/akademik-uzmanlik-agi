"""
Kendi graf yapımız: yönsüz, ağırlıklı, komşuluk sözlüğü (adjacency dict) ile.

_adj = {düğüm: {komşu: ağırlık, ...}, ...}
Kenar eklemek O(1), komşuları gezmek O(derece) sürer.
"""


class Graph:
    def __init__(self):
        self._adj = {}

    def add_node(self, node):
        """Düğüm yoksa ekler; varsa bir şey yapmaz."""
        if node not in self._adj:
            self._adj[node] = {}

    def add_edge(self, u, v, weight=1):
        """Yönsüz kenar ekler. Kenar zaten varsa ağırlık üzerine eklenir.
        Kendine kenar (u == v) eklenmez."""
        if u == v:          
            return
        self.add_node(u)
        self.add_node(v)
        self._adj[u][v] = self._adj[u].get(v, 0) + weight
        self._adj[v][u] = self._adj[v].get(u, 0) + weight

    def neighbors(self, node):
        """{komşu: ağırlık} sözlüğünün kopyasını döndürür."""
        return dict(self._adj.get(node, {}))

    def degree(self, node):
        """Komşu sayısı (ağırlıktan bağımsız)."""
        return len(self._adj.get(node, {}))

    def nodes(self):
        """Tüm düğümlerin listesi."""
        return list(self._adj.keys())

    def has_node(self, node):
        return node in self._adj

    def weight(self, u, v):
        """u-v kenarının ağırlığı; kenar yoksa 0."""
        return self._adj.get(u, {}).get(v, 0)

    def edges(self):
        """Her kenarı bir kez (u, v, ağırlık) olarak döndürür."""
        goruldu = set()
        sonuc = []
        for u, komsular in self._adj.items():
            for v, w in komsular.items():
                if (v, u) not in goruldu:
                    sonuc.append((u, v, w))
                    goruldu.add((u, v))
        return sonuc

    def __len__(self):
        return len(self._adj)


if __name__ == "__main__":
    # Küçük el testi
    g = Graph()
    g.add_edge(("kisi", "Ayşe"), ("alan", "ML"))
    g.add_edge(("kisi", "Mehmet"), ("alan", "ML"))
    g.add_edge(("alan", "ML"), ("alan", "NLP"), weight=2)
    g.add_edge(("alan", "ML"), ("alan", "NLP"), weight=1)   # ağırlık 3 olmalı

    print("düğüm sayısı:", len(g))                         # 4
    print("ML derecesi :", g.degree(("alan", "ML")))       # 3
    print("ML-NLP ağırlık:", g.weight(("alan", "ML"), ("alan", "NLP")))  # 3
    print("ML komşuları:", g.neighbors(("alan", "ML")))
    print("kenarlar    :", g.edges())

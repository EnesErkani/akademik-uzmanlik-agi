"""
Bonus: Alan hiyerarşisi.

Veride 700'den fazla ayrıntılı alan var ("Advanced Neural Network Applications",
"Topic Modeling" ...). Burada elle tanımlanmış bir kategori ağacı kuruyoruz:

    Computer Science
    └── Artificial Intelligence
        └── Machine Learning
            └── Deep Learning
    ...

Her veri alanı, adında geçen anahtar kelimelere göre bir veya daha fazla
kategoriye yerleştirilir. Bir alan "Deep Learning" altına düştüyse otomatik
olarak "Machine Learning" ve "Artificial Intelligence" altında da sayılır.
Danışman önerisi bu ağacı kullanarak, kullanıcı "Machine Learning" yazdığında
adında "machine learning" geçmeyen ama ML'nin alt alanı olan alanları da
(ör. "Advanced Neural Network Applications") bulabilir.
"""

KOK = "Computer Science"

# kategori -> üst kategori
UST = {
    "Artificial Intelligence": KOK,
    "Machine Learning": "Artificial Intelligence",
    "Deep Learning": "Machine Learning",
    "Natural Language Processing": "Artificial Intelligence",
    "Computer Vision": "Artificial Intelligence",
    "Robotics": "Artificial Intelligence",
    "Optimization and Metaheuristics": "Artificial Intelligence",
    "Security and Cryptography": KOK,
    "Networks and Distributed Systems": KOK,
    "Internet of Things": "Networks and Distributed Systems",
    "Software Engineering": KOK,
    "Data Science": KOK,
    "Theory and Algorithms": KOK,
    "Quantum Computing": "Theory and Algorithms",
    "Computer Systems and Architecture": KOK,
    "Health and Bioinformatics": KOK,
    "Medical Image Analysis": "Health and Bioinformatics",
    "Computer Graphics and Visualization": KOK,
    "Human-Computer Interaction": KOK,
    "Computing Education": "Human-Computer Interaction",
    "Signal Processing and Control": KOK,
}

# kategori -> alan adında aranacak küçük harfli parçalar
ANAHTAR_KELIMELER = {
    "Artificial Intelligence": ["artificial intelligence", "intelligent", "knowledge representation",
                                "automated reasoning", "multi-agent", "agentic", "fuzzy",
                                "swarm", "immune systems", "cognitive robotics", "problem solving",
                                "explainable", "responsible ai", "human - ai", " ai", "ai-based",
                                "ai in", "rough sets"],
    "Machine Learning": ["machine learning", "reinforcement learning", "few-shot", "domain adaptation",
                         "classification", "clustering", "bandit", "bayesian", "recommender",
                         "anomaly detection", "imbalanced", "adversarial robustness", "elm",
                         "pattern recognition", "mixture models", "stochastic gradient"],
    "Deep Learning": ["neural network", "deep learning", "generative adversarial", "graph neural",
                      "large language model", "physics-informed neural"],
    "Natural Language Processing": ["natural language", "nlp", "text", "topic modeling", "sentiment",
                                    "speech", "translation", "linguistic", "dialogue", "hate speech",
                                    "misinformation", "spam", "language model", "phonetics", "syntax"],
    "Computer Vision": ["image", "vision", "video", "face ", "face recognition", "gesture", "pose",
                        "3d", "handwritten", "object detection", "gait", "remote sensing", "sar ",
                        "synthetic aperture", "license plate", "road and building extraction",
                        "activity recognition", "emotion and mood recognition"],
    "Robotics": ["robot", "autonomous", "uav", "path planning", "locomotion", "teleoperation",
                 "haptic", "mobile robots"],
    "Optimization and Metaheuristics": ["optimization", "metaheuristic", "evolutionary", "scheduling",
                                        "routing", "multi-criteria decision", "timetabling",
                                        "line balancing"],
    "Security and Cryptography": ["security", "cryptograph", "privacy", "malware", "intrusion",
                                  "authentication", "forensic", "steganograph", "watermark",
                                  "blockchain", "phishing", "biometric", "trust", "access control",
                                  "unclonable", "encryption", "cybercrime", "e-voting",
                                  "digital rights", "cybersecurity", "coding theory"],
    "Networks and Distributed Systems": ["wireless", "sensor network", "ad hoc", "network traffic",
                                         "network packet", "software-defined", "5g", "mimo", "ofdm",
                                         "cloud", "distributed", "peer-to-peer", "satellite",
                                         "vehicular", "optical network", "computer networks",
                                         "interconnection network", "delay-tolerant", "caching",
                                         "network management", "time synchronization", "ipv6",
                                         "cognitive radio", "cooperative communication",
                                         "nanonetworks", "noma", "optical wireless",
                                         "localization technologies", "rfid"],
    "Internet of Things": ["iot", "internet of things", "edge/fog", "arduino", "smart cities"],
    "Software Engineering": ["software", "model-driven", "formal method", "verification",
                             "testing", "programming", "service-oriented", "business process",
                             "petri net", "program analysis", "type systems", "mobile and web applications",
                             "model checking", "linearizability", "concurrency"],
    "Data Science": ["data mining", "big data", "bigdata", "information retrieval", "analytics",
                     "forecasting", "time series", "semantic web", "ontolog", "database",
                     "data science", "data management", "data visualization", "data representation",
                     "data analytics", "churn", "complex network", "network science",
                     "data warehouse", "scientometrics", "computational social", "social media",
                     "opinion dynamics", "geographic information", "spatial decision",
                     "fraud detection", "traffic prediction", "statistic"],
    "Theory and Algorithms": ["algorithm", "graph theory", "complexity", "combinatori", "logic",
                              "compression", "matrix theory", "graph labeling", "computational geometry",
                              "automatic programming", "numerical", "differential equations",
                              "concurrency theory", "linearizability", "model checking",
                              "automata", "error correcting code", "number theory", "mathematical",
                              "simulation", "statistic"],
    "Quantum Computing": ["quantum computing", "quantum information"],
    "Computer Systems and Architecture": ["architecture", "parallel", "gpu", "fpga", "vlsi", "embedded",
                                          "hardware", "compiler", "system-on-chip", "real-time",
                                          "high performance computing", "computer arithmetic",
                                          "energy efficiency in computing", "data storage",
                                          "heterogeneous systems", "server systems",
                                          "residue arithmetic", "circuit"],
    "Health and Bioinformatics": ["bioinformatics", "genom", "protein", "drug discovery", "health",
                                  "ecg", "eeg", "brain", "gene ", "gene expression", "dna",
                                  "biomedical", "medical", "cancer detection", "covid-19 diagnosis",
                                  "vital sign", "electromyography", "heart rate", "phylogenetic",
                                  "genetic variation", "immunoinformatics", "transcriptomics",
                                  "enzyme structure"],
    "Medical Image Analysis": ["medical image", "medical imaging", "radiomics", "retinal imaging",
                               "cell image", "dental radiography", "breast imaging", "brain tumor",
                               "blood diseases", "cancer detection", "covid-19 diagnosis",
                               "biomedical image", "cardiac imaging", "melanoma"],
    "Computer Graphics and Visualization": ["graphics", "visualization", "3d shape", "animation",
                                            "mesh generation", "visual attention", "saliency",
                                            "visual perception"],
    "Human-Computer Interaction": ["human", "multimedia", "user interface", "usability", "virtual reality",
                                   "augmented reality", "accessibility", "eye tracking", "gaze",
                                   "immersive", "assistive technology", "technology adoption",
                                   "brain-computer"],
    "Computing Education": ["education", "e-learning", "tutoring", "blended learning",
                            "online learning", "teaching and learning programming",
                            "experimental learning", "mobile learning"],
    "Signal Processing and Control": ["signal", "filter", "control systems", "audio", "radar",
                                      "antenna", "fault diagnosis", "denoising", "sensor fusion",
                                      "compressive sensing", "control of nonlinear",
                                      "adaptive control", "chaos", "inertial sensor", "dynamical systems"],
}


def ust_zincir(kategori):
    """Kategorinin kendisi ve köke kadar tüm üstleri: DL -> [DL, ML, AI, CS]."""
    zincir = []
    while kategori is not None:
        zincir.append(kategori)
        kategori = UST.get(kategori)
    return zincir


def alt_kategoriler(kategori):
    """Kategorinin kendisi ve bütün alt kategorileri."""
    sonuc = {kategori}
    degisti = True
    while degisti:
        degisti = False
        for alt, ust in UST.items():
            if ust in sonuc and alt not in sonuc:
                sonuc.add(alt)
                degisti = True
    return sonuc


def alan_kategorileri(alan):
    """Bir veri alanının doğrudan düştüğü kategoriler (anahtar kelimeye göre)."""
    k = " " + alan.lower() + " "
    return {kat for kat, kelimeler in ANAHTAR_KELIMELER.items()
            if any(kelime in k for kelime in kelimeler)}


class AlanHiyerarsisi:
    """Veri alanlarını kategori ağacına yerleştirir."""

    def __init__(self, alanlar):
        self.dogrudan = {}                       # kategori -> doğrudan düşen alanlar
        self.siniflanmayan = []
        for alan in alanlar:
            katlar = alan_kategorileri(alan)
            if not katlar:
                self.siniflanmayan.append(alan)
            for kat in katlar:
                self.dogrudan.setdefault(kat, set()).add(alan)

    def kategori_alanlari(self, kategori):
        """Kategoriye ve tüm alt kategorilerine düşen veri alanları."""
        sonuc = set()
        for kat in alt_kategoriler(kategori):
            sonuc |= self.dogrudan.get(kat, set())
        return sonuc

    def kategoriler(self):
        return [KOK] + list(UST)

    def agac_satirlari(self, kategori=KOK, girinti=""):
        """Ağacı metin olarak verir; her kategoride kaç veri alanı olduğu yazılır."""
        satirlar = [f"{girinti}{kategori}  ({len(self.kategori_alanlari(kategori))} alan)"]
        cocuklar = sorted(k for k, u in UST.items() if u == kategori)
        for c in cocuklar:
            satirlar += self.agac_satirlari(c, girinti + "    ")
        return satirlar

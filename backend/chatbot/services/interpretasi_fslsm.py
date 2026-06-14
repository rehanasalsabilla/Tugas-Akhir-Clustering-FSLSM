import numpy as np


# =====================================================
# KONFIGURASI INTERPRETASI
# =====================================================

BALANCED_THRESHOLD = 1
STRONG_THRESHOLD   = 3

# =====================================================
# DIMENSION POLES — SESUAI ILS_QUESTIONS
#
# Skema scoring ILS:
#   Pilihan A (+1) = kutub POSITIF
#   Pilihan B (-1) = kutub NEGATIF
#
# active_reflective : A=Active(+1),     B=Reflective(-1)
# sensing_intuitive : A=Sensing(+1),    B=Intuitive(-1)
# visual_verbal     : A=Visual(+1),     B=Verbal(-1)
# sequential_global : A=Sequential(+1), B=Global(-1)
#
# Sehingga:
#   skor > 0  → kutub POSITIF (A)
#   skor < 0  → kutub NEGATIF (B)
# =====================================================

DIMENSION_POLES = {
    "active_reflective": ("Active",     "Reflective"),
    "sensing_intuitive": ("Sensing",    "Intuitive"),
    "visual_verbal"    : ("Visual",     "Verbal"),
    "sequential_global": ("Sequential", "Global"),
}

# Mapping dimensi ke nama kategori FSLSM
DIMENSION_CATEGORY = {
    "active_reflective": "processing",
    "sensing_intuitive": "perception",
    "visual_verbal"    : "input",
    "sequential_global": "understanding",
}


# =====================================================
# INTERPRETASI DIMENSI FSLSM
# =====================================================

def interpret_dimension(nilai, positive_label, negative_label):
    """
    Interpretasi satu dimensi FSLSM berdasarkan skor ILS.

    Range skor: -11 s/d +11
    - abs(nilai) <= BALANCED_THRESHOLD (1) : Balanced
    - nilai > STRONG_THRESHOLD (3)         : positive_label (kuat)
    - 0 < nilai <= STRONG_THRESHOLD        : positive_label (moderat)
    - -STRONG_THRESHOLD <= nilai < 0       : negative_label (moderat)
    - nilai < -STRONG_THRESHOLD            : negative_label (kuat)
    """

    if abs(nilai) <= BALANCED_THRESHOLD:
        return {
            "label"   : "Balanced",
            "strength": "balanced",
            "score"   : round(float(nilai), 2),
        }

    if nilai > 0:
        strength = "kuat" if nilai > STRONG_THRESHOLD else "moderat"
        return {
            "label"   : positive_label,
            "strength": strength,
            "score"   : round(float(nilai), 2),
        }

    # nilai < 0
    strength = "kuat" if nilai < -STRONG_THRESHOLD else "moderat"
    return {
        "label"   : negative_label,
        "strength": strength,
        "score"   : round(float(nilai), 2),
    }


# =====================================================
# INTERPRETASI 1 PROFIL SISWA / CLUSTER
# =====================================================

def interpretasi_fslsm_single(skor):
    """
    Interpretasi lengkap 4 dimensi FSLSM dari dict skor.

    skor: dict dengan key sesuai FSLSM_FEATURES:
        {
            'active_reflective': float,
            'sensing_intuitive': float,
            'visual_verbal'    : float,
            'sequential_global': float,
        }

    Returns dict dengan key: processing, perception, input, understanding
    """
    result = {}
    for dim, (pos, neg) in DIMENSION_POLES.items():
        category        = DIMENSION_CATEGORY[dim]
        result[category] = interpret_dimension(skor[dim], pos, neg)
    return result


# =====================================================
# LABEL HUMAN READABLE
# =====================================================

def generate_human_label(interpretasi):

    def format_dim(data, dim_name):

        label = data["label"]
        strength = data["strength"]

        # Balanced
        if label == "Balanced":

            if dim_name == "visual":
                return "Visual/Verbal (Balanced)"

            elif dim_name == "sensing":
                return "Sensing/Intuitive (Balanced)"

            elif dim_name == "active":
                return "Active/Reflective (Balanced)"

            elif dim_name == "sequential":
                return "Sequential/Global (Balanced)"

        # Non-balanced
        if strength == "kuat":
            return f"{label} (Kuat)"

        elif strength == "moderat":
            return f"{label} (Moderat)"

        return label

    visual = format_dim(
        interpretasi["input"],
        "visual"
    )

    sensing = format_dim(
        interpretasi["perception"],
        "sensing"
    )

    sequential = format_dim(
        interpretasi["understanding"],
        "sequential"
    )

    active = format_dim(
        interpretasi["processing"],
        "active"
    )

    return (
        f"{visual} - "
        f"{sensing} - "
        f"{sequential} - "
        f"{active}"
    )


# =====================================================
# DESKRIPSI CLUSTER
# =====================================================

def generate_description(interpretasi):
    """
    Generate deskripsi naratif profil gaya belajar cluster.
    """
    inp  = interpretasi["input"]
    proc = interpretasi["processing"]
    und  = interpretasi["understanding"]
    perc = interpretasi["perception"]

    return (
        f"Siswa pada cluster ini cenderung memiliki preferensi belajar "
        f"{inp['label']} dengan karakter {proc['label']} "
        f"dan pola pemahaman {und['label']}. "
        f"Dimensi persepsi menunjukkan kecenderungan {perc['label']}."
    )


# =====================================================
# REKOMENDASI PEMBELAJARAN
# =====================================================

def generate_recommendation(interpretasi):
    """
    Generate rekomendasi strategi pembelajaran berdasarkan interpretasi.
    """
    rekomendasi = []

    # INPUT
    if interpretasi["input"]["label"] == "Visual":
        rekomendasi.append(
            "Gunakan video, diagram, ilustrasi visual, dan mindmap."
        )
    elif interpretasi["input"]["label"] == "Verbal":
        rekomendasi.append(
            "Gunakan teks, diskusi, membaca materi, dan penjelasan verbal."
        )

    # PROCESSING
    if interpretasi["processing"]["label"] == "Active":
        rekomendasi.append(
            "Dorong praktik langsung, simulasi, dan diskusi kelompok."
        )
    elif interpretasi["processing"]["label"] == "Reflective":
        rekomendasi.append(
            "Berikan waktu refleksi dan pembelajaran mandiri."
        )

    # UNDERSTANDING
    if interpretasi["understanding"]["label"] == "Sequential":
        rekomendasi.append(
            "Materi diberikan secara bertahap step-by-step."
        )
    elif interpretasi["understanding"]["label"] == "Global":
        rekomendasi.append(
            "Berikan gambaran besar materi sebelum detail pembelajaran."
        )

    # PERCEPTION
    if interpretasi["perception"]["label"] == "Sensing":
        rekomendasi.append(
            "Gunakan contoh konkret dan latihan praktis."
        )
    elif interpretasi["perception"]["label"] == "Intuitive":
        rekomendasi.append(
            "Dorong eksplorasi konsep dan hubungan antar ide."
        )

    return " ".join(rekomendasi)


# =====================================================
# BUILD CLUSTER PROFILE
# =====================================================

def build_cluster_profile(X_raw, labels):
    """
    Hitung rata-rata skor ILS per cluster dari data asli (X_raw).
    Noise (label == -1) di-exclude.

    X_raw  : np.ndarray shape (n_siswa, 4) — skor ILS asli sebelum scaling
    labels : np.ndarray shape (n_siswa,)   — label cluster

    Returns:
        dict { cluster_id: { 'active_reflective': float, ... } }
    """
    labels = np.array(labels)
    profile = {}

    for label in set(labels):
        if int(label) == -1:
            continue

        cluster_data = X_raw[labels == label]
        if len(cluster_data) == 0:
            continue

        profile[int(label)] = {
            "active_reflective": round(float(np.mean(cluster_data[:, 0])), 2),
            "sensing_intuitive": round(float(np.mean(cluster_data[:, 1])), 2),
            "visual_verbal"    : round(float(np.mean(cluster_data[:, 2])), 2),
            "sequential_global": round(float(np.mean(cluster_data[:, 3])), 2),
            "cluster_size"     : int(len(cluster_data)),
        }

    return profile


# =====================================================
# GENERATE ALL CLUSTER INTERPRETATION
# =====================================================

def generate_cluster_interpretation(X_raw, labels):
    """
    Generate interpretasi lengkap untuk semua cluster.

    Returns:
        dict { cluster_id: {
            'cluster_name': str,
            'label'       : str,
            'interpretasi': dict,
            'deskripsi'   : str,
            'rekomendasi' : str,
            'profile'     : dict,
        }}
    """
    cluster_profiles = build_cluster_profile(X_raw, labels)
    hasil = {}

    for cluster_id, skor in cluster_profiles.items():
        interpretasi = interpretasi_fslsm_single(skor)

        hasil[int(cluster_id)] = {
            "cluster_name": f"Cluster {cluster_id}",
            "label"       : generate_human_label(interpretasi),
            "interpretasi": interpretasi,
            "deskripsi"   : generate_description(interpretasi),
            "rekomendasi" : generate_recommendation(interpretasi),
            "profile"     : skor,
        }

    return hasil


# =====================================================
# INTERPRETASI KHUSUS SISWA (INDIVIDUAL)
# =====================================================

def generate_student_interpretation(label_gaya_belajar):
    """
    Generate deskripsi personal untuk siswa berdasarkan label gaya belajar.
    label_gaya_belajar: string hasil generate_human_label
    """
    hasil = []

    # INPUT STYLE
    if "Kuat Visual" in label_gaya_belajar:
        hasil.append(
            "Anda lebih mudah memahami materi melalui gambar, diagram, "
            "ilustrasi, dan media visual lainnya."
        )
    elif "Moderat Visual" in label_gaya_belajar:
        hasil.append(
            "Anda cukup terbantu dengan penggunaan media visual seperti "
            "gambar dan diagram, meskipun materi berbasis teks juga dapat "
            "dipahami dengan baik."
        )
    elif "Kuat Verbal" in label_gaya_belajar:
        hasil.append(
            "Anda lebih nyaman memahami materi melalui teks, membaca, "
            "diskusi, dan penjelasan lisan."
        )
    elif "Moderat Verbal" in label_gaya_belajar:
        hasil.append(
            "Anda cenderung nyaman belajar melalui teks dan penjelasan "
            "lisan, namun media visual juga tetap membantu proses belajar Anda."
        )
    elif "Balanced" in label_gaya_belajar:
        hasil.append(
            "Anda dapat memahami materi dengan baik baik melalui media "
            "visual maupun penjelasan berbasis teks atau lisan."
        )

    # UNDERSTANDING
    if "Sequential" in label_gaya_belajar:
        hasil.append(
            "Anda lebih nyaman memahami materi secara bertahap dan terstruktur."
        )
    elif "Global" in label_gaya_belajar:
        hasil.append(
            "Anda lebih mudah memahami gambaran besar terlebih dahulu "
            "sebelum mempelajari detailnya."
        )

    # PROCESSING
    if "Reflective" in label_gaya_belajar:
        hasil.append(
            "Anda cenderung meluangkan waktu untuk berpikir dan memahami "
            "materi secara mandiri sebelum berdiskusi atau mempraktikkan materi."
        )
    elif "Active" in label_gaya_belajar:
        hasil.append(
            "Anda lebih mudah belajar melalui praktik langsung, aktivitas, "
            "dan diskusi bersama orang lain."
        )

    # PERCEPTION
    if "Sensing" in label_gaya_belajar:
        hasil.append(
            "Anda menyukai contoh nyata dan penerapan praktis dalam proses belajar."
        )
    elif "Intuitive" in label_gaya_belajar:
        hasil.append(
            "Anda tertarik pada konsep, teori, dan eksplorasi ide-ide baru."
        )

    return " ".join(hasil)
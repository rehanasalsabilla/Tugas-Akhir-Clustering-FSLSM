import numpy as np


# =====================================================
# KONFIGURASI INTERPRETASI
# =====================================================

BALANCED_THRESHOLD = 1
STRONG_THRESHOLD = 3


# =====================================================
# INTERPRETASI DIMENSI FSLSM
# =====================================================

def interpret_dimension(

    nilai,

    positive_label,

    negative_label
):

    """
    Interpretasi dimensi FSLSM.

    Range:
    -11 s/d +11
    """

    # =================================================
    # BALANCED
    # =================================================

    if abs(nilai) <= BALANCED_THRESHOLD:

        return {

            "label": "Balanced",

            "strength": "balanced",

            "score": round(float(nilai), 2)
        }

    # =================================================
    # POSITIVE
    # =================================================

    if nilai > 0:

        strength = (

            "kuat"

            if nilai > STRONG_THRESHOLD

            else "moderat"
        )

        return {

            "label": positive_label,

            "strength": strength,

            "score": round(float(nilai), 2)
        }

    # =================================================
    # NEGATIVE
    # =================================================

    strength = (

        "kuat"

        if nilai < -STRONG_THRESHOLD

        else "moderat"
    )

    return {

        "label": negative_label,

        "strength": strength,

        "score": round(float(nilai), 2)
    }


# =====================================================
# INTERPRETASI 1 PROFILE
# =====================================================

def interpretasi_fslsm_single(skor):

    return {

        "processing":

            interpret_dimension(

                skor["active_reflective"],

                "Active",

                "Reflective"
            ),

        "perception":

            interpret_dimension(

                skor["sensing_intuitive"],

                "Sensing",

                "Intuitive"
            ),

        "input":

            interpret_dimension(

                skor["visual_verbal"],

                "Visual",

                "Verbal"
            ),

        "understanding":

            interpret_dimension(

                skor["sequential_global"],

                "Sequential",

                "Global"
            )
    }


# =====================================================
# LABEL HUMAN READABLE
# =====================================================

def generate_human_label(interpretasi):

    input_style = interpretasi["input"]

    understanding = interpretasi["understanding"]

    processing = interpretasi["processing"]

    perception = interpretasi["perception"]

    return (

        f"{input_style['strength'].capitalize()} "

        f"{input_style['label']} - "

        f"{understanding['label']} - "

        f"{processing['label']} - "

        f"{perception['label']}"
    )


# =====================================================
# DESKRIPSI CLUSTER
# =====================================================

def generate_description(interpretasi):

    return (

        f"Siswa pada cluster ini cenderung "

        f"memiliki preferensi belajar "

        f"{interpretasi['input']['label']} "

        f"dengan karakter "

        f"{interpretasi['processing']['label']} "

        f"dan pola pemahaman "

        f"{interpretasi['understanding']['label']}. "

        f"Dimensi persepsi menunjukkan "

        f"kecenderungan "

        f"{interpretasi['perception']['label']}."
    )


# =====================================================
# REKOMENDASI PEMBELAJARAN
# =====================================================

def generate_recommendation(interpretasi):

    rekomendasi = []

    # =================================================
    # INPUT
    # =================================================

    if interpretasi["input"]["label"] == "Visual":

        rekomendasi.append(
            "Gunakan video, diagram, ilustrasi visual, dan mindmap."
        )

    elif interpretasi["input"]["label"] == "Verbal":

        rekomendasi.append(
            "Gunakan teks, diskusi, membaca materi, dan penjelasan verbal."
        )

    # =================================================
    # PROCESSING
    # =================================================

    if interpretasi["processing"]["label"] == "Active":

        rekomendasi.append(
            "Dorong praktik langsung, simulasi, dan diskusi kelompok."
        )

    elif interpretasi["processing"]["label"] == "Reflective":

        rekomendasi.append(
            "Berikan waktu refleksi dan pembelajaran mandiri."
        )

    # =================================================
    # UNDERSTANDING
    # =================================================

    if interpretasi["understanding"]["label"] == "Sequential":

        rekomendasi.append(
            "Materi diberikan secara bertahap step-by-step."
        )

    elif interpretasi["understanding"]["label"] == "Global":

        rekomendasi.append(
            "Berikan gambaran besar materi sebelum detail pembelajaran."
        )

    # =================================================
    # PERCEPTION
    # =================================================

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

def build_cluster_profile(
    X_raw,
    labels
):

    labels = np.array(labels)

    profile = {}

    unique_labels = set(labels)

    for label in unique_labels:

        if label == -1:
            continue

        cluster_data = X_raw[labels == label]

        if len(cluster_data) == 0:
            continue

        profile[int(label)] = {

            "active_reflective":
                round(float(np.mean(cluster_data[:, 0])), 2),

            "sensing_intuitive":
                round(float(np.mean(cluster_data[:, 1])), 2),

            "visual_verbal":
                round(float(np.mean(cluster_data[:, 2])), 2),

            "sequential_global":
                round(float(np.mean(cluster_data[:, 3])), 2),

            "cluster_size":
                int(len(cluster_data))
        }

    return profile


# =====================================================
# GENERATE ALL CLUSTER INTERPRETATION
# =====================================================

def generate_cluster_interpretation(
    X_raw,
    labels
):

    cluster_profiles = build_cluster_profile(
        X_raw,
        labels
    )

    hasil = {}

    for cluster_id, skor in cluster_profiles.items():

        interpretasi = interpretasi_fslsm_single(
            skor
        )

        hasil[int(cluster_id)] = {

            "cluster_name":
                f"Cluster {cluster_id}",

            "label":
                generate_human_label(
                    interpretasi
                ),

            "interpretasi":
                interpretasi,

            "deskripsi":
                generate_description(
                    interpretasi
                ),

            "rekomendasi":
                generate_recommendation(
                    interpretasi
                ),

            "profile":
                skor
        }

    return hasil

# =====================================================
# INTERPRETASI KHUSUS SISWA
# =====================================================

def generate_student_interpretation(label_gaya_belajar):

    hasil = []

    # ==========================================
    # INPUT STYLE
    # ==========================================

    if "Kuat Visual" in label_gaya_belajar:

        hasil.append(
            "Anda lebih mudah memahami materi melalui gambar, diagram, ilustrasi, dan media visual lainnya."
        )

    elif "Moderat Visual" in label_gaya_belajar:

        hasil.append(
            "Anda cukup terbantu dengan penggunaan media visual seperti gambar dan diagram, meskipun materi berbasis teks juga dapat dipahami dengan baik."
        )

    elif "Kuat Verbal" in label_gaya_belajar:

        hasil.append(
            "Anda lebih nyaman memahami materi melalui teks, membaca, diskusi, dan penjelasan lisan."
        )

    elif "Moderat Verbal" in label_gaya_belajar:

        hasil.append(
            "Anda cenderung nyaman belajar melalui teks dan penjelasan lisan, namun media visual juga tetap membantu proses belajar Anda."
        )

    elif "Balanced" in label_gaya_belajar:

        hasil.append(
            "Anda dapat memahami materi dengan baik baik melalui media visual maupun penjelasan berbasis teks atau lisan."
        )

    # ==========================================
    # UNDERSTANDING
    # ==========================================

    if "Sequential" in label_gaya_belajar:

        hasil.append(
            "Anda lebih nyaman memahami materi secara bertahap dan terstruktur."
        )

    elif "Global" in label_gaya_belajar:

        hasil.append(
            "Anda lebih mudah memahami gambaran besar terlebih dahulu sebelum mempelajari detailnya."
        )

    # ==========================================
    # PROCESSING
    # ==========================================

    if "Reflective" in label_gaya_belajar:

        hasil.append(
            "Anda cenderung meluangkan waktu untuk berpikir dan memahami materi secara mandiri sebelum berdiskusi atau mempraktikkan materi."
        )

    elif "Active" in label_gaya_belajar:

        hasil.append(
            "Anda lebih mudah belajar melalui praktik langsung, aktivitas, dan diskusi bersama orang lain."
        )

    # ==========================================
    # PERCEPTION
    # ==========================================

    if "Sensing" in label_gaya_belajar:

        hasil.append(
            "Anda menyukai contoh nyata dan penerapan praktis dalam proses belajar."
        )

    elif "Intuitive" in label_gaya_belajar:

        hasil.append(
            "Anda tertarik pada konsep, teori, dan eksplorasi ide-ide baru."
        )

    return " ".join(hasil)
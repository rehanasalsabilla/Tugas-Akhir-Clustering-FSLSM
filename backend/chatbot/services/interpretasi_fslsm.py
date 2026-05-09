import numpy as np


# =====================================================
# INTERPRETASI KEKUATAN DIMENSI FSLSM
# =====================================================

def interpret_dimension(
    nilai,
    positive_label,
    negative_label
):
    """
    Interpretasi dimensi FSLSM berdasarkan
    arah dan kekuatan skor.

    Range ILS:
    -11 s/d +11
    """

    # =============================================
    # POSITIVE KUAT
    # =============================================
    if nilai > 3:

        return {
            "label": positive_label,
            "strength": "kuat"
        }

    # =============================================
    # POSITIVE MODERAT
    # =============================================
    elif nilai > 0:

        return {
            "label": positive_label,
            "strength": "moderat"
        }

    # =============================================
    # BALANCED
    # =============================================
    elif nilai == 0:

        return {
            "label": "Balanced",
            "strength": "balanced"
        }

    # =============================================
    # NEGATIVE MODERAT
    # =============================================
    elif nilai >= -3:

        return {
            "label": negative_label,
            "strength": "moderat"
        }

    # =============================================
    # NEGATIVE KUAT
    # =============================================
    else:

        return {
            "label": negative_label,
            "strength": "kuat"
        }


# =====================================================
# INTERPRETASI 1 SISWA
# =====================================================

def interpretasi_fslsm_single(skor):
    """
    Interpretasi 1 data FSLSM.
    """

    return {

        "processing": interpret_dimension(
            skor["active_reflective"],
            "Active",
            "Reflective"
        ),

        "perception": interpret_dimension(
            skor["sensing_intuitive"],
            "Sensing",
            "Intuitive"
        ),

        "input": interpret_dimension(
            skor["visual_verbal"],
            "Visual",
            "Verbal"
        ),

        "understanding": interpret_dimension(
            skor["sequential_global"],
            "Sequential",
            "Global"
        )
    }


# =====================================================
# LABEL HUMAN READABLE
# =====================================================

def generate_human_label(interpretasi):
    """
    Label cluster untuk dashboard.
    """

    return (

        f"{interpretasi['input']['label']} - "

        f"{interpretasi['understanding']['label']} - "

        f"{interpretasi['processing']['label']}"
    )


# =====================================================
# DESKRIPSI GAYA BELAJAR
# =====================================================

def generate_description(interpretasi):

    return (

        f"Siswa cenderung memiliki gaya belajar "

        f"{interpretasi['input']['label']} "

        f"dengan pendekatan "

        f"{interpretasi['processing']['label']} "

        f"serta pola pemahaman "

        f"{interpretasi['understanding']['label']}. "

        f"Karakteristik persepsi siswa "

        f"mengarah pada tipe "

        f"{interpretasi['perception']['label']}."
    )


# =====================================================
# REKOMENDASI BELAJAR
# =====================================================

def generate_recommendation(interpretasi):

    rekomendasi = []

    # =============================================
    # VISUAL / VERBAL
    # =============================================
    if interpretasi["input"]["label"] == "Visual":

        rekomendasi.append(
            "Gunakan video, diagram, mindmap, dan ilustrasi visual."
        )

    elif interpretasi["input"]["label"] == "Verbal":

        rekomendasi.append(
            "Gunakan penjelasan teks, diskusi, dan membaca materi."
        )

    # =============================================
    # ACTIVE / REFLECTIVE
    # =============================================
    if interpretasi["processing"]["label"] == "Active":

        rekomendasi.append(
            "Belajar melalui praktik langsung, simulasi, dan diskusi kelompok."
        )

    elif interpretasi["processing"]["label"] == "Reflective":

        rekomendasi.append(
            "Berikan waktu untuk berpikir mandiri dan refleksi materi."
        )

    # =============================================
    # SEQUENTIAL / GLOBAL
    # =============================================
    if interpretasi["understanding"]["label"] == "Sequential":

        rekomendasi.append(
            "Materi disampaikan secara bertahap step-by-step."
        )

    elif interpretasi["understanding"]["label"] == "Global":

        rekomendasi.append(
            "Berikan gambaran besar materi sebelum detail pembelajaran."
        )

    # =============================================
    # SENSING / INTUITIVE
    # =============================================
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
# BUILD PROFILE CLUSTER
# =====================================================

def build_cluster_profile(
    X_raw,
    labels
):
    """
    Hitung rata-rata tiap cluster.
    """

    labels = np.array(labels)

    profile = {}

    unique_labels = set(labels)

    for label in unique_labels:

        # =========================================
        # SKIP NOISE
        # =========================================
        if label == -1:
            continue

        cluster_data = X_raw[labels == label]

        if len(cluster_data) == 0:
            continue

        profile[int(label)] = {

            "active_reflective":
                float(np.mean(cluster_data[:, 0])),

            "sensing_intuitive":
                float(np.mean(cluster_data[:, 1])),

            "visual_verbal":
                float(np.mean(cluster_data[:, 2])),

            "sequential_global":
                float(np.mean(cluster_data[:, 3]))
        }

    return profile


# =====================================================
# INTERPRETASI SEMUA CLUSTER
# =====================================================

def generate_cluster_interpretation(
    X_raw,
    labels
):
    """
    Generate interpretasi semua cluster.
    """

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
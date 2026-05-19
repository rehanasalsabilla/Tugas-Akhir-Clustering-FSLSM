import numpy as np

from sklearn.metrics import (
    silhouette_score,
    davies_bouldin_score,
    calinski_harabasz_score
)


# =====================================================
# EVALUASI CLUSTERING
# =====================================================

def evaluate_clustering(X, labels):

    """
    Hitung:
    - Silhouette Score
    - Davies Bouldin Index
    - Calinski Harabasz Index

    Noise (-1) otomatis di-exclude.
    """

    labels = np.array(labels)

    # =================================================
    # FILTER NOISE
    # =================================================

    mask = labels != -1

    X_clean = X[mask]
    labels_clean = labels[mask]

    # =================================================
    # VALIDASI MINIMAL 2 CLUSTER
    # =================================================

    unique_labels = np.unique(labels_clean)

    if len(unique_labels) < 2:

        return {
            "silhouette": None,
            "dbi": None,
            "chi": None,
            "total_cluster":
                int(len(unique_labels)),
            "note":
                "Kurang dari 2 cluster valid"
        }

    if len(unique_labels) >= len(X_clean):

        return {
            "silhouette": None,
            "dbi": None,
            "chi": None,
            "note": "Jumlah cluster tidak valid"
        }

    try:

        silhouette = silhouette_score(
            X_clean,
            labels_clean
        )

        dbi = davies_bouldin_score(
            X_clean,
            labels_clean
        )

        chi = calinski_harabasz_score(
            X_clean,
            labels_clean
        )

        return {

            "silhouette":
                round(float(silhouette), 4),

            "dbi":
                round(float(dbi), 4),

            "chi":
                round(float(chi), 4),

            "total_cluster":
                int(len(unique_labels)),

            "note": None
        }

    except Exception as e:

        return {

            "silhouette": None,

            "dbi": None,

            "chi": None,

            "total_cluster":
                int(len(unique_labels)),

            "note": str(e)
        }


# =====================================================
# DISTRIBUSI CLUSTER
# =====================================================

def analyze_cluster_distribution(labels):

    labels = np.array(labels)

    unique, counts = np.unique(
        labels,
        return_counts=True
    )

    return {

        int(k): int(v)

        for k, v in zip(unique, counts)
    }

# =====================================================
# SMALL CLUSTER ANALYSIS
# =====================================================

def analyze_small_clusters(

    distribution,

    min_cluster_size=5
):

    """
    Analisis cluster kecil.

    Cluster kecil:
    - sulit diinterpretasi
    - kurang stabil
    - kurang representatif
    """

    small_clusters = {

        str(cluster): count

        for cluster, count in distribution.items()

        if cluster != -1 and count < min_cluster_size
    }

    total_small_clusters = len(
        small_clusters
    )

    total_small_members = sum(
        small_clusters.values()
    )

    return {

        "small_clusters":
            small_clusters,

        "total_small_clusters":
            total_small_clusters,

        "total_small_members":
            total_small_members
    }


# =====================================================
# NOISE STATISTICS
# =====================================================

def noise_statistics(labels):

    labels = np.array(labels)

    noise_count = int(
        np.sum(labels == -1)
    )

    total = len(labels)

    return {

        "noise_count":
            noise_count,

        "noise_percentage":
            round(noise_count / total, 4)

            if total > 0 else 0.0
    }


# =====================================================
# SELECT BEST MODEL
# IDENTIK DENGAN NOTEBOOK
# =====================================================

def select_best_model(results):

    """
    Formula IDENTIK dengan notebook Kaggle/Colab:

    score =
        silhouette
        - (dbi / max_dbi)
        + (chi / max_chi)

    Tujuan:
    - silhouette tinggi
    - dbi rendah
    - chi tinggi
    """

    # =================================================
    # FILTER MODEL VALID
    # =================================================

    valid_models = {}

    for algo_name, result in results.items():

        evaluation = result.get(
            "evaluation",
            {}
        )

        silhouette = evaluation.get(
            "silhouette"
        )

        dbi = evaluation.get(
            "dbi"
        )

        chi = evaluation.get(
            "chi"
        )

        # skip invalid
        if None in (
            silhouette,
            dbi,
            chi
        ):
            continue

        valid_models[algo_name] = {

            "silhouette": silhouette,
            "dbi": dbi,
            "chi": chi
        }

    # =================================================
    # VALIDASI
    # =================================================

    if not valid_models:

        raise ValueError(
            "Tidak ada model clustering valid"
        )

    # =================================================
    # NORMALISASI
    # =================================================

    max_dbi = max(
        m["dbi"]

        for m in valid_models.values()
    ) or 1

    max_chi = max(
        m["chi"]

        for m in valid_models.values()
    ) or 1

    min_dbi = min(
    m["dbi"]
    for m in valid_models.values()
    )

    min_chi = min(
        m["chi"]
        for m in valid_models.values()
    )

    # =================================================
    # HITUNG SCORE
    # =================================================

    scores = {}

    for algo_name, metric in valid_models.items():

        result = results[algo_name]

        normalized_dbi = (

            (metric["dbi"] - min_dbi)

            / (max_dbi - min_dbi + 1e-9)
        )

        normalized_chi = (

            (metric["chi"] - min_chi)

            / (max_chi - min_chi + 1e-9)
        )

        noise_penalty = result.get(
            "extra",
            {}
        ).get(
            "noise",
            {}
        ).get(
            "noise_percentage",
            0
        )

        # =================================================
        # CLUSTER STABILITY ANALYSIS
        # =================================================

        distribution = result.get(
            "distribution",
            {}
        )

        cluster_analysis = analyze_small_clusters(
            distribution
        )

        small_cluster_count = cluster_analysis.get(
            "total_small_clusters",
            0
        )

        small_member_count = cluster_analysis.get(
            "total_small_members",
            0
        )

        total_data = sum(
            distribution.values()
        ) or 1

        # =================================================
        # STABILITY PENALTY
        # =================================================

        stability_penalty = 0

        # cluster kecil terlalu banyak
        stability_penalty += (
            small_cluster_count * 0.03
        )

        # terlalu banyak siswa di tiny cluster
        stability_penalty += (
            (small_member_count / total_data)
            * 0.15
        )

        score = (

            metric["silhouette"]

            - normalized_dbi

            + normalized_chi

            - noise_penalty

            - stability_penalty
        )

        score = round(float(score), 4)

        scores[algo_name] = score

        print(
            f"[MODEL] {algo_name} | "
            f"Score={score} | "
            f"SI={metric['silhouette']} | "
            f"DBI={metric['dbi']} | "
            f"CHI={metric['chi']}"
        )

    # =================================================
    # AMBIL TERBAIK
    # =================================================

    best_algorithm = max(
        scores,
        key=scores.get
    )

    print(
        f"\n[BEST MODEL] "
        f"{best_algorithm} | "
        f"SCORE={scores[best_algorithm]}"
    )

    return best_algorithm
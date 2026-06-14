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
# IDENTIK DENGAN NOTEBOOK FINAL
# =====================================================

def select_best_model(results):

    valid_models = {}

    # =================================================
    # FILTER MODEL VALID
    # =================================================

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

        if None in (
            silhouette,
            dbi,
            chi
        ):
            continue

        valid_models[algo_name] = {

            "silhouette":
                silhouette,

            "dbi":
                dbi,

            "chi":
                chi
        }

    # =================================================
    # VALIDASI
    # =================================================

    if not valid_models:

        raise ValueError(
            "Tidak ada model clustering valid"
        )

    EPS = 1e-9

    # =================================================
    # AMBIL SEMUA METRIK
    # =================================================

    sil_values = {

        algo: metric["silhouette"]

        for algo, metric
        in valid_models.items()
    }

    dbi_values = {

        algo: metric["dbi"]

        for algo, metric
        in valid_models.items()
    }

    chi_values = {

        algo: metric["chi"]

        for algo, metric
        in valid_models.items()
    }

    # =================================================
    # MIN MAX
    # =================================================

    min_sil = min(
        sil_values.values()
    )

    max_sil = max(
        sil_values.values()
    )

    min_dbi = min(
        dbi_values.values()
    )

    max_dbi = max(
        dbi_values.values()
    )

    min_chi = min(
        chi_values.values()
    )

    max_chi = max(
        chi_values.values()
    )

    # =================================================
    # COMPOSITE SCORE
    # IDENTIK NOTEBOOK
    # =================================================

    scores = {}

    for algo_name in valid_models:

        sn = (

            (sil_values[algo_name] - min_sil)

            / (max_sil - min_sil + EPS)
        )

        dn = (

            (max_dbi - dbi_values[algo_name])

            / (max_dbi - min_dbi + EPS)
        )

        cn = (

            (chi_values[algo_name] - min_chi)

            / (max_chi - min_chi + EPS)
        )

        score = round(
            sn + dn + cn,
            4
        )

        scores[algo_name] = score

        print(
            f"[MODEL] {algo_name} | "
            f"Score={score} | "
            f"SN={round(sn,4)} | "
            f"DN={round(dn,4)} | "
            f"CN={round(cn,4)}"
        )

    # =================================================
    # BEST MODEL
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
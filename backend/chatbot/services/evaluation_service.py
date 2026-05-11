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
            "note": "Kurang dari 2 cluster valid"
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

            "note": None
        }

    except Exception as e:

        print(f"[EVALUATION ERROR] {str(e)}")

        return {

            "silhouette": None,

            "dbi": None,

            "chi": None,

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

    # =================================================
    # HITUNG SCORE
    # =================================================

    scores = {}

    for algo_name, metric in valid_models.items():

        score = (

            metric["silhouette"]

            - (metric["dbi"] / max_dbi)

            + (metric["chi"] / max_chi)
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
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

    labels = np.array(labels)

    # =================================================
    # FILTER NOISE
    # =================================================
    mask = labels != -1

    X_clean = X[mask]
    labels_clean = labels[mask]

    # =================================================
    # VALIDASI MINIMAL CLUSTER
    # =================================================
    unique_labels = np.unique(labels_clean)

    if len(unique_labels) <= 1:

        return {
            "silhouette": None,
            "dbi": None,
            "chi": None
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
                round(float(chi), 4)
        }

    except Exception as e:

        print(f"[EVALUATION ERROR] {str(e)}")

        return {
            "silhouette": None,
            "dbi": None,
            "chi": None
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

    noise_percentage = (

        round(noise_count / total, 4)

        if total > 0 else 0
    )

    return {

        "noise_count":
            noise_count,

        "noise_percentage":
            noise_percentage
    }


# =====================================================
# PILIH BEST MODEL
# =====================================================

def select_best_model(results):

    """
    PRIORITAS PEMILIHAN:

    1. Silhouette tertinggi
    2. DBI terendah
    3. CHI tertinggi
    4. Noise terkecil
    """

    best_algorithm = None

    best_score = -999999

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

        extra = result.get(
            "extra",
            {}
        )

        noise = extra.get(
            "noise",
            {}
        )

        noise_percentage = noise.get(
            "noise_percentage",
            0
        )

        # =============================================
        # SKIP INVALID
        # =============================================
        if silhouette is None:
            continue

        # =============================================
        # NORMALISASI CHI
        # agar tidak overpower
        # =============================================
        chi_scaled = chi / 1000

        # =============================================
        # COMPOSITE SCORE
        # =============================================
        composite_score = (

            (silhouette * 0.5)

            - (dbi * 0.2)

            + (chi_scaled * 0.2)

            - (noise_percentage * 0.1)
        )

        print(
            f"[EVALUATION] {algo_name} | "
            f"Score={round(composite_score,4)} | "
            f"SI={silhouette} | "
            f"DBI={dbi} | "
            f"CHI={chi} | "
            f"Noise={noise_percentage}"
        )

        # =============================================
        # PILIH TERBAIK
        # =============================================
        if composite_score > best_score:

            best_score = composite_score

            best_algorithm = algo_name

    # =================================================
    # FALLBACK
    # =================================================
    if best_algorithm is None:

        raise ValueError(
            "Tidak ada model clustering valid"
        )

    print(
        f"\n[BEST MODEL] "
        f"{best_algorithm} "
        f"| SCORE={round(best_score,4)}"
    )

    return best_algorithm
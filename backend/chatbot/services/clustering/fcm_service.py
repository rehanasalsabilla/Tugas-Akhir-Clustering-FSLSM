import numpy as np

import skfuzzy as fuzz

from ..evaluation_service import (

    evaluate_clustering,

    analyze_cluster_distribution,

    noise_statistics
)


# =====================================================
# FUZZY C-MEANS PIPELINE
# =====================================================

def run_fcm_pipeline(
    X,
    n_clusters=3
):
    """
    Fuzzy C-Means clustering pipeline.

    Bisa digunakan untuk:
    - X_scaled
    - X_umap
    """

    # =============================================
    # VALIDASI DATA
    # =============================================
    if len(X) < n_clusters:

        raise ValueError(
            "Jumlah data lebih kecil "
            "dari jumlah cluster"
        )

    # =============================================
    # FIT MODEL
    # =============================================
    cntr, u, u0, d, jm, p, fpc = fuzz.cluster.cmeans(

        X.T,

        c=n_clusters,

        m=2,

        error=0.005,

        maxiter=1000,

        init=None
    )

    # =============================================
    # HARD LABEL
    # =============================================
    labels = np.argmax(
        u,
        axis=0
    )

    labels = np.array(labels)

    # =============================================
    # EVALUATION
    # =============================================
    evaluation = evaluate_clustering(
        X,
        labels
    )

    # =============================================
    # DISTRIBUTION
    # =============================================
    distribution = analyze_cluster_distribution(
        labels
    )

    # =============================================
    # NOISE STATISTICS
    # =============================================
    noise = noise_statistics(
        labels
    )

    # =============================================
    # TOTAL CLUSTER
    # =============================================
    unique_cluster = np.unique(labels)

    total_cluster = len(unique_cluster)

    # =============================================
    # RETURN FINAL
    # =============================================
    return {

        "labels":
            labels.tolist(),

        "evaluation":
            evaluation,

        "distribution":
            distribution,

        "total_cluster":
            int(total_cluster),

        "model": {

            "centroids":
                cntr.tolist()
        },

        "extra": {

            "noise":
                noise,

            "membership":
                u.tolist(),

            "fpc":
                float(fpc)
        }
    }
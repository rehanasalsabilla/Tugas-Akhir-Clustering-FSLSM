import numpy as np

import skfuzzy as fuzz

from ..evaluation_service import (

    evaluate_clustering,

    analyze_cluster_distribution,

    noise_statistics
)

from ..preprocessing import RANDOM_STATE
AMBIGUOUS_THRESHOLD = 0.6

# =====================================================
# FUZZY C-MEANS PIPELINE
# =====================================================

def run_fcm_pipeline(

    X,

    n_clusters=2,

    m=2.0,

    error=0.005,

    maxiter=1000,

    seed=RANDOM_STATE
):

    """
    Fuzzy C-Means clustering pipeline.

    Bisa digunakan untuk:
    - FCM
    - UMAP + FCM

    Parameters:
    ----------
    X : np.ndarray
        Input feature

    n_clusters : int
        Jumlah cluster terbaik

    m : float
        Fuzziness coefficient

    error : float
        Threshold convergence

    maxiter : int
        Maksimum iterasi

    seed : int
        Random seed
    """

    # =================================================
    # VALIDASI DATA
    # =================================================

    X = np.array(X)

    if np.isnan(X).any():

        raise ValueError(
            "Data clustering mengandung NaN"
        )

    if X.ndim != 2:

        raise ValueError(
            "Input clustering harus 2 dimensi"
        )
    
    if len(X) < n_clusters:

        raise ValueError(
            "Jumlah data lebih kecil "
            "dari jumlah cluster"
        )

    # =================================================
    # FIT MODEL
    # =================================================

    cntr, u, u0, d, jm, p, fpc = fuzz.cluster.cmeans(

        X.T,

        c=n_clusters,

        m=m,

        error=error,

        maxiter=maxiter,

        init=None,

        seed=seed
    )

    # =================================================
    # HARD LABEL
    # =================================================

    labels = np.argmax(
        u,
        axis=0
    )

    labels = np.array(labels)

    # =================================================
    # EVALUATION
    # =================================================

    evaluation = evaluate_clustering(
        X,
        labels
    )

    # =================================================
    # DISTRIBUTION
    # =================================================

    distribution = analyze_cluster_distribution(
        labels
    )

    # =================================================
    # NOISE STATISTICS
    # =================================================

    noise = noise_statistics(
        labels
    )

    # =================================================
    # TOTAL CLUSTER
    # =================================================

    unique_cluster = [

        c for c in np.unique(labels)

        if c != -1
    ]

    total_cluster = len(unique_cluster)

    # =================================================
    # MEMBERSHIP ANALYSIS
    # =================================================

    membership_max = np.max(
        u,
        axis=0
    )

    ambiguous_count = int(
        np.sum(
            membership_max < AMBIGUOUS_THRESHOLD
        )
    )

    # =================================================
    # RETURN FINAL
    # =================================================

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

            "membership_max":
                membership_max.tolist(),

            "ambiguous_count":
                ambiguous_count,

            "fpc":
                round(float(fpc), 4),

            "config": {

                "n_clusters":
                    n_clusters,

                "m":
                    m,

                "error":
                    error,

                "maxiter":
                    maxiter,

                "seed":
                    seed
            }
        }
    }
import numpy as np

from sklearn.cluster import DBSCAN

from ..evaluation_service import (

    evaluate_clustering,

    analyze_cluster_distribution,

    noise_statistics
)


# =====================================================
# DBSCAN PIPELINE
# =====================================================

def run_dbscan_pipeline(

    X,

    eps=1.0,

    min_samples=3,

    metric="euclidean",

    algorithm="auto"
):

    """
    DBSCAN clustering pipeline.

    Bisa digunakan untuk:
    - DBSCAN
    - UMAP + DBSCAN

    Parameters:
    ----------
    X : np.ndarray
        Input feature

    eps : float
        Radius neighborhood

    min_samples : int
        Minimum jumlah titik dalam neighborhood

    metric : str
        Distance metric

    algorithm : str
        Neighbor search algorithm
    """

    # =================================================
    # VALIDASI DATA
    # =================================================

    X = np.array(X)

    if X.ndim != 2:

        raise ValueError(
            "Input clustering harus 2 dimensi"
        )

    if np.isnan(X).any():

        raise ValueError(
            "Data clustering mengandung NaN"
        )

    if len(X) < min_samples:

        raise ValueError(
            "Jumlah data terlalu sedikit "
            "untuk DBSCAN"
        )

    if min_samples < 1:

        raise ValueError(
            "min_samples minimal 1"
        )

    if eps <= 0:

        raise ValueError(
            "eps harus lebih besar dari 0"
        )

    # =================================================
    # BUILD MODEL
    # =================================================

    model = DBSCAN(

        eps=eps,

        min_samples=min_samples,

        metric=metric,

        algorithm=algorithm
    )

    # =================================================
    # FIT MODEL
    # =================================================

    labels = model.fit_predict(X)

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
    # EXCLUDE NOISE (-1)
    # =================================================

    unique_cluster = [

        c for c in np.unique(labels)

        if c != -1
    ]

    total_cluster = len(unique_cluster)

    # =================================================
    # CORE SAMPLES
    # =================================================

    core_samples = getattr(
        model,
        "core_sample_indices_",
        None
    )

    if core_samples is not None:

        core_samples = core_samples.tolist()

        total_core_samples = len(core_samples)

    else:

        total_core_samples = 0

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

        "model":
            model,

        "extra": {

            "noise":
                noise,

            "core_samples":
                core_samples,

            "total_core_samples":
                total_core_samples,

            "config": {

                "eps":
                    eps,

                "min_samples":
                    min_samples,

                "metric":
                    metric,

                "algorithm":
                    algorithm
            }
        }
    }
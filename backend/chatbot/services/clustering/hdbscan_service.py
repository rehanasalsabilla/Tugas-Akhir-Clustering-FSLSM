import numpy as np

import hdbscan

from ..evaluation_service import (

    evaluate_clustering,

    analyze_cluster_distribution,

    noise_statistics
)


# =====================================================
# HDBSCAN PIPELINE
# =====================================================

def run_hdbscan_pipeline(
    X,
    min_cluster_size=5,
    min_samples=3
):
    """
    HDBSCAN clustering pipeline.

    Bisa digunakan untuk:
    - X_scaled
    - X_umap
    """

    # =============================================
    # VALIDASI DATA
    # =============================================
    if len(X) < min_cluster_size:

        raise ValueError(
            "Jumlah data terlalu sedikit "
            "untuk HDBSCAN"
        )

    # =============================================
    # BUILD MODEL
    # =============================================
    model = hdbscan.HDBSCAN(

        min_cluster_size=min_cluster_size,

        min_samples=min_samples
    )

    # =============================================
    # FIT MODEL
    # =============================================
    labels = model.fit_predict(X)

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
    # EXCLUDE NOISE (-1)
    # =============================================
    unique_cluster = set(labels)

    if -1 in unique_cluster:
        unique_cluster.remove(-1)

    total_cluster = len(unique_cluster)

    # =============================================
    # PROBABILITY
    # =============================================
    probabilities = getattr(
        model,
        "probabilities_",
        None
    )

    if probabilities is not None:

        probabilities = probabilities.tolist()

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

        "model":
            model,

        "extra": {

            "noise":
                noise,

            "probabilities":
                probabilities
        }
    }
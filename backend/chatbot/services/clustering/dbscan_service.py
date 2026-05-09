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
    min_samples=3
):
    """
    DBSCAN clustering pipeline.

    Bisa digunakan untuk:
    - X_scaled
    - X_umap
    """

    # =============================================
    # VALIDASI DATA
    # =============================================
    if len(X) < min_samples:

        raise ValueError(
            "Jumlah data terlalu sedikit "
            "untuk DBSCAN"
        )

    # =============================================
    # BUILD MODEL
    # =============================================
    model = DBSCAN(

        eps=eps,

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
    # CORE SAMPLE
    # =============================================
    core_samples = getattr(
        model,
        "core_sample_indices_",
        None
    )

    if core_samples is not None:

        core_samples = core_samples.tolist()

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

            "core_samples":
                core_samples
        }
    }
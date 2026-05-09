import numpy as np

from sklearn.cluster import KMeans

from ..evaluation_service import (
    evaluate_clustering,
    analyze_cluster_distribution,
    noise_statistics
)


# =====================================================
# KMEANS++ PIPELINE
# =====================================================

def run_kmeans_pipeline(
    X,
    n_clusters=3
):
    """
    KMeans++ clustering pipeline.

    Input:
    - X_scaled
    - X_umap

    Return:
    - labels
    - evaluation
    - distribution
    - metadata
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
    # BUILD MODEL
    # =============================================
    model = KMeans(

        n_clusters=n_clusters,

        init="k-means++",

        random_state=42,

        n_init=10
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

        "model":
            model,

        "extra": {

            "noise":
                noise,

            "centroids":
                model.cluster_centers_.tolist(),

            "inertia":
                float(model.inertia_)
        }
    }
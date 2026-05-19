import numpy as np

from sklearn.cluster import KMeans

from ..evaluation_service import (
    evaluate_clustering,
    analyze_cluster_distribution,
    noise_statistics
)

from ..preprocessing import RANDOM_STATE


# =====================================================
# KMEANS++ PIPELINE
# =====================================================

def run_kmeans_pipeline(
    X,

    n_clusters=2,

    init="k-means++",

    n_init=10,

    max_iter=300,

    random_state=RANDOM_STATE
):

    """
    KMeans++ clustering pipeline.

    Bisa digunakan untuk:
    - KMeans++
    - UMAP + KMeans++

    Parameters:
    ----------
    X : np.ndarray
        Input feature

    n_clusters : int
        Jumlah cluster terbaik hasil notebook

    init : str
        Inisialisasi centroid

    n_init : int
        Jumlah percobaan centroid

    max_iter : int
        Maksimum iterasi

    random_state : int
        Seed random agar reproducible
    """

    # =================================================
    # VALIDASI DATA
    # =================================================

    X = np.array(X)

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
    # BUILD MODEL
    # =================================================

    model = KMeans(

        n_clusters=n_clusters,

        init=init,

        n_init=n_init,

        max_iter=max_iter,

        random_state=random_state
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
    # =================================================

    unique_cluster = [

        c for c in np.unique(labels)

        if c != -1
    ]

    total_cluster = len(unique_cluster)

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

            "best_k":
                int(n_clusters),

            "centroids":
                model.cluster_centers_.tolist(),

            "inertia":
                float(model.inertia_),

            "config": {

                "n_clusters":
                    n_clusters,

                "init":
                    init,

                "n_init":
                    n_init,

                "max_iter":
                    max_iter,

                "random_state":
                    random_state
            }
        }
    }
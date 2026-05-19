import numpy as np

import hdbscan

from ..evaluation_service import (

    evaluate_clustering,

    analyze_cluster_distribution,

    noise_statistics
)

LOW_CONFIDENCE_THRESHOLD = 0.5

# =====================================================
# HDBSCAN PIPELINE
# =====================================================

def run_hdbscan_pipeline(

    X,

    min_cluster_size=5,

    min_samples=3,

    prediction_data=True,

    metric="euclidean"
):

    """
    HDBSCAN clustering pipeline.

    Bisa digunakan untuk:
    - HDBSCAN
    - UMAP + HDBSCAN

    Parameters:
    ----------
    X : np.ndarray
        Input feature

    min_cluster_size : int
        Minimum ukuran cluster

    min_samples : int
        Minimum density points

    prediction_data : bool
        Simpan prediction tree

    metric : str
        Distance metric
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

    if min_cluster_size < 2:

        raise ValueError(
            "min_cluster_size minimal 2"
        )

    if min_samples < 1:

        raise ValueError(
            "min_samples minimal 1"
        )

    if len(X) < min_cluster_size:

        raise ValueError(
            "Jumlah data terlalu sedikit "
            "untuk HDBSCAN"
        )

    # =================================================
    # BUILD MODEL
    # =================================================

    model = hdbscan.HDBSCAN(

        min_cluster_size=min_cluster_size,

        min_samples=min_samples,

        prediction_data=prediction_data,

        metric=metric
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
    # PROBABILITIES
    # =================================================

    probabilities = getattr(
        model,
        "probabilities_",
        None
    )

    if probabilities is not None:

        probabilities = probabilities.tolist()

        mean_probability = round(
            float(np.mean(probabilities)),
            4
        )

        low_confidence_count = int(

            np.sum(
                np.array(probabilities)

                < LOW_CONFIDENCE_THRESHOLD
            )
        )

    else:

        mean_probability = None

        low_confidence_count = None

    # =================================================
    # ALL NOISE CHECK
    # =================================================

    all_noise = total_cluster == 0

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

            "probabilities":
                probabilities,

            "mean_probability":
                mean_probability,

            "low_confidence_count":
                low_confidence_count,

            "all_noise":
                all_noise,

            "config": {

                "min_cluster_size":
                    min_cluster_size,

                "min_samples":
                    min_samples,

                "prediction_data":
                    prediction_data,

                "metric":
                    metric
            }
        }
    }
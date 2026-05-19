import numpy as np

import umap
from .preprocessing import RANDOM_STATE


# =====================================================
# UMAP DIMENSIONALITY REDUCTION
# =====================================================

def run_umap(

    X_scaled,

    n_neighbors=15,

    min_dist=0.1,

    n_components=2,

    metric="euclidean",

    random_state=RANDOM_STATE,

    densmap=False,

    verbose=False
):

    """
    Jalankan UMAP dimensionality reduction.

    Digunakan untuk:
    - UMAP + KMeans
    - UMAP + FCM
    - UMAP + DBSCAN
    - UMAP + HDBSCAN

    Parameters:
    ----------
    X_scaled : np.ndarray
        Input feature hasil preprocessing

    n_neighbors : int
        Jumlah neighbor UMAP

    min_dist : float
        Minimum distance embedding

    n_components : int
        Jumlah dimensi output

    metric : str
        Distance metric

    random_state : int
        Seed reproducibility

    densmap : bool
        Density-preserving UMAP

    verbose : bool
        Logging UMAP
    """

    try:

        # =================================================
        # CONVERT NUMPY
        # =================================================

        X_scaled = np.array(X_scaled)

        if X_scaled.ndim != 2:

            raise ValueError(
                "Input UMAP harus 2 dimensi"
            )

        # =================================================
        # VALIDASI DATA
        # =================================================

        if X_scaled.size == 0:

            raise ValueError(
                "Input UMAP kosong"
            )

        if len(X_scaled) < 3:

            raise ValueError(
                "Minimal 3 data untuk menjalankan UMAP"
            )

        # =================================================
        # VALIDASI NaN
        # =================================================

        if np.isnan(X_scaled).any():

            raise ValueError(
                "Data mengandung NaN"
            )

        # =================================================
        # ADAPTIVE NEIGHBOR
        # =================================================

        adaptive_neighbors = min(
            n_neighbors,
            len(X_scaled) - 1
        )

        # =================================================
        # BUILD UMAP
        # =================================================

        reducer = umap.UMAP(

            n_neighbors=adaptive_neighbors,

            min_dist=min_dist,

            n_components=n_components,

            metric=metric,

            random_state=random_state,

            # transform_seed=random_state,

            densmap=densmap,

            verbose=verbose
        )

        # =================================================
        # FIT TRANSFORM
        # =================================================

        X_umap = reducer.fit_transform(
            X_scaled
        )

        # =================================================
        # EMBEDDING STATS
        # =================================================

        embedding_mean = np.mean(
            X_umap,
            axis=0
        ).tolist()

        embedding_std = np.std(
            X_umap,
            axis=0
        ).tolist()

        # =================================================
        # LOGGING
        # =================================================

        print(

            f"[UMAP] "

            f"Input Shape={X_scaled.shape} | "

            f"Output Shape={X_umap.shape} | "

            f"Neighbors={adaptive_neighbors}"
        )

        # =================================================
        # RETURN FINAL
        # =================================================

        return {

            "embedding":
                X_umap,

            "reducer":
                reducer,

            "metadata": {

                "input_shape":
                    X_scaled.shape,

                "output_shape":
                    X_umap.shape,

                "n_neighbors":
                    adaptive_neighbors,

                "min_dist":
                    min_dist,

                "n_components":
                    n_components,

                "metric":
                    metric,

                "random_state":
                    random_state,

                "densmap":
                    densmap,

                "embedding_mean":
                    embedding_mean,

                "embedding_std":
                    embedding_std
            }
        }

    except Exception as e:

        raise RuntimeError(
            f"UMAP gagal dijalankan: {str(e)}"
        )
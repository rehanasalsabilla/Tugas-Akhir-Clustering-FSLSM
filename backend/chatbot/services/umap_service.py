import numpy as np

import umap


# =====================================================
# UMAP DIMENSIONALITY REDUCTION
# =====================================================

def run_umap(

    X_scaled,

    n_neighbors=15,

    min_dist=0.1,

    n_components=2,

    metric="euclidean",

    random_state=42
):
    """
    Jalankan UMAP dimensionality reduction.

    Digunakan untuk:
    - UMAP + KMeans
    - UMAP + FCM
    - UMAP + DBSCAN
    - UMAP + HDBSCAN
    """

    try:

        # =============================================
        # CONVERT NUMPY
        # =============================================
        X_scaled = np.array(X_scaled)

        # =============================================
        # VALIDASI DATA
        # =============================================
        if len(X_scaled) < 3:

            raise ValueError(
                "Minimal 3 data untuk menjalankan UMAP"
            )

        # =============================================
        # VALIDASI NaN
        # =============================================
        if np.isnan(X_scaled).any():

            raise ValueError(
                "Data mengandung NaN"
            )

        # =============================================
        # ADAPTIVE NEIGHBOR
        # =============================================
        adaptive_neighbors = min(
            n_neighbors,
            len(X_scaled) - 1
        )

        # =============================================
        # BUILD UMAP
        # =============================================
        reducer = umap.UMAP(

            n_neighbors=adaptive_neighbors,

            min_dist=min_dist,

            n_components=n_components,

            metric=metric,

            random_state=random_state
        )

        # =============================================
        # FIT TRANSFORM
        # =============================================
        X_umap = reducer.fit_transform(
            X_scaled
        )

        # =============================================
        # LOGGING
        # =============================================
        print(
            f"[UMAP] "
            f"Input Shape={X_scaled.shape} | "
            f"Output Shape={X_umap.shape}"
        )

        # =============================================
        # RETURN FINAL
        # =============================================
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

                "n_components":
                    n_components,

                "metric":
                    metric
            }
        }

    except Exception as e:

        raise RuntimeError(
            f"UMAP gagal dijalankan: {str(e)}"
        )
import numpy as np

from collections import Counter

from ..models import SkorDimensi

# =====================================================
# PREPROCESSING
# =====================================================

from .preprocessing import preprocess_pipeline

# =====================================================
# CLUSTERING
# =====================================================

from .clustering.kmeans_service import (
    run_kmeans_pipeline
)

from .clustering.fcm_service import (
    run_fcm_pipeline
)

from .clustering.dbscan_service import (
    run_dbscan_pipeline
)

from .clustering.hdbscan_service import (
    run_hdbscan_pipeline
)

# =====================================================
# EVALUATION
# =====================================================

from .evaluation_service import (
    select_best_model
)

# =====================================================
# INTERPRETASI
# =====================================================

from .interpretasi_fslsm import (
    generate_cluster_interpretation
)

# =====================================================
# UMAP
# =====================================================

from .umap_service import (
    run_umap
)

# =====================================================
# BEST CONFIGURATION
# HASIL NOTEBOOK / KAGGLE
# =====================================================

BEST_CONFIG = {

    "kmeans_scaled": {
        "n_clusters": 2,
        "init": "k-means++",
        "n_init": 10,
        "max_iter": 300,
        "random_state": 42,
    },

    "kmeans_umap": {
        "n_clusters": 7,
        "init": "k-means++",
        "n_init": 10,
        "max_iter": 300,
        "random_state": 42,
    },

    "fcm": {
        "n_clusters": 2,
        "m": 2.0,
        "error": 0.005,
        "maxiter": 1000,
        "seed": 42,
    },

    "dbscan": {
        "eps": 1.0,
        "min_samples": 3,
    },

    "hdbscan": {
        "min_cluster_size": 5,
        "min_samples": 3,
        "prediction_data": True,
    },

    "umap": {
        "n_neighbors": 15,
        "min_dist": 0.1,
        "n_components": 2,
        "random_state": 42,
    }
}


# =====================================================
# MAIN PIPELINE
# =====================================================

def run_all_algorithms():

    try:

        # =================================================
        # LOAD DATA
        # =================================================

        students = list(
            SkorDimensi.objects
            .select_related("user")
            .all()
        )

        if len(students) < 3:

            return {
                "status": "error",
                "message": "Minimal 3 siswa diperlukan"
            }

        # =================================================
        # PREPROCESSING
        # =================================================

        (
            X_scaled,
            X_raw,
            student_info,
            scaler,
            summary
        ) = preprocess_pipeline(students)

        results = {}

        # =================================================
        # NON UMAP
        # =================================================

        results["KMeans++"] = run_kmeans_pipeline(
            X_scaled,
            **BEST_CONFIG["kmeans_scaled"]
        )

        results["FCM"] = run_fcm_pipeline(
            X_scaled,
            **BEST_CONFIG["fcm"]
        )

        results["DBSCAN"] = run_dbscan_pipeline(
            X_scaled,
            **BEST_CONFIG["dbscan"]
        )

        results["HDBSCAN"] = run_hdbscan_pipeline(
            X_scaled,
            **BEST_CONFIG["hdbscan"]
        )

        # =================================================
        # UMAP
        # =================================================

        umap_result = run_umap(
            X_scaled,
            **BEST_CONFIG["umap"]
        )

        X_umap = umap_result["embedding"]

        # =================================================
        # UMAP + ALGORITHMS
        # =================================================

        results["UMAP + KMeans++"] = run_kmeans_pipeline(
            X_umap,
            **BEST_CONFIG["kmeans_umap"]
        )

        results["UMAP + FCM"] = run_fcm_pipeline(
            X_umap,
            **BEST_CONFIG["fcm"]
        )

        results["UMAP + DBSCAN"] = run_dbscan_pipeline(
            X_umap,
            **BEST_CONFIG["dbscan"]
        )

        results["UMAP + HDBSCAN"] = run_hdbscan_pipeline(
            X_umap,
            **BEST_CONFIG["hdbscan"]
        )

        # =================================================
        # BEST MODEL
        # =================================================

        best_algorithm = select_best_model(results)

        best_result = results[best_algorithm]

        labels = np.array(best_result["labels"])

        # =================================================
        # INTERPRETASI
        # =================================================

        cluster_interpretation = (
            generate_cluster_interpretation(
                X_raw=X_raw,
                labels=labels
            )
        )

        # =================================================
        # BUILD STUDENT DETAIL
        # =================================================

        detail_siswa = []

        for student, label in zip(student_info, labels):

            cluster_id = int(label)

            if cluster_id == -1:

                detail_siswa.append({

                    "user_id": student["user_id"],
                    "nama": student["nama"],
                    "email": student["email"],

                    "cluster": -1,

                    "cluster_name": "Noise / Outlier",

                    "label": "Tidak Terklasifikasi",

                    "interpretasi":
                        "Siswa tidak masuk cluster tertentu.",

                    "rekomendasi":
                        "Perlu observasi tambahan.",

                    "profile": None
                })

                continue

            cluster_info = cluster_interpretation.get(
                cluster_id,
                {}
            )

            detail_siswa.append({

                "user_id": student["user_id"],
                "nama": student["nama"],
                "email": student["email"],

                "cluster": cluster_id,

                "cluster_name":
                    cluster_info.get("cluster_name"),

                "label":
                    cluster_info.get("label"),

                "interpretasi":
                    cluster_info.get("deskripsi"),

                "rekomendasi":
                    cluster_info.get("rekomendasi"),

                "profile":
                    cluster_info.get("profile")
            })

        # =================================================
        # CLUSTER SUMMARY
        # =================================================

        cluster_summary = []

        counter = Counter(labels)

        for cluster_id, total in counter.items():

            cluster_id = int(cluster_id)

            if cluster_id == -1:
                continue

            cluster_info = cluster_interpretation.get(
                cluster_id,
                {}
            )

            cluster_summary.append({

                "cluster": cluster_id,

                "cluster_name":
                    cluster_info.get("cluster_name"),

                "label":
                    cluster_info.get("label"),

                "jumlah_siswa":
                    int(total),

                "interpretasi":
                    cluster_info.get("deskripsi"),

                "rekomendasi":
                    cluster_info.get("rekomendasi"),

                "profile":
                    cluster_info.get("profile")
            })

        # =================================================
        # FINAL RESPONSE
        # =================================================

        return {

            "status": "success",

            "summary": {

                "best_model": best_algorithm,

                "total_siswa": len(detail_siswa),

                "total_cluster": len(cluster_summary),
            },

            "evaluation":
                best_result["evaluation"],

            "clusters":
                cluster_summary,

            "students":
                detail_siswa,

            "all_results":
                results
        }

    except Exception as e:

        return {

            "status": "error",

            "message": str(e)
        }
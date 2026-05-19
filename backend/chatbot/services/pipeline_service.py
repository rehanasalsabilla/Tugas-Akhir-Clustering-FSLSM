import numpy as np

from collections import Counter

from ..models import SkorDimensi


# =====================================================
# PREPROCESSING
# =====================================================

from .preprocessing import (
    preprocess_pipeline,
    RANDOM_STATE
)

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
    select_best_model,
    analyze_cluster_distribution,
    noise_statistics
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
        "random_state": RANDOM_STATE,
    },

    "kmeans_umap": {
        "n_clusters": 7,
        "init": "k-means++",
        "n_init": 10,
        "max_iter": 300,
        "random_state": RANDOM_STATE,
    },

    "fcm_scaled": {
        "n_clusters": 2,
        "m": 2.0,
        "error": 0.005,
        "maxiter": 1000,
        "seed": RANDOM_STATE,
    },

    "fcm_umap": {
        "n_clusters": 7,
        "m": 2.0,
        "error": 0.005,
        "maxiter": 1000,
        "seed": RANDOM_STATE,
    },
    "dbscan_scaled": {
        "eps": 1.0,
        "min_samples": 3,
    },

    "dbscan_umap": {
        "eps": 0.5,
        "min_samples": 5,
    },

    "hdbscan_scaled": {
        "min_cluster_size": 5,
        "min_samples": 3,
    },

    "hdbscan_umap": {
        "min_cluster_size": 10,
        "min_samples": 5,
    },

    "umap": {
        "n_neighbors": 15,
        "min_dist": 0.1,
        "n_components": 2,
        "random_state": RANDOM_STATE,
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

        print("[RUNNING] KMeans")

        results["KMeans++"] = run_kmeans_pipeline(
            X_scaled,
            **BEST_CONFIG["kmeans_scaled"]
        )
        print("[DONE] KMeans")


        print("[RUNNING] FCM")

        results["FCM"] = run_fcm_pipeline(
            X_scaled,
            **BEST_CONFIG["fcm_scaled"]
        )
        print("[DONE] FCM")


        print("[RUNNING] DBSCAN")

        results["DBSCAN"] = run_dbscan_pipeline(
            X_scaled,
            **BEST_CONFIG["dbscan_scaled"]
        )
        print("[DONE] DBSCAN")


        print("[RUNNING] HDBSCAN")

        results["HDBSCAN"] = run_hdbscan_pipeline(
            X_scaled,
            **BEST_CONFIG["hdbscan_scaled"]
        )
        print("[DONE] HDBSCAN")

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
            **BEST_CONFIG["fcm_umap"]
        )

        results["UMAP + DBSCAN"] = run_dbscan_pipeline(
            X_umap,
            **BEST_CONFIG["dbscan_umap"]
        )

        results["UMAP + HDBSCAN"] = run_hdbscan_pipeline(
            X_umap,
            **BEST_CONFIG["hdbscan_umap"]
        )

        # =================================================
        # BEST MODEL
        # ================================================= 

        best_algorithm = select_best_model(results)

        best_result = results[best_algorithm]

        labels = np.array(best_result["labels"])

        if len(labels) != len(student_info):

            raise ValueError(
            "Jumlah label dan siswa tidak sama"
        )

        if len(labels) == 0:

            return {

                "status": "error",

                "message":
                    "Labels clustering kosong"
            }
        print(f"[BEST MODEL] Total Labels: {len(labels)}")

        print(f"[BEST MODEL] Unique Labels: {set(labels)}")

        # =================================================
        # CLUSTER DISTRIBUTION
        # =================================================

        cluster_distribution = analyze_cluster_distribution(
            labels
        )

        # =================================================
        # NOISE STATISTICS
        # =================================================

        noise_info = noise_statistics(
            labels
        )

        # =================================================
        # TOTAL CLUSTER VALID
        # =================================================

        valid_clusters = len(

            set(
                int(x)
                for x in labels
                if int(x) != -1
            )
        )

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
                str(cluster_id),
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

        sorted_clusters = sorted(
            counter.items(),
            key=lambda x: int(x[0])
        )

        for cluster_id, total in sorted_clusters:

            cluster_id = int(cluster_id)

            if cluster_id == -1:

                cluster_summary.append({

                    "cluster": -1,

                    "cluster_name":
                        "Noise / Outlier",

                    "label":
                        "Tidak Terklasifikasi",

                    "jumlah_siswa":
                        int(total),

                    "interpretasi":
                        "Siswa tidak masuk cluster tertentu.",

                    "rekomendasi":
                        "Perlu observasi tambahan.",

                    "profile": None
                })

                continue

            cluster_info = cluster_interpretation.get(
                str(cluster_id),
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

                "total_cluster": valid_clusters,
            },

            "evaluation":
                best_result["evaluation"],

            "clusters":
                cluster_summary,

            "cluster_distribution":
                cluster_distribution,

            "noise":
                noise_info,

            "students":
                detail_siswa
        }

    except Exception as e:

        print(f"[RUN_ALL_ERROR] {e}")

        return {

            "status": "error",

            "message": str(e)
        }


# =====================================================
# ADMIN - RUN SELECTED ALGORITHM
# =====================================================

def run_selected_algorithm(algorithm_name):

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

        # =================================================
        # CEK UMAP
        # =================================================

        use_umap = "UMAP" in algorithm_name

        if use_umap:

            umap_result = run_umap(
                X_scaled,
                **BEST_CONFIG["umap"]
            )

            X_input = umap_result["embedding"]

        else:

            X_input = X_scaled

        # =================================================
        # RUN SELECTED ALGORITHM
        # =================================================
        algorithm_name = algorithm_name.upper()
        if "KMEANS" in algorithm_name:

            if use_umap:

                result = run_kmeans_pipeline(
                    X_input,
                    **BEST_CONFIG["kmeans_umap"]
                )

            else:

                result = run_kmeans_pipeline(
                    X_input,
                    **BEST_CONFIG["kmeans_scaled"]
                )

        elif "FCM" in algorithm_name:

            if use_umap:

                result = run_fcm_pipeline(
                    X_input,
                    **BEST_CONFIG["fcm_umap"]
                )

            else:

                result = run_fcm_pipeline(
                    X_input,
                    **BEST_CONFIG["fcm_scaled"]
                )

        elif (
            "DBSCAN" in algorithm_name
            and
            "HDBSCAN" not in algorithm_name
        ):

            if use_umap:

                result = run_dbscan_pipeline(
                    X_input,
                    **BEST_CONFIG["dbscan_umap"]
                )

            else:

                result = run_dbscan_pipeline(
                    X_input,
                    **BEST_CONFIG["dbscan_scaled"]
                )

        elif "HDBSCAN" in algorithm_name:

            if use_umap:

                result = run_hdbscan_pipeline(
                    X_input,
                    **BEST_CONFIG["hdbscan_umap"]
                )

            else:

                result = run_hdbscan_pipeline(
                    X_input,
                    **BEST_CONFIG["hdbscan_scaled"]
                )

        else:

            return {
                "status": "error",
                "message": "Algoritma tidak valid"
            }

        # =================================================
        # LABELS
        # =================================================

        labels = np.array(result["labels"])

        if len(labels) != len(student_info):

            raise ValueError(
                "Jumlah label dan siswa tidak sama"
            )

        if len(labels) == 0:

            return {

                "status": "error",

                "message":
                    "Labels clustering kosong"
            }

        print(f"[ADMIN] Algorithm: {algorithm_name}")

        print(f"[ADMIN] Total Labels: {len(labels)}")

        print(f"[ADMIN] Unique Labels: {set(labels)}")

        # =================================================
        # CLUSTER DISTRIBUTION
        # =================================================

        cluster_distribution = analyze_cluster_distribution(
            labels
        )

        # =================================================
        # NOISE INFORMATION
        # =================================================

        noise_info = noise_statistics(
            labels
        )

        # =================================================
        # TOTAL VALID CLUSTER
        # =================================================
        valid_clusters = len(

            set(
                int(x)
                for x in labels
                if int(x) != -1
            )
        )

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
        # DETAIL SISWA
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
                str(cluster_id),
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

        sorted_clusters = sorted(
            counter.items(),
            key=lambda x: int(x[0])
        )

        for cluster_id, total in sorted_clusters:

            cluster_id = int(cluster_id)

            if cluster_id == -1:

                cluster_summary.append({

                    "cluster": -1,

                    "cluster_name":
                        "Noise / Outlier",

                    "label":
                        "Tidak Terklasifikasi",

                    "jumlah_siswa":
                        int(total),

                    "interpretasi":
                        "Siswa tidak masuk cluster tertentu.",

                    "rekomendasi":
                        "Perlu observasi tambahan.",

                    "profile": None
                })

                continue

            cluster_info = cluster_interpretation.get(
                str(cluster_id),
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

                "selected_model": algorithm_name,

                "total_siswa": len(detail_siswa),

                "total_cluster": valid_clusters,
            },  

            "evaluation":
                result["evaluation"],

           "clusters":
                cluster_summary,

            "cluster_distribution":
                cluster_distribution,

            "noise":
                noise_info,

            "students":
                detail_siswa,
                
            "algorithm":
                algorithm_name,
        }

    except Exception as e:

        print(f"[RUN_SELECTED_ERROR] {e}")

        return {

            "status": "error",

            "message": str(e)
        }
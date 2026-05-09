import numpy as np

from collections import Counter

from ..models import SkorDimensi

# =====================================================
# PREPROCESSING
# =====================================================

from .preprocessing import preprocess_pipeline

# =====================================================
# CLUSTERING ALGORITHMS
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
# MAIN PIPELINE
# =====================================================

def run_all_algorithms():

    """
    MAIN ML ORCHESTRATOR

    FLOW:
    1. Load data
    2. Preprocessing
    3. Run 4 algoritma non-UMAP
    4. Run UMAP
    5. Run 4 algoritma UMAP
    6. Evaluasi seluruh algoritma
    7. Pilih best model
    8. Generate interpretasi cluster
    9. Build response final frontend
    """

    try:

        # =================================================
        # 1. LOAD DATA SISWA
        # =================================================
        students = list(

            SkorDimensi.objects
            .select_related("user")
            .all()
        )

        if len(students) < 3:

            return {
                "status": "error",
                "message":
                    "Minimal 3 siswa diperlukan"
            }

        # =================================================
        # 2. PREPROCESSING
        # =================================================
        try:

            (
                X_scaled,
                X_raw,
                student_info,
                scaler,
                summary
            ) = preprocess_pipeline(
                students
            )

        except Exception as e:

            return {
                "status": "error",
                "message":
                    f"Gagal preprocessing: {str(e)}"
            }

        # =================================================
        # 3. NON UMAP ALGORITHMS
        # =================================================
        results = {}

        try:

            # =============================================
            # KMEANS++
            # =============================================
            results["KMeans++"] = (
                run_kmeans_pipeline(
                    X_scaled
                )
            )

            # =============================================
            # FCM
            # =============================================
            results["FCM"] = (
                run_fcm_pipeline(
                    X_scaled
                )
            )

            # =============================================
            # DBSCAN
            # =============================================
            results["DBSCAN"] = (
                run_dbscan_pipeline(
                    X_scaled
                )
            )

            # =============================================
            # HDBSCAN
            # =============================================
            results["HDBSCAN"] = (
                run_hdbscan_pipeline(
                    X_scaled
                )
            )

        except Exception as e:

            return {
                "status": "error",
                "message":
                    f"Gagal clustering non-UMAP: {str(e)}"
            }

        # =================================================
        # 4. UMAP
        # =================================================
        try:

            umap_result = run_umap(
                X_scaled
            )

            X_umap = umap_result["embedding"]

        except Exception as e:

            return {
                "status": "error",
                "message":
                    f"Gagal menjalankan UMAP: {str(e)}"
            }

        # =================================================
        # 5. UMAP ALGORITHMS
        # =================================================
        try:

            # =============================================
            # UMAP + KMEANS++
            # =============================================
            results["UMAP + KMeans++"] = (
                run_kmeans_pipeline(
                    X_umap
                )
            )

            print("KMEANS UMAP BERHASIL")

            # =============================================
            # UMAP + FCM
            # =============================================
            results["UMAP + FCM"] = (
                run_fcm_pipeline(
                    X_umap
                )
            )

            print("FCM UMAP BERHASIL")

            # =============================================
            # UMAP + DBSCAN
            # =============================================
            results["UMAP + DBSCAN"] = (
                run_dbscan_pipeline(
                    X_umap
                )
            )

            print("DBSCAN UMAP BERHASIL")

            # =============================================
            # UMAP + HDBSCAN
            # =============================================
            results["UMAP + HDBSCAN"] = (
                run_hdbscan_pipeline(
                    X_umap
                )
            )

            print("HDBSCAN UMAP BERHASIL")

        except Exception as e:

            return {
                "status": "error",
                "message":
                    f"Gagal clustering UMAP: {str(e)}"
            }

        except Exception as e:

            return {
                "status": "error",
                "message":
                    f"Gagal clustering UMAP: {str(e)}"
            }

        # =================================================
        # 6. SELECT BEST MODEL
        # =================================================
        try:

            best_algorithm = (
                select_best_model(
                    results
                )
            )

        except Exception as e:

            return {
                "status": "error",
                "message":
                    f"Gagal memilih best model: {str(e)}"
            }

        # =================================================
        # 7. AMBIL BEST RESULT
        # =================================================
        best_result = results[
            best_algorithm
        ]

        labels = np.array(
            best_result["labels"]
        )

        # =================================================
        # 8. INTERPRETASI CLUSTER
        # =================================================
        try:

            cluster_interpretation = (
                generate_cluster_interpretation(
                    X_raw=X_raw,
                    labels=labels
                )
            )

        except Exception as e:

            return {
                "status": "error",
                "message":
                    f"Gagal interpretasi cluster: {str(e)}"
            }

        # =================================================
        # 9. BUILD DETAIL SISWA
        # =================================================
        detail_siswa = []

        for student, label in zip(
            student_info,
            labels
        ):

            cluster_id = int(label)

            # =============================================
            # HANDLE NOISE
            # =============================================
            if cluster_id == -1:

                detail_siswa.append({

                    "user_id":
                        student["user_id"],

                    "nama":
                        student["nama"],

                    "email":
                        student["email"],

                    "cluster":
                        -1,

                    "cluster_name":
                        "Noise / Outlier",

                    "label":
                        "Tidak Terklasifikasi",

                    "interpretasi":
                        "Siswa tidak masuk ke cluster tertentu.",

                    "rekomendasi":
                        "Perlu observasi tambahan.",

                    "profile":
                        None
                })

                continue

            # =============================================
            # AMBIL INTERPRETASI CLUSTER
            # =============================================
            cluster_info = (
                cluster_interpretation.get(
                    cluster_id,
                    {}
                )
            )

            detail_siswa.append({

                "user_id":
                    student["user_id"],

                "nama":
                    student["nama"],

                "email":
                    student["email"],

                "cluster":
                    cluster_id,

                "cluster_name":
                    cluster_info.get(
                        "cluster_name"
                    ),

                "label":
                    cluster_info.get(
                        "label"
                    ),

                "interpretasi":
                    cluster_info.get(
                        "deskripsi"
                    ),

                "rekomendasi":
                    cluster_info.get(
                        "rekomendasi"
                    ),

                "profile":
                    cluster_info.get(
                        "profile"
                    )
            })

        # =================================================
        # 10. CLUSTER SUMMARY
        # =================================================
        cluster_summary = []

        counter = Counter(labels)

        for cluster_id, total in counter.items():

            cluster_id = int(cluster_id)

            # skip noise
            if cluster_id == -1:
                continue

            cluster_info = (
                cluster_interpretation.get(
                    cluster_id,
                    {}
                )
            )

            cluster_summary.append({

                "cluster":
                    cluster_id,

                "cluster_name":
                    cluster_info.get(
                        "cluster_name"
                    ),

                "label":
                    cluster_info.get(
                        "label"
                    ),

                "jumlah_siswa":
                    int(total),

                "interpretasi":
                    cluster_info.get(
                        "deskripsi"
                    ),

                "rekomendasi":
                    cluster_info.get(
                        "rekomendasi"
                    ),

                "profile":
                    cluster_info.get(
                        "profile"
                    )
            })

        # =================================================
        # 11. FINAL RESPONSE
        # =================================================
        final_response = {

            "status": "success",

            "summary": {

                "best_model":
                    best_algorithm,

                "total_siswa":
                    len(detail_siswa),

                "total_cluster":
                    len(cluster_summary)
            },

            "evaluation":
                best_result[
                    "evaluation"
                ],

            "clusters":
                cluster_summary,

            "students":
                detail_siswa,

            # =============================================
            # OPTIONAL UNTUK ADMIN / DEBUG
            # =============================================
            "all_results":
                results
        }

        return final_response

    except Exception as e:

        return {

            "status": "error",

            "message": str(e)
        }
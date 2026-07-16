import os
import numpy as np
from collections import Counter

from ..models import SkorDimensi

from .preprocessing import (
    preprocess_pipeline,
    RANDOM_STATE,
)

from .clustering.kmeans_service  import run_kmeans_pipeline
from .clustering.fcm_service     import run_fcm_pipeline
from .clustering.dbscan_service  import run_dbscan_pipeline
from .clustering.hdbscan_service import run_hdbscan_pipeline

from .evaluation_service import (
    select_best_model,
    analyze_cluster_distribution,
    noise_statistics,
)

from .interpretasi_fslsm import generate_cluster_interpretation
from .umap_service import run_umap


# =====================================================
# PATH MODEL .pkl
# Letakkan umap_reducer.pkl di:
#   backend/chatbot/services/ml_models/umap_reducer.pkl
# =====================================================

_SERVICES_DIR  = os.path.dirname(os.path.abspath(__file__))
_MODEL_DIR     = os.path.join(_SERVICES_DIR, "ml_models")
UMAP_PKL_PATH  = os.path.join(_MODEL_DIR, "umap_reducer.pkl")
HDBSCAN_ACTIVE_PKL_PATH = os.path.join(_MODEL_DIR, "hdbscan_model_active.pkl")
X_UMAP_ACTIVE_PATH      = os.path.join(_MODEL_DIR, "X_umap_active.pkl")
STUDENT_INFO_ACTIVE_PATH = os.path.join(_MODEL_DIR, "student_info_active.pkl")

# =====================================================
# BEST CONFIGURATION
# Sumber: hasil running Notebook A FSLSM DataPrimer FINAL
#
# UMAP     : n_neighbors=5, min_dist=0.05 (trustworthiness=0.9789)
# K optimal: best_k_scaled=2, best_k_umap=5
# DBSCAN   : eps_scaled=1.6769, eps_umap=0.9186
# =====================================================

BEST_CONFIG = {

    "kmeans_scaled": {
        "n_clusters"  : 2,
        "init"        : "k-means++",
        "n_init"      : 10,
        "max_iter"    : 300,
        "random_state": RANDOM_STATE,
    },

    "kmeans_umap": {
        "n_clusters"  : 5,
        "init"        : "k-means++",
        "n_init"      : 10,
        "max_iter"    : 300,
        "random_state": RANDOM_STATE,
    },

    "fcm_scaled": {
        "n_clusters": 2,
        "m"         : 2.0,
        "error"     : 0.005,
        "maxiter"   : 1000,
        "seed"      : RANDOM_STATE,
    },

    "fcm_umap": {
        "n_clusters": 5,
        "m"         : 2.0,
        "error"     : 0.005,
        "maxiter"   : 1000,
        "seed"      : RANDOM_STATE,
    },

    "dbscan_scaled": {
        "eps"        : 1.6769,
        "min_samples": 5,
    },

    "dbscan_umap": {
        "eps"        : 0.9186,
        "min_samples": 5,
    },

    "hdbscan_scaled": {
        "min_cluster_size": 5,
        "min_samples": 1,
    },

    "hdbscan_umap": {
        "min_cluster_size": 5,
        "min_samples": 1,
    },

    # Dipakai sebagai FALLBACK jika umap_reducer.pkl tidak ditemukan
    "umap": {
        "n_neighbors" : 5,
        "min_dist"    : 0.25,
        "n_components": 2,
        "random_state": RANDOM_STATE,
    },
}


# =====================================================
# HELPER: GET UMAP EMBEDDING
#
# Prioritas:
# 1. Load umap_reducer.pkl dari notebook → .transform()
#    Embedding identik dengan notebook
# 2. Fallback: fit UMAP baru dari data saat ini
# =====================================================

X_UMAP_TRAIN_PATH = os.path.join(_MODEL_DIR, "X_umap_train.pkl")
STUDENT_INFO_TRAIN_PATH = os.path.join(_MODEL_DIR, "student_info_train.pkl")

def _get_umap_embedding(X_scaled, student_info):
    """
    Strategi:
    1. Jika data SAMA PERSIS dengan training (jumlah & user_id identik)
       → pakai X_umap_train.pkl (embedding asli dari fit_transform)
    2. Jika data berubah (ada siswa baru)
       → gunakan reducer.transform() untuk SEMUA data
         (embedding akan sedikit berbeda dari notebook, ini WAJAR)
    """
    try:
        import joblib
        if os.path.exists(X_UMAP_TRAIN_PATH) and os.path.exists(STUDENT_INFO_TRAIN_PATH):
            X_umap_train    = joblib.load(X_UMAP_TRAIN_PATH)
            info_train      = joblib.load(STUDENT_INFO_TRAIN_PATH)

            train_uids    = [s["user_id"] for s in info_train]
            current_uids  = [s["user_id"] for s in student_info]

            if train_uids == current_uids:
                print(f"[UMAP] Data identik dengan training → pakai embedding asli (exact match)")
                return X_umap_train
            else:
                print(f"[UMAP] Data berubah ({len(current_uids)} vs {len(train_uids)} siswa) "
                      f"→ transform (embedding approximate)")
    except Exception as e:
        print(f"[UMAP] Gagal load X_umap_train: {e}")

    # Fallback: transform pakai reducer
    try:
        import joblib
        if os.path.exists(UMAP_PKL_PATH):
            umap_reducer = joblib.load(UMAP_PKL_PATH)
            X_umap = umap_reducer.transform(X_scaled)
            print(f"[UMAP] Loaded reducer.pkl → transform (approximate)")
            return X_umap
    except Exception as e:
        print(f"[UMAP] Gagal load reducer pkl: {e}")

    umap_result = run_umap(X_scaled, **BEST_CONFIG["umap"])
    print(f"[UMAP] Fitted from scratch (fallback)")
    return umap_result["embedding"]


# =====================================================
# HELPER: BUILD STUDENT DETAIL
# =====================================================

def _build_student_detail(student_info, labels, cluster_interpretation):
    detail_siswa = []

    for student, label in zip(student_info, labels):
        cluster_id = int(label)

        if cluster_id == -1:
            detail_siswa.append({
                "user_id"     : student["user_id"],
                "nama"        : student["nama"],
                "email"       : student["email"],
                "cluster"     : -1,
                "cluster_name": "Noise / Outlier",
                "label"       : "Tidak Terklasifikasi",
                "interpretasi": "Siswa tidak masuk cluster tertentu.",
                "rekomendasi" : "Perlu observasi tambahan.",
                "profile"     : None,
            })
            continue

        cluster_info = cluster_interpretation.get(cluster_id, {})
        detail_siswa.append({
            "user_id"     : student["user_id"],
            "nama"        : student["nama"],
            "email"       : student["email"],
            "cluster"     : cluster_id,
            "cluster_name": cluster_info.get("cluster_name"),
            "label"       : cluster_info.get("label"),
            "interpretasi": cluster_info.get("deskripsi"),
            "rekomendasi" : cluster_info.get("rekomendasi"),
            "profile"     : cluster_info.get("profile"),
        })

    return detail_siswa


# =====================================================
# HELPER: BUILD CLUSTER SUMMARY
# =====================================================

def _build_cluster_summary(labels, cluster_interpretation):
    cluster_summary = []
    counter         = Counter(int(l) for l in labels)

    for cluster_id, total in sorted(counter.items()):
        if cluster_id == -1:
            cluster_summary.append({
                "cluster"     : -1,
                "cluster_name": "Noise / Outlier",
                "label"       : "Tidak Terklasifikasi",
                "jumlah_siswa": int(total),
                "interpretasi": "Siswa tidak masuk cluster tertentu.",
                "rekomendasi" : "Perlu observasi tambahan.",
                "profile"     : None,
            })
            continue

        cluster_info = cluster_interpretation.get(cluster_id, {})
        cluster_summary.append({
            "cluster"     : cluster_id,
            "cluster_name": cluster_info.get("cluster_name"),
            "label"       : cluster_info.get("label"),
            "jumlah_siswa": int(total),
            "interpretasi": cluster_info.get("deskripsi"),
            "rekomendasi" : cluster_info.get("rekomendasi"),
            "profile"     : cluster_info.get("profile"),
        })

    return cluster_summary


# =====================================================
# HELPER: SIMPAN HDBSCAN MODEL AKTIF
# Dipakai untuk regrouping dinamis oleh tutor
# =====================================================

def _save_hdbscan_active(clusterer, X_umap, student_info):
    """
    Simpan objek HDBSCAN yang sudah di-fit + embedding UMAP + info siswa.
    File ini dipakai oleh regrouping_service untuk potong condensed tree
    tanpa perlu fit HDBSCAN ulang.

    Overwrite tiap kali analisis utama dijalankan.
    """
    try:
        import joblib
        os.makedirs(_MODEL_DIR, exist_ok=True)

        joblib.dump(clusterer,     HDBSCAN_ACTIVE_PKL_PATH)
        joblib.dump(X_umap,        X_UMAP_ACTIVE_PATH)
        joblib.dump(student_info,  STUDENT_INFO_ACTIVE_PATH)

        print(f"[REGROUP-READY] HDBSCAN active saved to {HDBSCAN_ACTIVE_PKL_PATH}")
    except Exception as e:
        print(f"[REGROUP-READY] Gagal simpan HDBSCAN active: {e}")


# =====================================================
# TUTOR — RUN ALL ALGORITHMS
# =====================================================

def run_all_algorithms():
    try:

        students = list(
            SkorDimensi.objects
            .select_related("user")
            .order_by("user_id")
        )

        if len(students) < 3:
            return {"status": "error", "message": "Minimal 3 siswa diperlukan"}

        X_scaled, X_raw, student_info, scaler, summary = preprocess_pipeline(students)

        results = {}

        # ── Non-UMAP ──────────────────────────────
        print("[RUNNING] KMeans++")
        results["KMeans++"] = run_kmeans_pipeline(
            X_scaled, **BEST_CONFIG["kmeans_scaled"]
        )

        print("[RUNNING] FCM")
        results["FCM"] = run_fcm_pipeline(
            X_scaled, **BEST_CONFIG["fcm_scaled"]
        )

        print("[RUNNING] DBSCAN")
        results["DBSCAN"] = run_dbscan_pipeline(
            X_scaled, **BEST_CONFIG["dbscan_scaled"]
        )

        print("[RUNNING] HDBSCAN")
        results["HDBSCAN"] = run_hdbscan_pipeline(
            X_scaled, **BEST_CONFIG["hdbscan_scaled"]
        )

        # ── UMAP embedding (load pkl atau fit baru) ─
        print("[RUNNING] UMAP")
        X_umap = _get_umap_embedding(X_scaled, student_info)

        # ── UMAP + algorithms ─────────────────────
        print("[RUNNING] UMAP + KMeans++")
        results["UMAP + KMeans++"] = run_kmeans_pipeline(
            X_umap, **BEST_CONFIG["kmeans_umap"]
        )

        print("[RUNNING] UMAP + FCM")
        results["UMAP + FCM"] = run_fcm_pipeline(
            X_umap, **BEST_CONFIG["fcm_umap"]
        )

        print("[RUNNING] UMAP + DBSCAN")
        results["UMAP + DBSCAN"] = run_dbscan_pipeline(
            X_umap, **BEST_CONFIG["dbscan_umap"]
        )

        print("[RUNNING] UMAP + HDBSCAN")
        results["UMAP + HDBSCAN"] = run_hdbscan_pipeline(
            X_umap, **BEST_CONFIG["hdbscan_umap"]
        )

        # ── Best model ────────────────────────────
        best_algorithm = select_best_model(results)
        best_result    = results[best_algorithm]
        labels         = np.array(best_result["labels"])

        # ── SIMPAN HDBSCAN AKTIF UNTUK REGROUPING ──
        # Hanya kalau best model adalah HDBSCAN (dengan/tanpa UMAP)
        if "HDBSCAN" in best_algorithm.upper():
            active_model = best_result.get("model")
            if active_model is not None:
                if "UMAP" in best_algorithm.upper():
                    _save_hdbscan_active(active_model, X_umap, student_info)
                else:
                    _save_hdbscan_active(active_model, X_scaled, student_info)

        if len(labels) != len(student_info):
            raise ValueError("Jumlah label dan siswa tidak sama")
        if len(labels) == 0:
            return {"status": "error", "message": "Labels clustering kosong"}

        print(f"[BEST MODEL] {best_algorithm}")
        print(f"[BEST MODEL] Total Labels: {len(labels)}")
        print(f"[BEST MODEL] Unique Labels: {set(int(l) for l in labels)}")

        cluster_distribution   = analyze_cluster_distribution(labels)
        noise_info             = noise_statistics(labels)
        valid_clusters         = len({int(x) for x in labels if int(x) != -1})
        cluster_interpretation = generate_cluster_interpretation(
            X_raw=X_raw, labels=labels
        )

        detail_siswa    = _build_student_detail(student_info, labels, cluster_interpretation)
        cluster_summary = _build_cluster_summary(labels, cluster_interpretation)

        return {
            "status": "success",
            "summary": {
                "best_model"   : best_algorithm,
                "total_siswa"  : len(detail_siswa),
                "total_cluster": valid_clusters,
            },
            "evaluation"          : best_result["evaluation"],
            "clusters"            : cluster_summary,
            "cluster_distribution": cluster_distribution,
            "noise"               : noise_info,
            "students"            : detail_siswa,
        }

    except Exception as e:
        print(f"[RUN_ALL_ERROR] {e}")
        return {"status": "error", "message": str(e)}


# =====================================================
# ADMIN — RUN SELECTED ALGORITHM
# =====================================================

_ALGO_MAP = {
    "KMEANS" : ("kmeans_scaled", "kmeans_umap",  run_kmeans_pipeline),
    "FCM"    : ("fcm_scaled",    "fcm_umap",     run_fcm_pipeline),
    "DBSCAN" : ("dbscan_scaled", "dbscan_umap",  run_dbscan_pipeline),
    "HDBSCAN": ("hdbscan_scaled","hdbscan_umap", run_hdbscan_pipeline),
}


def run_selected_algorithm(algorithm_name):
    try:

        students = list(
            SkorDimensi.objects
            .select_related("user")
            .order_by("user_id")
        )

        if len(students) < 3:
            return {"status": "error", "message": "Minimal 3 siswa diperlukan"}

        X_scaled, X_raw, student_info, scaler, summary = preprocess_pipeline(students)

        algo_upper = algorithm_name.upper()
        use_umap   = "UMAP" in algo_upper

        if use_umap:
            X_input = _get_umap_embedding(X_scaled, student_info)   # load pkl atau fit baru
        else:
            X_input = X_scaled

        # Resolusi algoritma — HDBSCAN dicek sebelum DBSCAN
        algo_key = None
        for key in _ALGO_MAP:
            if key == "DBSCAN" and "HDBSCAN" in algo_upper:
                continue
            if key in algo_upper:
                algo_key = key
                break

        if algo_key is None:
            return {"status": "error", "message": f"Algoritma '{algorithm_name}' tidak valid"}

        config_key_scaled, config_key_umap, run_fn = _ALGO_MAP[algo_key]
        config_key = config_key_umap if use_umap else config_key_scaled

        print(f"[ADMIN] Running: {algorithm_name} | use_umap={use_umap} | config={config_key}")

        result = run_fn(X_input, **BEST_CONFIG[config_key])

        labels = np.array(result["labels"])

        # ── SIMPAN HDBSCAN AKTIF UNTUK REGROUPING ──
        if algo_key == "HDBSCAN":
            active_model = result.get("model")
            if active_model is not None:
                _save_hdbscan_active(active_model, X_input, student_info)

        if len(labels) != len(student_info):
            raise ValueError("Jumlah label dan siswa tidak sama")
        if len(labels) == 0:
            return {"status": "error", "message": "Labels clustering kosong"}

        print(f"[ADMIN] Total Labels: {len(labels)}")
        print(f"[ADMIN] Unique Labels: {set(int(l) for l in labels)}")

        cluster_distribution   = analyze_cluster_distribution(labels)
        noise_info             = noise_statistics(labels)
        valid_clusters         = len({int(x) for x in labels if int(x) != -1})
        cluster_interpretation = generate_cluster_interpretation(
            X_raw=X_raw, labels=labels
        )

        detail_siswa    = _build_student_detail(student_info, labels, cluster_interpretation)
        cluster_summary = _build_cluster_summary(labels, cluster_interpretation)

        return {
            "status": "success",
            "summary": {
                "selected_model": algorithm_name,
                "total_siswa"   : len(detail_siswa),
                "total_cluster" : valid_clusters,
            },
            "evaluation"          : result["evaluation"],
            "clusters"            : cluster_summary,
            "cluster_distribution": cluster_distribution,
            "noise"               : noise_info,
            "students"            : detail_siswa,
            "algorithm"           : algorithm_name,
        }

    except Exception as e:
        print(f"[RUN_SELECTED_ERROR] {e}")
        return {"status": "error", "message": str(e)}
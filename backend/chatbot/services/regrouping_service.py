"""
REGROUPING SERVICE - Fixed version
==================================
Grouping dinamis via cluster_selection_epsilon HDBSCAN.

Alur:
1. Load embedding UMAP yang IDENTIK dengan analisis utama (X_umap_active.pkl)
2. Fit HDBSCAN dengan cluster_selection_epsilon yang di-binary-search
3. Titik yang di analisis utama masuk cluster → tetap masuk cluster (mungkin gabungan)
4. Titik noise di analisis utama → tetap noise
5. Hasil konsisten karena embedding sama dan filosofi HDBSCAN dihormati
"""

import os
import numpy as np
from collections import Counter

import hdbscan
import joblib

from ..models import SkorDimensi
from .interpretasi_fslsm import generate_cluster_interpretation
from .evaluation_service import evaluate_clustering


# =====================================================
# PATH
# =====================================================

_SERVICES_DIR            = os.path.dirname(os.path.abspath(__file__))
_MODEL_DIR               = os.path.join(_SERVICES_DIR, "ml_models")
HDBSCAN_ACTIVE_PKL_PATH  = os.path.join(_MODEL_DIR, "hdbscan_model_active.pkl")
X_UMAP_ACTIVE_PATH       = os.path.join(_MODEL_DIR, "X_umap_active.pkl")
STUDENT_INFO_ACTIVE_PATH = os.path.join(_MODEL_DIR, "student_info_active.pkl")


# =====================================================
# KONFIGURASI
# =====================================================

MIN_N_CLUSTERS      = 2
MAX_N_CLUSTERS      = 50
BINARY_SEARCH_ITERS = 30
EPSILON_LOW         = 0.0
EPSILON_HIGH        = 5.0


# =====================================================
# HELPER
# =====================================================

def _count_valid_clusters(labels):
    return len({int(l) for l in labels if int(l) != -1})


def _find_epsilon_for_target(X_umap, target_n, base_params):
    """
    Binary search cluster_selection_epsilon supaya HDBSCAN hasilkan ≈ target_n cluster.

    Kunci: parameter min_cluster_size dan min_samples SAMA dengan analisis utama,
    yang berubah hanya cluster_selection_epsilon.
    Ini menjaga filosofi HDBSCAN — titik yang berkerumun tetap dalam cluster,
    hanya level potong tree yang berubah.
    """
    eps_low  = EPSILON_LOW
    eps_high = EPSILON_HIGH

    best_labels = None
    best_n      = None
    best_eps    = None

    for iteration in range(BINARY_SEARCH_ITERS):
        eps_mid = (eps_low + eps_high) / 2

        params = dict(base_params)
        params["cluster_selection_epsilon"] = eps_mid

        clusterer = hdbscan.HDBSCAN(**params)
        labels    = clusterer.fit_predict(X_umap)
        n_valid   = _count_valid_clusters(labels)

        if best_n is None or abs(n_valid - target_n) < abs(best_n - target_n):
            best_labels = labels
            best_n      = n_valid
            best_eps    = eps_mid

        if n_valid == target_n:
            return labels, n_valid, eps_mid

        # Semakin tinggi epsilon → semakin sedikit cluster
        if n_valid > target_n:
            eps_low = eps_mid   # perlu epsilon lebih tinggi
        else:
            eps_high = eps_mid  # epsilon terlalu tinggi, turunkan

    return best_labels, best_n, best_eps


# =====================================================
# BUILD RESPONSE HELPERS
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
# MAIN
# =====================================================

def run_regrouping(target_n):
    try:
        # ── VALIDASI INPUT ──────────────────────────
        try:
            target_n = int(target_n)
        except (TypeError, ValueError):
            return {
                "status" : "error",
                "message": "Jumlah kelas harus berupa angka."
            }

        if target_n < MIN_N_CLUSTERS or target_n > MAX_N_CLUSTERS:
            return {
                "status" : "error",
                "message": (
                    f"Jumlah kelas harus antara "
                    f"{MIN_N_CLUSTERS} dan {MAX_N_CLUSTERS}."
                )
            }

        # ── CEK MODEL AKTIF ─────────────────────────
        if not os.path.exists(HDBSCAN_ACTIVE_PKL_PATH):
            return {
                "status" : "error",
                "message": (
                    "Model aktif belum tersedia. "
                    "Silakan jalankan Analisis Utama terlebih dahulu."
                )
            }

        # ── LOAD MODEL & DATA AKTIF ─────────────────
        clusterer_active = joblib.load(HDBSCAN_ACTIVE_PKL_PATH)
        X_umap           = joblib.load(X_UMAP_ACTIVE_PATH)
        student_info     = joblib.load(STUDENT_INFO_ACTIVE_PATH)

        # Ambil parameter dari clusterer analisis utama
        # Ini KUNCI: parameter sama dengan analisis utama, cuma epsilon yang berubah
        base_params = {
            "min_cluster_size" : clusterer_active.min_cluster_size,
            "min_samples"      : clusterer_active.min_samples,
            "metric"           : clusterer_active.metric,
            "prediction_data"  : False,
        }

        print(
            f"[REGROUP] Base params from active model: {base_params}"
        )
        print(
            f"[REGROUP] Target N = {target_n} "
            f"({len(student_info)} siswa)"
        )

        # ── BINARY SEARCH EPSILON ───────────────────
        labels, actual_n, eps_used = _find_epsilon_for_target(
            X_umap, target_n, base_params
        )

        if labels is None or len(labels) == 0:
            return {
                "status" : "error",
                "message": "Regrouping gagal menghasilkan cluster."
            }

        n_noise = int(np.sum(labels == -1))
        print(
            f"[REGROUP] Actual N = {actual_n} "
            f"(epsilon={eps_used:.4f}, noise={n_noise})"
        )

        # ── EVALUASI SI/DBI/CHI UNTUK KOMBINASI N INI ────────
        evaluation = evaluate_clustering(X_umap, labels)
        print(
            f"[REGROUP] Evaluation: "
            f"SI={evaluation['silhouette']}, "
            f"DBI={evaluation['dbi']}, "
            f"CHI={evaluation['chi']}"
        )

        # ── AMBIL X_raw UNTUK INTERPRETASI ──────────
        user_ids = [s["user_id"] for s in student_info]
        skor_qs  = SkorDimensi.objects.filter(
            user_id__in=user_ids
        ).select_related("user")

        skor_map = {s.user_id: s for s in skor_qs}

        X_raw = np.array([
            [
                skor_map[uid].active_reflective,
                skor_map[uid].sensing_intuitive,
                skor_map[uid].visual_verbal,
                skor_map[uid].sequential_global,
            ]
            for uid in user_ids
            if uid in skor_map
        ])

        # ── INTERPRETASI ────────────────────────────
        cluster_interpretation = generate_cluster_interpretation(
            X_raw=X_raw, labels=labels
        )

        detail_siswa    = _build_student_detail(
            student_info, labels, cluster_interpretation
        )
        cluster_summary = _build_cluster_summary(
            labels, cluster_interpretation
        )

        # ── PESAN INFORMATIF ────────────────────────
        if actual_n == target_n:
            message = f"Berhasil membagi siswa ke {actual_n} kelas."
        else:
            message = (
                f"Anda meminta {target_n} kelas, namun struktur data "
                f"hanya memungkinkan pembagian ke {actual_n} kelas. "
                f"Sistem menggunakan {actual_n} kelas yang paling "
                f"mendekati permintaan Anda."
            )

        return {
            "status" : "success",
            "message": message,
            "summary": {
                "target_n"      : target_n,
                "actual_n"      : actual_n,
                "epsilon_used"  : round(float(eps_used), 4),
                "total_siswa"   : len(detail_siswa),
                "total_noise"   : n_noise,
                "total_cluster" : actual_n,
                "silhouette"    : evaluation["silhouette"],
                "dbi"           : evaluation["dbi"],
                "chi"           : evaluation["chi"],
            },
            "clusters": cluster_summary,
            "students": detail_siswa,
        }

    except Exception as e:
        import traceback
        print("\n========== ERROR REGROUPING ==========")
        traceback.print_exc()
        print("========================================\n")
        return {
            "status" : "error",
            "message": f"Regrouping error: {str(e)}"
        }
import os
import numpy as np
from sklearn.preprocessing import StandardScaler


# =====================================================
# KONSTANTA FSLSM
# =====================================================

RANDOM_STATE = 42

FSLSM_FEATURES = [
    "active_reflective",
    "sensing_intuitive",
    "visual_verbal",
    "sequential_global",
]

ILS_MIN      = -11
ILS_MAX      = 11
MIN_STUDENTS = 10

# =====================================================
# PATH MODEL .pkl
# Letakkan scaler.pkl di:
#   backend/chatbot/services/ml_models/scaler.pkl
# =====================================================

_SERVICES_DIR = os.path.dirname(os.path.abspath(__file__))
_MODEL_DIR    = os.path.join(_SERVICES_DIR, "ml_models")
SCALER_PATH   = os.path.join(_MODEL_DIR, "scaler.pkl")


# =====================================================
# VALIDASI FIELD
# =====================================================

def validate_features(data):
    if len(data) == 0:
        raise ValueError("Dataset siswa kosong")
    if len(data) < MIN_STUDENTS:
        raise ValueError(
            f"Minimal diperlukan {MIN_STUDENTS} siswa untuk clustering."
        )
    for item in data:
        for field in FSLSM_FEATURES:
            if not hasattr(item, field):
                raise ValueError(f"Field '{field}' tidak ditemukan")
    return True


# =====================================================
# EXTRACT FEATURE
# =====================================================

def extract_features(data):
    features     = []
    student_info = []
    for item in data:
        features.append([
            item.active_reflective,
            item.sensing_intuitive,
            item.visual_verbal,
            item.sequential_global,
        ])
        student_info.append({
            "user_id": item.user.id,
            "nama"   : (getattr(item.user, "first_name", "") or item.user.username),
            "email"  : item.user.email if item.user.email else "-",
        })
    return np.array(features), student_info


# =====================================================
# DEDUPLIKASI BERDASARKAN USER_ID
# =====================================================

def deduplicate_by_user_id(student_info, X_raw):
    seen_user_ids = {}
    removed_count = 0
    removed_ids   = []
    for idx, info in enumerate(student_info):
        uid = info["user_id"]
        if uid in seen_user_ids:
            removed_ids.append(uid)
            removed_count += 1
        seen_user_ids[uid] = idx
    keep_indices = sorted(seen_user_ids.values())
    X_dedup      = X_raw[keep_indices]
    info_dedup   = [student_info[i] for i in keep_indices]
    return X_dedup, info_dedup, removed_count, removed_ids


# =====================================================
# VALIDASI
# =====================================================

def validate_missing(X):
    if np.isnan(X).any():
        raise ValueError("Terdapat nilai kosong (NaN)")
    if np.isinf(X).any():
        raise ValueError("Terdapat nilai infinite")

def validate_dimensions(X):
    if X.shape[1] != len(FSLSM_FEATURES):
        raise ValueError("Jumlah dimensi FSLSM tidak valid")

def validate_range(X, student_info):
    invalid_students = []
    for idx, row in enumerate(X):
        for val in row:
            if val < ILS_MIN or val > ILS_MAX:
                invalid_students.append({
                    "user_id": student_info[idx]["user_id"],
                    "nama"   : student_info[idx]["nama"],
                    "nilai"  : row.tolist(),
                })
                break
    if len(invalid_students) > 0:
        raise ValueError(
            f"Terdapat {len(invalid_students)} siswa dengan skor di luar "
            f"range ILS (-11 s/d +11). Contoh: {invalid_students[:3]}"
        )

def validate_outlier(X):
    std = np.std(X, axis=0)
    std[std == 0] = 1
    z_scores = np.abs((X - np.mean(X, axis=0)) / std)
    if (z_scores > 5).any():
        print("[WARNING] Extreme outlier detected (z-score > 5)")

def validate_constant_feature(X):
    stds = np.std(X, axis=0)
    if np.any(stds == 0):
        raise ValueError("Terdapat feature dengan variansi nol")

def convert_to_numeric(X):
    try:
        X = X.astype(float)
        if np.isnan(X).any():
            raise ValueError("Terdapat nilai non numerik")
        return X
    except Exception as e:
        raise ValueError(f"Gagal konversi numerik: {str(e)}")


# =====================================================
# SCALING — LOAD DARI .pkl ATAU FIT BARU
#
# Prioritas:
# 1. Load scaler.pkl dari notebook → .transform() saja
#    Mean dan std identik dengan notebook
# 2. Fallback: fit StandardScaler baru dari data saat ini
# =====================================================

def scale_features(X):
    try:
        import joblib
        if os.path.exists(SCALER_PATH):
            scaler   = joblib.load(SCALER_PATH)
            X_scaled = scaler.transform(X)      # transform, BUKAN fit_transform
            print(f"[SCALER] Loaded from pkl → {SCALER_PATH}")
            return X_scaled, scaler
        else:
            print(f"[SCALER] pkl tidak ditemukan → fallback fit baru")
    except Exception as e:
        print(f"[SCALER] Gagal load pkl: {e} → fallback fit baru")

    scaler   = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    return X_scaled, scaler


# =====================================================
# MAIN PIPELINE
# =====================================================

def preprocess_pipeline(data):
    validate_features(data)

    X_raw, student_info = extract_features(data)
    X_raw = convert_to_numeric(X_raw)

    validate_dimensions(X_raw)
    validate_missing(X_raw)
    validate_constant_feature(X_raw)
    validate_outlier(X_raw)
    validate_range(X_raw, student_info)

    X_raw, student_info, removed_count, removed_ids = deduplicate_by_user_id(
        student_info, X_raw
    )

    if removed_count > 0:
        print(
            f"[PREPROCESSING] {removed_count} user_id duplikat dihapus. "
            f"user_id: {removed_ids[:5]}"
            f"{'...' if len(removed_ids) > 5 else ''}"
        )

    if len(X_raw) < MIN_STUDENTS:
        raise ValueError(
            f"Setelah dedup tersisa {len(X_raw)} siswa, "
            f"minimal {MIN_STUDENTS} diperlukan."
        )

    X_scaled, scaler = scale_features(X_raw)

    print(
        f"[PREPROCESSING] "
        f"Students={len(student_info)} | "
        f"Shape={X_scaled.shape} | "
        f"Duplicates removed={removed_count}"
    )

    summary = {
        "total_students"  : len(student_info),
        "total_duplicates": removed_count,
        "removed_user_ids": removed_ids,
        "total_features"  : len(FSLSM_FEATURES),
        "feature_names"   : FSLSM_FEATURES,
        "scaler_mean"     : scaler.mean_.tolist(),
        "scaler_scale"    : scaler.scale_.tolist(),
        "scaler_type"     : "StandardScaler",
    }

    return X_scaled, X_raw, student_info, scaler, summary
import numpy as np

from sklearn.preprocessing import StandardScaler


# =====================================================
# KONSTANTA FSLSM
# =====================================================

FSLSM_FEATURES = [
    "active_reflective",
    "sensing_intuitive",
    "visual_verbal",
    "sequential_global",
]

ILS_MIN = -11
ILS_MAX = 11


# =====================================================
# VALIDASI FIELD
# =====================================================

def validate_features(data):

    if len(data) == 0:

        raise ValueError(
            "Dataset siswa kosong"
        )

    for item in data:

        for field in FSLSM_FEATURES:

            if not hasattr(item, field):

                raise ValueError(
                    f"Field '{field}' tidak ditemukan"
                )

    return True


# =====================================================
# EXTRACT FEATURE
# =====================================================

def extract_features(data):

    features = []

    student_info = []

    for item in data:

        features.append([
            item.active_reflective,
            item.sensing_intuitive,
            item.visual_verbal,
            item.sequential_global
        ])

        student_info.append({
            "user_id": item.user.id,

            "nama": (
                getattr(item.user, "first_name", "")
                or item.user.username
            ),

            "email": (
                item.user.email
                if item.user.email
                else "-"
            )
        })

    return np.array(features), student_info


# =====================================================
# VALIDASI DUPLICATE
# =====================================================

def validate_duplicate(X):

    unique_rows = np.unique(X, axis=0)

    duplicate_count = len(X) - len(unique_rows)

    return duplicate_count


# =====================================================
# KONVERSI NUMERIC
# =====================================================

def convert_to_numeric(X):

    try:

        return X.astype(float)

    except Exception as e:

        raise ValueError(
            f"Gagal konversi numerik: {str(e)}"
        )


# =====================================================
# VALIDASI MISSING VALUE
# =====================================================

def validate_missing(X):

    if np.isnan(X).any():

        raise ValueError(
            "Terdapat nilai kosong (NaN)"
        )


# =====================================================
# VALIDASI RANGE ILS
# =====================================================

def validate_range(X, student_info):

    invalid_students = []

    for idx, row in enumerate(X):

        for val in row:

            if val < ILS_MIN or val > ILS_MAX:

                invalid_students.append({
                    "user_id": student_info[idx]["user_id"],
                    "nama": student_info[idx]["nama"],
                    "nilai": row.tolist()
                })

                break

    if len(invalid_students) > 0:

        raise ValueError(
            f"Terdapat {len(invalid_students)} siswa "
            f"dengan skor di luar range ILS (-11 s/d +11). "
            f"Contoh: {invalid_students[:3]}"
        )


# =====================================================
# STANDARD SCALING
# =====================================================

def scale_features(X):

    scaler = StandardScaler()

    X_scaled = scaler.fit_transform(X)

    return X_scaled, scaler


# =====================================================
# MAIN PIPELINE
# =====================================================

def preprocess_pipeline(data):

    # =========================
    # VALIDASI FIELD
    # =========================
    validate_features(data)

    # =========================
    # EXTRACT
    # =========================
    X_raw, student_info = extract_features(data)

    # =========================
    # CONVERT NUMERIC
    # =========================
    X_raw = convert_to_numeric(X_raw)

    # =========================
    # VALIDASI MISSING
    # =========================
    validate_missing(X_raw)

    # =========================
    # VALIDASI RANGE
    # =========================
    validate_range(
        X_raw,
        student_info
    )

    # =========================
    # VALIDASI DUPLICATE
    # =========================
    duplicate_count = validate_duplicate(
        X_raw
    )

    # =========================
    # SCALING
    # =========================
    X_scaled, scaler = scale_features(
        X_raw
    )

    # =========================
    # PREPROCESS SUMMARY
    # =========================
    summary = {
        "total_students": len(student_info),
        "total_duplicates": duplicate_count,
        "total_features": len(FSLSM_FEATURES)
    }

    return (
        X_scaled,
        X_raw,
        student_info,
        scaler,
        summary,
    )

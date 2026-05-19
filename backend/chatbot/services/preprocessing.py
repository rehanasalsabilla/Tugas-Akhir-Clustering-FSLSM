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

ILS_MIN = -11
ILS_MAX = 11
MIN_STUDENTS = 10


# =====================================================
# VALIDASI FIELD
# =====================================================

def validate_features(data):

    if len(data) == 0:

        raise ValueError(
            "Dataset siswa kosong"
        )

    if len(data) < MIN_STUDENTS:

        raise ValueError(

            f"Minimal diperlukan "
            f"{MIN_STUDENTS} siswa "
            f"untuk clustering."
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

            "user_id":
                item.user.id,

            "nama": (

                getattr(
                    item.user,
                    "first_name",
                    ""
                )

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

    unique_rows, unique_indices = np.unique(
        X,
        axis=0,
        return_index=True
    )

    duplicate_count = len(X) - len(unique_rows)

    duplicate_indices = list(

        set(range(len(X))) - set(unique_indices)
    )

    return {

        "duplicate_count":
            duplicate_count,

        "duplicate_indices":
            duplicate_indices,

        "duplicate_percentage": (
            round(
                (duplicate_count / len(X)) * 100,
                2
            )
            if len(X) > 0
            else 0
        ) 
    }


# =====================================================
# KONVERSI NUMERIC
# =====================================================

def convert_to_numeric(X):

    try:

        X = X.astype(float)

        if np.isnan(X).any():

            raise ValueError(
                "Terdapat nilai non numerik"
            )

        return X

    except Exception as e:

        raise ValueError(
            f"Gagal konversi numerik: {str(e)}"
        )

# =====================================================
# VALIDASI MISSING / INFINITE
# =====================================================

def validate_missing(X):

    if np.isnan(X).any():

        raise ValueError(
            "Terdapat nilai kosong (NaN)"
        )

    if np.isinf(X).any():

        raise ValueError(
            "Terdapat nilai infinite"
        )


# =====================================================
# VALIDASI DIMENSI
# =====================================================

def validate_dimensions(X):

    if X.shape[1] != len(FSLSM_FEATURES):

        raise ValueError(
            "Jumlah dimensi FSLSM tidak valid"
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

                    "user_id":
                        student_info[idx]["user_id"],

                    "nama":
                        student_info[idx]["nama"],

                    "nilai":
                        row.tolist()
                })

                break

    if len(invalid_students) > 0:

        raise ValueError(

            f"Terdapat "
            f"{len(invalid_students)} siswa "

            f"dengan skor di luar "
            f"range ILS (-11 s/d +11). "

            f"Contoh: {invalid_students[:3]}"
        )


def validate_outlier(X):

    std = np.std(X, axis=0)

    std[std == 0] = 1

    z_scores = np.abs(

        (X - np.mean(X, axis=0))

        / std
    )

    if (z_scores > 5).any():

        print(
            "[WARNING] Extreme outlier detected"
        )
        

def validate_constant_feature(X):

    stds = np.std(X, axis=0)

    if np.any(stds == 0):

        raise ValueError(

            "Terdapat feature "
            "dengan variansi nol"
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

    # =================================================
    # VALIDASI FIELD
    # =================================================

    validate_features(data)

    # =================================================
    # EXTRACT FEATURE
    # =================================================

    X_raw, student_info = extract_features(data)

    # =================================================
    # CONVERT NUMERIC
    # =================================================

    X_raw = convert_to_numeric(X_raw)

    # =================================================
    # VALIDASI DIMENSI
    # =================================================

    validate_dimensions(X_raw)

    # =================================================
    # VALIDASI MISSING
    # =================================================

    validate_missing(X_raw)

    validate_constant_feature(X_raw)

    validate_outlier(X_raw)

    # =================================================
    # VALIDASI RANGE
    # =================================================

    validate_range(
        X_raw,
        student_info
    )

    # =================================================
    # VALIDASI DUPLICATE
    # =================================================

    duplicate_info = validate_duplicate(
        X_raw
    )

    # =================================================
    # SCALING
    # =================================================

    X_scaled, scaler = scale_features(
        X_raw
    )

    # =================================================
    # LOGGING
    # =================================================

    print(

        f"[PREPROCESSING] "

        f"Students={len(student_info)} | "

        f"Features={X_scaled.shape[1]} | "

        f"Shape={X_scaled.shape} | "

        f"Duplicates={duplicate_info['duplicate_count']}"
    )

    # =================================================
    # SUMMARY
    # =================================================

    summary = {

        "total_students":
            len(student_info),

        "total_duplicates":
            duplicate_info["duplicate_count"],

        "duplicate_indices":
            duplicate_info["duplicate_indices"],

        "total_features":
            len(FSLSM_FEATURES),

        "feature_names":
            FSLSM_FEATURES,

        "scaler_mean":
            scaler.mean_.tolist(),

        "scaler_scale":
            scaler.scale_.tolist(),

        "scaler_type":
            "StandardScaler"
    }

    # =================================================
    # RETURN
    # =================================================

    return (

        X_scaled,

        X_raw,

        student_info,

        scaler,

        summary,
    )
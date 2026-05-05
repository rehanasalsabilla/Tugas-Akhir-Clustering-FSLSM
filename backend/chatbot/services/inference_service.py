import numpy as np
from collections import Counter
from sklearn.preprocessing import StandardScaler
import umap
import hdbscan

from ..models import SkorDimensi, HasilClustering
from django.contrib.auth import get_user_model


def jalankan_best_model(session):

    # ======================
    # AMBIL DATA
    # ======================
    data = list(SkorDimensi.objects.all())

    if len(data) < 3:
        return {
            "status": "not_ready",
            "message": "Minimal 3 siswa untuk clustering"
        }

    X = []
    user_ids = []

    for d in data:
        X.append([
            d.active_reflective,
            d.sensing_intuitive,
            d.visual_verbal,
            d.sequential_global
        ])
        user_ids.append(d.user_id)

    X = np.array(X)

    # ======================
    # SCALING
    # ======================
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # ======================
    # UMAP
    # ======================
    umap_model = umap.UMAP(
        n_neighbors=15,
        min_dist=0.1,
        random_state=42
    )

    X_umap = umap_model.fit_transform(X_scaled)

    # ======================
    # HDBSCAN
    # ======================
    model = hdbscan.HDBSCAN(
        min_cluster_size=10,
        min_samples=5
    )

    labels = model.fit_predict(X_umap)

    # ======================
    # SIMPAN KE DB
    # ======================
    HasilClustering.objects.filter(session=session).delete()

    User = get_user_model()
    detail_siswa = []

    for user_id, label in zip(user_ids, labels):

        label_int = int(label)
        kategori = "Noise" if label_int == -1 else f"Cluster {label_int}"

        user_obj = User.objects.get(id=user_id)

        HasilClustering.objects.create(
            session=session,
            user=user_obj,
            algoritma="HDBSCAN",
            label_cluster=label_int
        )

        detail_siswa.append({
            "nama": user_obj.first_name or user_obj.username,
            "cluster": label_int,
            "kategori": kategori
        })

    # ======================
    # KOMPOSISI
    # ======================
    counter = Counter(labels)

    komposisi = []
    for label, jumlah in counter.items():
        label_name = "Noise" if label == -1 else f"Cluster {label}"
        komposisi.append({
            "label": label_name,
            "jumlah": int(jumlah)
        })

    cluster_labels = [k for k in counter.keys() if k != -1]

    return {
        "status": "success",
        "best_algorithm": "HDBSCAN",
        "total_cluster": len(cluster_labels),
        "komposisi_kelas": komposisi,
        "detail_siswa": detail_siswa
    }
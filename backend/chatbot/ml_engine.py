import pandas as pd
from .models import SkorDimensi
from .ml.experiment import run_experiment


def jalankan_komparasi_clustering():

    # ======================
    # 1. AMBIL DATA
    # ======================
    queryset = list(SkorDimensi.objects.all())

    if len(queryset) < 3:
        return {
            "status": "error",
            "message": "Minimal 3 siswa untuk clustering"
        }

    # ======================
    # 2. BENTUK DATAFRAME
    # ======================
    data = [
        [
            s.active_reflective,
            s.sensing_intuitive,
            s.visual_verbal,
            s.sequential_global
        ]
        for s in queryset
    ]

    df = pd.DataFrame(
        data,
        columns=["ActRef", "SenInt", "VisVer", "SeqGlo"]
    )

    # ======================
    # 3. JALANKAN ML
    # ======================
    hasil = run_experiment(df)

    users = [s.user_id for s in queryset]

    best_algo = hasil["best_algorithm"]  # contoh: "KMEANS"
    labels = hasil["labels"][best_algo.lower()]

    # ======================
    # 4. MAPPING USER → CLUSTER
    # ======================
    detail_siswa = []
    cluster_count = {}

    for i, user_id in enumerate(users):
        cluster = int(labels[i])

        # hitung jumlah per cluster
        cluster_count[cluster] = cluster_count.get(cluster, 0) + 1

        detail_siswa.append({
            "user_id": user_id,
            "cluster": cluster,
            "kategori": f"Cluster {cluster}"
        })

    # ======================
    # 5. KOMPOSISI KELAS
    # ======================
    total = len(users)
    komposisi = []

    for cluster, jumlah in cluster_count.items():
        persen = round((jumlah / total) * 100, 2)

        komposisi.append({
            "label": f"Cluster {cluster}",
            "jumlah": jumlah,
            "persen": persen
        })

    # ======================
    # 6. RETURN (SESUAI FRONTEND)
    # ======================
    return {
        "status": "success",

        "kmeans": hasil["kmeans"],
        "fcm": hasil["fcm"],
        "hdbscan": hasil["hdbscan"],

        "best_algorithm": best_algo,

        "detail_siswa": detail_siswa,
        "komposisi_kelas": komposisi,
        "rekomendasi": f"Model terbaik adalah {best_algo}"
    }
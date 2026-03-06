from ..ml_engine import jalankan_komparasi_clustering
from ..models import HasilClustering

def jalankan_analisis():
    hasil = jalankan_komparasi_clustering()

    if "error" in hasil:
        return hasil

    detail = hasil.get("detail_siswa", [])

    for item in detail:
        user_id = item.get("user_id")
        if not user_id:
            continue

        HasilClustering.objects.update_or_create(
            user_id=user_id,
            algoritma="KMEANS",
            defaults={
                "label_cluster": int(item.get("cluster", 0)),
            }
        )

    return hasil
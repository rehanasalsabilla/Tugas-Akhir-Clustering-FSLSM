from ..ml_engine import jalankan_komparasi_clustering
from ..models import HasilClustering

def jalankan_analisis(session):

    hasil = jalankan_komparasi_clustering()

    if hasil.get("status") != "success":
        return hasil

    best_algo = hasil.get("best_algorithm")
    detail = hasil.get("detail_siswa", [])

    for item in detail:
        user_id = item.get("user_id")

        if not user_id:
            continue

        HasilClustering.objects.create(
            session=session,
            user_id=user_id,
            algoritma=best_algo,                 # ✅ hanya best
            label_cluster=item.get("cluster")    # ✅ mapping baru
        )

    session.best_algorithm = best_algo
    session.save()

    return hasil
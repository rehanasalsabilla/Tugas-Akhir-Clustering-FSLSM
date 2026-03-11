from ..ml_engine import jalankan_komparasi_clustering
from ..models import HasilClustering

def jalankan_analisis(session):

    hasil = jalankan_komparasi_clustering()

    if "error" in hasil:
        return hasil

    detail = hasil.get("detail", [])

    for item in detail:
        user_id = item.get("user_id")

        if not user_id:
            continue

        # simpan kmeans
        HasilClustering.objects.create(
            session=session,
            user_id=user_id,
            algoritma="KMEANS",
            label_cluster=item.get("kmeans")
        )

        # simpan fcm
        HasilClustering.objects.create(
            session=session,
            user_id=user_id,
            algoritma="FCM",
            label_cluster=item.get("fcm")
        )

        # simpan hdbscan
        HasilClustering.objects.create(
            session=session,
            user_id=user_id,
            algoritma="HDBSCAN",
            label_cluster=item.get("hdbscan")
        )

    # simpan best algorithm
    session.best_algorithm = hasil.get("best_algorithm")
    session.save()

    return hasil
from django.db import models
from django.conf import settings


# =====================================================
# SESSION ANALISIS CLUSTERING
# =====================================================

class ClusteringSession(models.Model):

    class Meta:

        ordering = ["-created_at"]

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    best_algorithm = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    silhouette_score = models.FloatField(
        null=True,
        blank=True
    )

    dbi_score = models.FloatField(
        null=True,
        blank=True
    )

    chi_score = models.FloatField(
        null=True,
        blank=True
    )

    is_active = models.BooleanField(
        default=True
    )

    def __str__(self):

        return (
            f"Session {self.id} - "
            f"{self.best_algorithm}"
        )


# =====================================================
# SKOR DIMENSI FSLSM
# =====================================================

class SkorDimensi(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="skor"
    )

    active_reflective = models.IntegerField(default=0)

    sensing_intuitive = models.IntegerField(default=0)

    visual_verbal = models.IntegerField(default=0)

    sequential_global = models.IntegerField(default=0)

    tanggal_isi = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return f"{self.user.username}"


# =====================================================
# HASIL CLUSTERING
# =====================================================

class HasilClustering(models.Model):

    class Meta:

        unique_together = (
            "session",
            "user"
        )

        ordering = ["label_cluster"]

    session = models.ForeignKey(
        ClusteringSession,
        on_delete=models.CASCADE,
        related_name="hasil_cluster",
        null=True,
        blank=True
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="hasil_cluster"
    )

    algoritma = models.CharField(
        max_length=50
    )

    label_cluster = models.IntegerField()

    label_gaya_belajar = models.TextField(
        blank=True,
        null=True
    )

    interpretasi = models.TextField(
        null=True,
        blank=True
    )

    rekomendasi = models.TextField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return (
            f"{self.user.username} - "
            f"Cluster {self.label_cluster}"
        )
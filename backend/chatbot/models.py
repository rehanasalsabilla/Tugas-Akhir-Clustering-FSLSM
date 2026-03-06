from django.db import models
from django.conf import settings # Ini cara panggil User yang benar

# HAPUS class Responden (Sudah digantikan oleh User Authentication)

class SkorDimensi(models.Model):
    """
    Menyimpan hasil perhitungan skor FSLSM (-11 s.d +11).
    Relasi: OneToOne ke User (Satu siswa hanya punya satu data skor)
    """
    # GANTI: responden -> user
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='skor')
    
    # Field ini saya ambil DARI KODE KAMU (Sangat Bagus)
    active_reflective = models.IntegerField(default=0)  # Processing
    sensing_intuitive = models.IntegerField(default=0)  # Perception
    visual_verbal = models.IntegerField(default=0)      # Input
    sequential_global = models.IntegerField(default=0)  # Understanding
    
    tanggal_isi = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Skor {self.user.username}"

class HasilClustering(models.Model):
    """Menyimpan hasil label cluster dari algoritma"""
    ALGORITMA_CHOICES = [
        ('KMEANS', 'K-Means++'),
        ('FCM', 'Fuzzy C-Means'),
        ('HDBSCAN', 'UMAP + HDBSCAN'),
    ]

    # GANTI: responden -> user
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='hasil_cluster')
    
    algoritma = models.CharField(max_length=10, choices=ALGORITMA_CHOICES)
    label_cluster = models.IntegerField() 
    waktu_clustering = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.get_algoritma_display()}: Cluster {self.label_cluster}"
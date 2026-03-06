from django.contrib import admin
from .models import SkorDimensi, HasilClustering

# Kita hapus baris Responden karena tabelnya sudah tidak dipakai
# admin.site.register(Responden) <-- HAPUS INI

# Daftarkan model yang masih aktif
@admin.register(SkorDimensi)
class SkorDimensiAdmin(admin.ModelAdmin):
    list_display = ('user', 'active_reflective', 'sensing_intuitive', 'visual_verbal', 'sequential_global', 'tanggal_isi')
    list_filter = ('tanggal_isi',)
    search_fields = ('user__username', 'user__email')

@admin.register(HasilClustering)
class HasilClusteringAdmin(admin.ModelAdmin):
    list_display = ('user', 'algoritma', 'label_cluster', 'waktu_clustering')
    list_filter = ('algoritma', 'label_cluster')
    search_fields = ('user__username',)
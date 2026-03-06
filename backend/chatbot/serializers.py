from rest_framework import serializers
from .models import SkorDimensi, HasilClustering
from django.contrib.auth import get_user_model


User = get_user_model()

# --- 1. SERIALIZER LAMA (PENTING: Jangan Dihapus) ---
# Ini dipakai siswa saat kirim jawaban (SubmitKuesionerAPI)
class SkorDimensiSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkorDimensi
        fields = ['active_reflective', 'sensing_intuitive', 'visual_verbal', 'sequential_global']

# --- 2. SERIALIZER BARU (Untuk Tutor) ---
# Ini dipakai tutor saat melihat tabel (DaftarSkorSiswaView)
class UserDetailSerializer(serializers.ModelSerializer):
    nama = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'nama', 'email']

    def get_nama(self, obj):
        if obj.first_name or obj.last_name:
            return f"{obj.first_name} {obj.last_name}".strip()
        return obj.username

class SkorSiswaSerializer(serializers.ModelSerializer):
    user = UserDetailSerializer(read_only=True) # Menampilkan detail user

    class Meta:
        model = SkorDimensi
        fields = ['id', 'user', 'active_reflective', 'sensing_intuitive', 'visual_verbal', 'sequential_global', 'tanggal_isi']

# --- 3. SERIALIZER BARU (Untuk Hasil Clustering) ---
class HasilClusteringMeSerializer(serializers.ModelSerializer):
    algoritma_display = serializers.CharField(source="get_algoritma_display", read_only=True)

    class Meta:
        model = HasilClustering
        fields = ["algoritma", "algoritma_display", "label_cluster", "waktu_clustering"]
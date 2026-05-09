from rest_framework import serializers

from django.contrib.auth import get_user_model

from .models import (
    SkorDimensi,
    HasilClustering,
    ClusteringSession
)

User = get_user_model()


# =====================================================
# SERIALIZER SKOR DIMENSI
# Dipakai siswa saat submit kuisioner
# =====================================================

class SkorDimensiSerializer(serializers.ModelSerializer):

    class Meta:

        model = SkorDimensi

        fields = [
            'active_reflective',
            'sensing_intuitive',
            'visual_verbal',
            'sequential_global'
        ]


# =====================================================
# DETAIL USER
# =====================================================

class UserDetailSerializer(serializers.ModelSerializer):

    nama = serializers.SerializerMethodField()

    class Meta:

        model = User

        fields = [
            'id',
            'nama',
            'email'
        ]

    def get_nama(self, obj):

        if obj.first_name or obj.last_name:

            return (
                f"{obj.first_name} "
                f"{obj.last_name}"
            ).strip()

        return obj.username


# =====================================================
# SERIALIZER DATA SKOR SISWA
# Dipakai tutor melihat skor FSLSM
# =====================================================

class SkorSiswaSerializer(serializers.ModelSerializer):

    user = UserDetailSerializer(
        read_only=True
    )

    class Meta:

        model = SkorDimensi

        fields = [
            'id',
            'user',
            'active_reflective',
            'sensing_intuitive',
            'visual_verbal',
            'sequential_global',
            'tanggal_isi'
        ]


# =====================================================
# SERIALIZER HASIL CLUSTERING SISWA
# =====================================================

class HasilClusteringSerializer(serializers.ModelSerializer):

    user = UserDetailSerializer(
        read_only=True
    )

    class Meta:

        model = HasilClustering

        fields = [
            'id',
            'user',
            'algoritma',
            'label_cluster',
            'interpretasi',
            'rekomendasi',
            'created_at'
        ]


# =====================================================
# SERIALIZER SESSION CLUSTERING
# =====================================================

class ClusteringSessionSerializer(serializers.ModelSerializer):

    class Meta:

        model = ClusteringSession

        fields = [
            'id',
            'best_algorithm',
            'silhouette_score',
            'dbi_score',
            'chi_score',
            'created_at',
            'is_active'
        ]
from django.contrib import admin

from .models import (
    SkorDimensi,
    HasilClustering,
    ClusteringSession
)


# =====================================================
# SKOR DIMENSI
# =====================================================

@admin.register(SkorDimensi)
class SkorDimensiAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'active_reflective',
        'sensing_intuitive',
        'visual_verbal',
        'sequential_global',
        'tanggal_isi'
    )

    list_filter = (
        'tanggal_isi',
    )

    search_fields = (
        'user__username',
        'user__email'
    )


# =====================================================
# SESSION CLUSTERING
# =====================================================

@admin.register(ClusteringSession)
class ClusteringSessionAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'best_algorithm',
        'silhouette_score',
        'dbi_score',
        'chi_score',
        'created_at'
    )

    list_filter = (
        'best_algorithm',
        'created_at'
    )


# =====================================================
# HASIL CLUSTERING
# =====================================================

@admin.register(HasilClustering)
class HasilClusteringAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'algoritma',
        'label_cluster',
        'created_at'
    )

    list_filter = (
        'algoritma',
        'label_cluster'
    )

    search_fields = (
        'user__username',
    )
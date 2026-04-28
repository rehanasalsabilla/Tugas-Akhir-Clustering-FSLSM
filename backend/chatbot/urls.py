from django.urls import path
from .views import (
    CustomLoginView,
    RegisterUserView,
    SubmitKuesionerAPI,
    DaftarSkorSiswaView,
    JalankanAnalisisView,
    CekHasilSayaAPI,
    CekHasilClusteringSayaAPI,
    ILSQuestionView,
    LatestAnalysisView
)

urlpatterns = [

    # ======================
    # AUTH
    # ======================
    path('auth/login/', CustomLoginView.as_view(), name='api_login'),
    path('auth/register/', RegisterUserView.as_view(), name='api_register'),

    # ======================
    # KUESIONER
    # ======================
    path('questions/', ILSQuestionView.as_view(), name='questions'),
    path('submit/', SubmitKuesionerAPI.as_view(), name='submit-skor'),

    # ======================
    # SISWA (USER)
    # ======================
    path('me/skor/', CekHasilSayaAPI.as_view(), name='me-skor'),
    path('me/hasil-cluster/', CekHasilClusteringSayaAPI.as_view(), name='me-hasil-cluster'),

    # ======================
    # TUTOR (ANALISIS)
    # ======================
    path('list-siswa/', DaftarSkorSiswaView.as_view(), name='list-siswa'),
    path('run-analysis/', JalankanAnalisisView.as_view(), name='run-analysis'),
    path('latest-analysis/', LatestAnalysisView.as_view(), name='latest-analysis'),
]
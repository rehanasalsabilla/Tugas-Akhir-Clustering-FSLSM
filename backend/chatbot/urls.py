from django.urls import path
from .views import (
    CustomLoginView,
    LatestAnalysisView,
    RegisterUserView,
    SubmitKuesionerAPI, 
    DaftarSkorSiswaView, 
    JalankanAnalisisView,
    CekHasilSayaAPI,
    CekHasilClusteringSayaAPI,
    ILSQuestionView
)

urlpatterns = [
    # Ganti path login lama dengan yang Custom
    path('auth/login/', CustomLoginView.as_view(), name='api_login'), 
    path('auth/register/', RegisterUserView.as_view(), name='api_register'),
    path('submit/', SubmitKuesionerAPI.as_view(), name='submit-skor'),
    path('list-siswa/', DaftarSkorSiswaView.as_view(), name='list-siswa'),
    path('run-analysis/', JalankanAnalisisView.as_view(), name='run-analysis'),
    path('me/skor/', CekHasilSayaAPI.as_view(), name='me-skor'),
    path('me/hasil-cluster/', CekHasilClusteringSayaAPI.as_view(), name='me-hasil-cluster'),
    path("questions/", ILSQuestionView.as_view()),
    path("latest-analysis/", LatestAnalysisView.as_view()),
]
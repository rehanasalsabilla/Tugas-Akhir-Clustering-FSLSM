from django.urls import path

from .views import (

    # AUTH
    CustomLoginView,
    RegisterUserView,

    # KUESIONER
    ILSQuestionView,
    SubmitKuesionerAPI,

    # SISWA
    CekHasilSayaAPI,
    CekHasilClusteringSayaAPI,

    # TUTOR
    DaftarSkorSiswaView,
    JalankanAnalisisView,
    LatestAnalysisView,
    RegroupClustersView,

    # ADMIN
    AdminRunAnalysisView
)


urlpatterns = [

    # =================================================
    # AUTH
    # =================================================
    path(
        'auth/login/',
        CustomLoginView.as_view(),
        name='api_login'
    ),

    path(
        'auth/register/',
        RegisterUserView.as_view(),
        name='api_register'
    ),


    # =================================================
    # KUESIONER FSLSM
    # =================================================
    path(
        'questions/',
        ILSQuestionView.as_view(),
        name='questions'
    ),

    path(
        'submit/',
        SubmitKuesionerAPI.as_view(),
        name='submit-skor'
    ),


    # =================================================
    # SISWA
    # =================================================
    path(
        'student/skor/',
        CekHasilSayaAPI.as_view(),
        name='student-skor'
    ),

    path(
        'student/clustering/',
        CekHasilClusteringSayaAPI.as_view(),
        name='student-clustering'
    ),


    # =================================================
    # TUTOR
    # =================================================
    path(
        'tutor/students/',
        DaftarSkorSiswaView.as_view(),
        name='tutor-students'
    ),

    path(
        'tutor/run-analysis/',
        JalankanAnalisisView.as_view(),
        name='tutor-run-analysis'
    ),

    path(
        'tutor/latest-analysis/',
        LatestAnalysisView.as_view(),
        name='tutor-latest-analysis'
    ),

    path(
        'tutor/regroup/',
        RegroupClustersView.as_view(),
        name='tutor-regroup'
    ),

    # =================================================
    # ADMIN
    # =================================================
    path(
        'admin/run-analysis/',
        AdminRunAnalysisView.as_view(),
        name='admin-run-analysis'
    ),
]
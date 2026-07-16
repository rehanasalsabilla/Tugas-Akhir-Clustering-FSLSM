
# from backend.chatbot import models
from rest_framework.views import APIView
from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.db import transaction

from rest_framework.permissions import AllowAny
from collections import Counter
import traceback

# --- TAMBAHAN PENTING UNTUK LOGIN (Supaya bisa kirim Username) ---
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token

from .data.ils_questions import ILS_QUESTIONS
# -----------------------------------------------------------------

from .services.skor_service import simpan_skor
from .services.regrouping_service import run_regrouping
from .models import SkorDimensi, HasilClustering, ClusteringSession
from .serializers import SkorDimensiSerializer, SkorSiswaSerializer
from django.contrib.auth import get_user_model
User = get_user_model() 


from .services.pipeline_service import (
    run_all_algorithms,
    run_selected_algorithm
)

from .services.interpretasi_fslsm import (
    generate_human_label,
    interpretasi_fslsm_single,
    generate_student_interpretation
)

# --- VIEW 0: LOGIN CUSTOM (Supaya Frontend dapat Nama User) ---
class CustomLoginView(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        # 1. Validasi Login (Bawaan Django)
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        
        # 2. Tentukan Role
        role_user = getattr(user, "role", "siswa")

        # 3. LOGIKA PEMBERSIH NAMA (Di sini kita perbaiki) 🧠
        # Prioritas 1: Ambil nama asli jika ada (misal diisi dari Admin)
        nama_tampil = user.first_name
        
        # Prioritas 2: Jika nama asli kosong, ambil username
        if not nama_tampil:
            nama_tampil = user.username
            
        # Prioritas 3: Jika username ternyata berbentuk email, kita potong domainnya
        if '@' in nama_tampil:
            nama_tampil = nama_tampil.split('@')[0]

        # 4. Kirim Data Bersih ke Frontend
        return Response({
            'token': token.key,
            'user_id': user.pk,
            'email': user.email,
            'username': nama_tampil,
            'role': role_user
        })
    
# --- VIEW BARU: REGISTRASI DENGAN NAMA LENGKAP ---
class RegisterUserView(APIView):
    def post(self, request):
        data = request.data

        email_input = data.get('email')
        password = data.get('password')
        role_input = data.get('role', 'siswa')  # ✅ ambil role dari FE
        nama_lengkap = data.get('first_name') or data.get('name', '')  # ✅ terima dua kemungkinan

        if not email_input or not password:
            return Response({"error": "Email dan password wajib diisi."}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(email=email_input).exists():
            return Response({"error": "Email ini sudah terdaftar!"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.create_user(
                username=email_input,
                email=email_input,
                password=password
            )

            user.first_name = nama_lengkap

            # ✅ SET ROLE ke field custom User.role (INI YANG PENTING)
            if role_input not in ['siswa', 'tutor', 'admin']:
                role_input = 'siswa'
            user.role = role_input

            # ✅ is_staff TIDAK dipakai untuk role (biarkan False)
            user.is_staff = False

            user.save()

            return Response({"message": "Registrasi berhasil! Silakan login."}, status=status.HTTP_201_CREATED)

        except Exception as e:
            print("Error Register:", str(e))
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
# --- VIEW 1: UNTUK SISWA SUBMIT JAWABAN (Kode Lama) ---
class SubmitKuesionerAPI(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):

        try:
            skor = simpan_skor(request.user, request.data.get("answers", []))

            return Response({
                "message": "Skor berhasil dihitung",
                "skor": skor
            })

        except ValueError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

# --- VIEW 2: UNTUK SISWA LIHAT HASIL SENDIRI (Kode Lama) ---
class CekHasilSayaAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            skor = SkorDimensi.objects.get(user=request.user)
            serializer = SkorDimensiSerializer(skor)
            return Response(serializer.data)
        except SkorDimensi.DoesNotExist:
            return Response({"message": "Belum mengisi kuesioner"}, status=status.HTTP_404_NOT_FOUND)

# --- VIEW 3: UNTUK TUTOR LIHAT SEMUA DATA (Kode Baru) ---
class DaftarSkorSiswaView(generics.ListAPIView):

    serializer_class = SkorSiswaSerializer

    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        if self.request.user.role not in ["tutor", "admin"]:

            return SkorDimensi.objects.none()

        return (

            SkorDimensi.objects

            .all()

            .order_by('-tanggal_isi')
        )

# --- VIEW 4: TRIGGER ANALISIS ML ---

class JalankanAnalisisView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        try:

            # =========================================
            # VALIDASI ROLE
            # =========================================
            if request.user.role not in ["tutor", "admin"]:

                return Response({
                    "status": "error",
                    "message": "Akses ditolak"
                }, status=403)

            # =========================================
            # VALIDASI MINIMAL DATA
            # =========================================
            total_data = SkorDimensi.objects.count()

            if total_data < 3:

                return Response({
                    "status": "error",
                    "message":
                        "Minimal 3 data siswa diperlukan"
                }, status=400)

            # =========================================
            # JALANKAN PIPELINE ML
            # =========================================
            hasil = run_all_algorithms()

            # =========================================
            # VALIDASI HASIL PIPELINE
            # =========================================
            if hasil.get("status") != "success":

                return Response(
                    hasil,
                    status=400
                )

            # =========================================
            # AMBIL DATA SUMMARY
            # =========================================
            summary = hasil.get("summary", {})

            best_algorithm = summary.get(
                "best_model",
                "Unknown"
            )

            total_siswa = summary.get(
                "total_siswa",
                0
            )

            total_cluster = summary.get(
                "total_cluster",
                0
            )

            # =========================================
            # EVALUATION
            # =========================================
            evaluation = hasil.get(
                "evaluation",
                {}
            )

            silhouette_score = evaluation.get(
                "silhouette"
            )

            dbi_score = evaluation.get(
                "dbi"
            )

            chi_score = evaluation.get(
                "chi"
            )

            # =========================================
            # AMBIL DATA SISWA
            # =========================================
            students = hasil.get(
                "students",
                []
            )

            # =========================================
            # DATABASE TRANSACTION
            # =========================================
            with transaction.atomic():

                # =====================================
                # NONAKTIFKAN SESSION LAMA
                # =====================================
                ClusteringSession.objects.update(
                    is_active=False
                )

                # =====================================
                # BUAT SESSION BARU
                # =====================================
                session = ClusteringSession.objects.create(

                    best_algorithm=best_algorithm,

                    silhouette_score=silhouette_score,

                    dbi_score=dbi_score,

                    chi_score=chi_score,

                    is_active=True
                )

                print(
                    f"[SESSION CREATED] "
                    f"ID={session.id}"
                )

                # =====================================
                # SIMPAN HASIL CLUSTERING
                # =====================================
                for item in students:

                    try:

                        user_obj = User.objects.get(
                            id=item["user_id"]
                        )

                        HasilClustering.objects.create(

                            session=session,

                            user=user_obj,

                            algoritma=best_algorithm,

                            label_cluster=item["cluster"],

                            label_gaya_belajar=item["label"],

                            interpretasi=item[
                                "interpretasi"
                            ],

                            rekomendasi=item[
                                "rekomendasi"
                            ]
                        )

                    except User.DoesNotExist:

                        print(
                            f"User tidak ditemukan: "
                            f"{item['user_id']}"
                        )

                        continue

            # =========================================
            # RESPONSE FINAL UNTUK FE
            # =========================================
            return Response({

                "status": "success",

                "message":
                    "Analisis clustering berhasil",

                "session_id":
                    session.id,

                "summary": {

                    "best_model":
                        best_algorithm,

                    "total_siswa":
                        total_siswa,

                    "total_cluster":
                        total_cluster
                },

                "evaluation": {

                    "silhouette":
                        silhouette_score,

                    "dbi":
                        dbi_score,

                    "chi":
                        chi_score
                },

                "clusters":
                    hasil.get("clusters", []),

                "students":
                    students
            })

        except Exception as e:

            import traceback

            print(traceback.format_exc())

            return Response(
                {
                    "status": "error",
                    "message": str(e)
                },
                status=400
            )
    
# =====================================================
# VIEW: SISWA MELIHAT HASIL CLUSTERING SENDIRI
# =====================================================

class CekHasilClusteringSayaAPI(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        try:

            # =============================================
            # AMBIL SESSION AKTIF TERBARU
            # =============================================
            session = ClusteringSession.objects.filter(
                is_active=True
            ).order_by(
                "-created_at"
            ).first()

            if not session:

                return Response({
                    "status": "empty",
                    "message": "Belum ada analisis clustering"
                }, status=404)

            # =============================================
            # AMBIL HASIL CLUSTER SISWA
            # =============================================
            try:

                hasil_cluster = HasilClustering.objects.get(
                    user=request.user,
                    session=session
                )

            except HasilClustering.DoesNotExist:

                return Response({
                    "status": "empty",
                    "message": "Hasil clustering belum tersedia"
                }, status=404)

            # =============================================
            # AMBIL SKOR FSLSM SISWA
            # =============================================
            try:

                skor = SkorDimensi.objects.get(
                    user=request.user
                )

            except SkorDimensi.DoesNotExist:

                return Response({
                    "status": "empty",
                    "message": "Skor FSLSM belum tersedia"
                }, status=404)

            # =============================================
            # FORMAT SKOR
            # =============================================
            skor_data = {

                "active_reflective":
                    skor.active_reflective,

                "sensing_intuitive":
                    skor.sensing_intuitive,

                "visual_verbal":
                    skor.visual_verbal,

                "sequential_global":
                    skor.sequential_global
            }

            # =============================================
            # RESPONSE FINAL
            # =============================================

            interpretasi_siswa = generate_student_interpretation(
                hasil_cluster.label_gaya_belajar
            )
            return Response({

                "status": "success",

                "best_model":
                    session.best_algorithm,

                "cluster":
                    hasil_cluster.label_cluster,

                "label_gaya_belajar":
                    hasil_cluster.label_gaya_belajar,

                "interpretasi":
                    interpretasi_siswa,

                "rekomendasi":
                    hasil_cluster.rekomendasi,

                "skor":
                    skor_data
            })

        except Exception as e:

            print("\n========== ERROR STUDENT CLUSTER ==========")

            traceback.print_exc()

            print("===========================================\n")

            return Response({

                "status": "error",

                "message": str(e)

            }, status=500)
        
class ILSQuestionView(APIView):
    permission_classes = [AllowAny] 

    def get(self, request):
        return Response(ILS_QUESTIONS)

# =====================================================
# VIEW: DASHBOARD TUTOR (LATEST ANALYSIS)
# =====================================================

class LatestAnalysisView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        try:

            # =============================================
            # VALIDASI ROLE
            # =============================================
            if request.user.role not in ["tutor", "admin"]:

                return Response({
                    "status": "error",
                    "message": "Akses ditolak"
                }, status=403)

            # =============================================
            # AMBIL SESSION AKTIF TERBARU
            # =============================================
            session = ClusteringSession.objects.filter(
                is_active=True
            ).order_by(
                "-created_at"
            ).first()

            if not session:

                return Response({
                    "status": "empty",
                    "message": "Belum ada analisis clustering"
                }, status=404)

            # =============================================
            # AMBIL HASIL CLUSTERING
            # =============================================
            hasil_cluster = HasilClustering.objects.filter(
                session=session
            ).select_related("user")

            if not hasil_cluster.exists():

                return Response({
                    "status": "empty",
                    "message": "Data clustering belum tersedia"
                }, status=404)

            # =============================================
            # DETAIL SISWA
            # =============================================
            detail_siswa = []

            for item in hasil_cluster:

                detail_siswa.append({

                    "user_id":
                        item.user.id,

                    "nama":
                        item.user.first_name
                        or item.user.username,

                    "cluster":
                        item.label_cluster,

                    "interpretasi":
                        item.interpretasi,

                    "rekomendasi":
                        item.rekomendasi
                })

            # =============================================
            # KOMPOSISI CLUSTER
            # =============================================
            counter = Counter([
                h.label_cluster
                for h in hasil_cluster
            ])

            cluster_summary = []

            for cluster_id, total in counter.items():

                sample = hasil_cluster.filter(
                    label_cluster=cluster_id
                ).first()

                cluster_summary.append({

                    "cluster":
                        int(cluster_id),

                    "jumlah_siswa":
                        int(total),

                    "label":
                        sample.label_gaya_belajar
                        if sample else "-",

                    "interpretasi":
                        sample.interpretasi
                        if sample else "-",

                    "rekomendasi":
                        sample.rekomendasi
                        if sample else "-"
                })

            # =============================================
            # RESPONSE FINAL
            # =============================================
            return Response({

                "status": "success",

                "summary": {

                    "session_id":
                        session.id,

                    "best_model":
                        session.best_algorithm,

                    "total_siswa":
                        hasil_cluster.count(),

                    "total_cluster":
                        len(cluster_summary),

                    "created_at":
                        session.created_at
                },

                "evaluation": {

                    "silhouette":
                        session.silhouette_score,

                    "dbi":
                        session.dbi_score,

                    "chi":
                        session.chi_score
                },

                "clusters":
                    cluster_summary,

                "students":
                    detail_siswa
            })

        except Exception as e:

            print("\n========== ERROR LATEST ANALYSIS ==========")

            traceback.print_exc()

            print("===========================================\n")

            return Response({

                "status": "error",

                "message": str(e)

            }, status=500)


# =====================================================
# ADMIN - SIMULASI ALGORITMA
# =====================================================

class AdminRunAnalysisView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        try:

            algorithm = request.data.get(
                "algorithm"
            )

            if not algorithm:

                return Response({

                    "status": "error",

                    "message":
                        "Algoritma wajib dipilih"

                }, status=400)

            if algorithm == "COMPARE":

                result = run_all_algorithms()

            else:

                result = run_selected_algorithm(
                    algorithm
                )

            return Response(result)

        except Exception as e:

            return Response({

                "status": "error",

                "message": str(e)

            }, status=500)
        
# =====================================================
# TUTOR — REGROUPING DINAMIS
# =====================================================

class RegroupClustersView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            if request.user.role not in ["tutor", "admin"]:
                return Response({
                    "status" : "error",
                    "message": "Akses ditolak"
                }, status=403)

            n_clusters = request.data.get("n_clusters")

            if n_clusters is None:
                return Response({
                    "status" : "error",
                    "message": "Parameter 'n_clusters' wajib diisi."
                }, status=400)

            result = run_regrouping(n_clusters)

            if result.get("status") == "success":
                return Response(result, status=200)
            else:
                return Response(result, status=400)

        except Exception as e:
            import traceback
            traceback.print_exc()
            return Response({
                "status" : "error",
                "message": str(e)
            }, status=500)
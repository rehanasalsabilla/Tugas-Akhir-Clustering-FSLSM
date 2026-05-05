from urllib import request

from rest_framework.views import APIView
from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .services.fslsm_scoring import hitung_fslsm
from rest_framework.permissions import AllowAny
from collections import Counter
import traceback

# --- TAMBAHAN PENTING UNTUK LOGIN (Supaya bisa kirim Username) ---
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token

from .data.ils_questions import ILS_QUESTIONS
# -----------------------------------------------------------------

from .services.inference_service import jalankan_best_model
from .services.skor_service import simpan_skor
from .models import SkorDimensi, HasilClustering, ClusteringSession
from .serializers import SkorDimensiSerializer, SkorSiswaSerializer, HasilClusteringMeSerializer
from django.contrib.auth import get_user_model
User = get_user_model() 

from .services.interpretasi_fslsm import interpretasi_fslsm, deskripsi_gaya
from .services.rekomendasi_belajar import generate_rekomendasi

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
    """
    API ini mengambil SEMUA data siswa untuk ditampilkan di Dashboard Tutor.
    """
    queryset = SkorDimensi.objects.all().order_by('-tanggal_isi') # Urutkan dari yang terbaru
    serializer_class = SkorSiswaSerializer
    permission_classes = [IsAuthenticated]

# --- VIEW 4: TRIGGER ANALISIS ML ---
class JalankanAnalisisView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):

        try:
            if request.user.role != "tutor":
                return Response({"error": "Forbidden"}, status=403)

            ClusteringSession.objects.update(is_active=False)
            session = ClusteringSession.objects.create(is_active=True)

            hasil = jalankan_best_model(session)

            if hasil.get("status") == "not_ready":
                return Response(hasil, status=400)

            session.best_algorithm = "HDBSCAN"
            session.save()

            return Response({
                "status": "success",
                "session_id": session.id,
                "best_algorithm": hasil.get("best_algorithm"),
                "total_cluster": hasil.get("total_cluster"),
                "komposisi_kelas": hasil.get("komposisi_kelas"),
                "detail_siswa": hasil.get("detail_siswa", [])
            })

        except Exception as e:
            print("\n========== ERROR BACKEND ==========")
            traceback.print_exc()
            print("===================================\n")

            return Response({
                "error": str(e)
            }, status=500)
    
# --- VIEW 5: UNTUK SISWA LIHAT HASIL CLUSTERING SENDIRI ---
class CekHasilClusteringSayaAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        session = ClusteringSession.objects.filter(is_active=True).first()

        if not session:
            return Response({"message": "Analisis belum tersedia"}, status=404)

        # ambil hasil cluster siswa
        try:
            hasil_cluster = HasilClustering.objects.get(
                user=request.user,
                session=session,
                algoritma=session.best_algorithm
            )
        except HasilClustering.DoesNotExist:
            return Response({"message": "Hasil belum tersedia"}, status=404)

        # ambil skor FSLSM
        try:
            skor = SkorDimensi.objects.get(user=request.user)
        except SkorDimensi.DoesNotExist:
            return Response({"message": "Skor belum tersedia"}, status=404)

        skor_data = {
            "active_reflective": skor.active_reflective,
            "sensing_intuitive": skor.sensing_intuitive,
            "visual_verbal": skor.visual_verbal,
            "sequential_global": skor.sequential_global
        }

        # interpretasi
        gaya = interpretasi_fslsm(skor_data)
        deskripsi = deskripsi_gaya(gaya)
        rekomendasi = generate_rekomendasi(gaya, hasil_cluster.label_cluster)

        return Response({
            "cluster": hasil_cluster.label_cluster,
            "gaya_belajar": gaya,
            "penjelasan": deskripsi,
            "skor": skor_data,
            "rekomendasi": rekomendasi
        })
            
class ILSQuestionView(APIView):
    permission_classes = [AllowAny] 

    def get(self, request):
        return Response(ILS_QUESTIONS)

class LatestAnalysisView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        session = ClusteringSession.objects.filter(is_active=True).order_by('-created_at').first()

        if not session:
            return Response({
                "status": "empty",
                "message": "Belum ada analisis"
            }, status=404)

        hasil_cluster = HasilClustering.objects.filter(
            session=session,
            algoritma=session.best_algorithm
        )

        if not hasil_cluster.exists():
            return Response({
                "status": "empty",
                "message": "Data cluster belum tersedia"
            }, status=404)

        # ======================
        # KOMPOSISI
        # ======================
        labels = [h.label_cluster for h in hasil_cluster]
        counter = Counter(labels)

        komposisi = []
        for k, v in counter.items():
            if k == -1:
                label_name = "Noise"
            else:
                label_name = f"Cluster {k}"

            komposisi.append({
                "label": label_name,
                "jumlah": v
            })

        # ======================
        # TOTAL CLUSTER (tanpa noise)
        # ======================
        cluster_labels = [k for k in counter.keys() if k != -1]

        # ======================
        # DETAIL SISWA
        # ======================
        detail_siswa = []

        for h in hasil_cluster:

            if h.label_cluster == -1:
                kategori = "Noise"
            else:
                kategori = f"Cluster {h.label_cluster}"

            detail_siswa.append({
                "nama": h.user.first_name or h.user.username,
                "cluster": h.label_cluster,
                "kategori": kategori
            })

        return Response({
            "status": "success",
            "session_id": session.id,
            "best_algorithm": session.best_algorithm,
            "total_cluster": len(cluster_labels),
            "komposisi_kelas": komposisi,
            "detail_siswa": detail_siswa
        })
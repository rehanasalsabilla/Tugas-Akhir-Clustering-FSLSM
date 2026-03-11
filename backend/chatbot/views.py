from rest_framework.views import APIView
from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .services.fslsm_scoring import hitung_fslsm
from rest_framework.permissions import AllowAny

# --- TAMBAHAN PENTING UNTUK LOGIN (Supaya bisa kirim Username) ---
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token

from .data.ils_questions import ILS_QUESTIONS
# -----------------------------------------------------------------

from .services.clustering_service import jalankan_analisis
from .services.skor_service import simpan_skor
from .models import SkorDimensi, HasilClustering, ClusteringSession
from .serializers import SkorDimensiSerializer, SkorSiswaSerializer, HasilClusteringMeSerializer
from django.contrib.auth import get_user_model
User = get_user_model() 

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

        if request.user.role != "tutor":
            return Response({"error": "Forbidden"}, status=403)

        # ⭐ MATIKAN semua session lama
        ClusteringSession.objects.update(is_active=False)

        # ⭐ BUAT session baru (INI YANG KURANG)
        session = ClusteringSession.objects.create(
            is_active=True
        )

        hasil = jalankan_analisis(session)

        return Response(hasil)
    
# --- VIEW 5: UNTUK SISWA LIHAT HASIL CLUSTERING SENDIRI ---
class CekHasilClusteringSayaAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        session = ClusteringSession.objects.filter(is_active=True).first()

        if not session:
            return Response(
                {"message": "Analisis belum dijalankan"},
                status=status.HTTP_404_NOT_FOUND
            )

        qs = HasilClustering.objects.filter(
            user=request.user,
            session=session
        )

        if not qs.exists():
            return Response(
                {"message": "Hasil belum tersedia"},
                status=status.HTTP_404_NOT_FOUND
            )

        latest = {}
        for row in qs:
            if row.algoritma not in latest:
                latest[row.algoritma] = row

        serializer = HasilClusteringMeSerializer(latest.values(), many=True)
        return Response(serializer.data)
    
class ILSQuestionView(APIView):
    permission_classes = [AllowAny] 

    def get(self, request):
        return Response(ILS_QUESTIONS)
    
class LatestAnalysisView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        session = ClusteringSession.objects.filter(is_active=True).first()

        if not session:
            return Response({"message": "Belum ada analisis"}, status=404)

        data = HasilClustering.objects.filter(session=session)

        hasil = []

        for row in data:
            hasil.append({
                "user_id": row.user_id,
                "algoritma": row.algoritma,
                "cluster": row.label_cluster
            })

        return Response({
            "session_id": session.id,
            "best_algorithm": session.best_algorithm,
            "jumlah_data": data.count(),
            "detail": hasil
        })
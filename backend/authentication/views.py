from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from .serializers import RegisterSerializer
from rest_framework.permissions import IsAuthenticated
from authentication.models import User

class CheckAuthView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "status": "valid",
            "user": request.user.username,
            "role": request.user.role
        })

class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            return Response({
                "message": "Registrasi berhasil! Silakan login.",
                "saved_role": user.role,
                "saved_email": user.email,
                "saved_first_name": user.first_name
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response(
                {"error": "Email dan password wajib diisi."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # karena kamu menyimpan username = email saat register,
        # authenticate tetap memakai parameter username=email
        try:
            user_obj = User.objects.get(email=email)

            user = authenticate(
                username=user_obj.username,
                password=password
            )

        except User.DoesNotExist:   
            user = None

        if user is not None:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                "message": "Login berhasil",
                "token": token.key,
                "role": user.role,
                "nama": user.first_name or user.email
            }, status=status.HTTP_200_OK)

        return Response({"error": "Email atau password salah!"}, status=status.HTTP_401_UNAUTHORIZED)
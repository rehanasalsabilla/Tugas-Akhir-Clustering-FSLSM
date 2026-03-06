from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    role = serializers.ChoiceField(choices=["siswa", "tutor", "admin"], default="siswa")
    first_name = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ('email', 'password', 'role', 'sekolah', 'first_name')

    def validate_password(self, value):
        if len(value) < 6:
            raise serializers.ValidationError("Password minimal 6 karakter.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email sudah terdaftar.")
        return value

    def create(self, validated_data):
        role = validated_data.get('role', 'siswa')

        user = User.objects.create_user(
            username=validated_data['email'],
            email=validated_data['email'],
            password=validated_data['password'],
            sekolah=validated_data.get('sekolah', ''),
            first_name=validated_data.get('first_name', ''),
        )

        # ✅ Paksa role tersimpan sesuai pilihan register
        user.role = role
        user.save(update_fields=['role'])

        return user
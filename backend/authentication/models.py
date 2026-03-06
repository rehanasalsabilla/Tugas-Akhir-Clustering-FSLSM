from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('siswa', 'Siswa'),
        ('tutor', 'Tutor'),
        ('admin', 'Admin'),
    )
    
    # Kolom ini yang membedakan User kamu dari User biasa
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='siswa')
    sekolah = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"
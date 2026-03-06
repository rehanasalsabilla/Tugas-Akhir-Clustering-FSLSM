from django.urls import path
from .views import RegisterView, LoginView
from .views import CheckAuthView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('check/', CheckAuthView.as_view(), name='check-auth'),
]
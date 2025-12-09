from django.urls import path
from .views import *

urlpatterns = [
    path("", user_registration, name="user_registration"),
    path("user_login/", user_login, name="user_login"),
    path("user_logout/", user_logout, name="user_logout"),
    path("user_otp_gen/", user_otp_gen, name="user_otp_gen"),
    path("user_password_reset/", user_password_reset, name="user_password_reset")
]

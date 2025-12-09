from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from main.views import *
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.models import User
import random
from django.core.mail import send_mail
from datetime import datetime, timedelta
from django.conf import settings
from .models import *
# Create your views here.


def user_registration(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        mobile = request.POST.get('mobile')
        password = request.POST.get("password")
        confirm_password = request.POST.get("con-password")
        print(name, email, mobile, password, confirm_password)
        if password == confirm_password:

            if User.objects.filter(username=email).exists():
                messages.warning(request, "Email exist")
            else:
                user = User.objects.create_user(first_name=name, username=email, password=password)
                user.save()
                user_reg = UserReg.objects.create(user=user, mobile=mobile)
                user_reg.save()
                print("Data Inserted")
                return redirect(reverse('home'))
        else:
            messages.warning(request, "Password mismatch")
    return render(request, "user_registration.html")


def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        # print(user.district)
        if user is not None:
            login(request, user)
            return redirect(reverse('home'))
        else:
            messages.warning(request, "Account not found")
    return render(request, "user_login.html")


def user_otp_gen(request):
    if request.method == "POST":
        email = request.POST.get("email")
        if User.objects.filter(username=email).exists():
            def generate_otp():
                return random.randint(1000, 9999)

            otp = generate_otp()
            send_mail("OTP for Password Reset", f"Your OTP for forgot password verification is {otp}",
                      settings.EMAIL_HOST_USER, [email])
            request.session['otp'] = otp
            request.session['email'] = email
            request.session['time'] = str(datetime.now())
            return redirect(user_password_reset)
        else:
            messages.warning(request, "Account not Found")
    return render(request, "user_otp_gen.html")


def user_password_reset(request):
    otp = request.session.get('otp')
    print(otp)

    email = request.session.get('email')
    send_time = request.session.get('time')
    send_time = datetime.strptime(send_time, "%Y-%m-%d %H:%M:%S.%f")
    current_time = datetime.now()
    duration = current_time - send_time
    print(duration)
    if request.method == "POST":
        otp1 = int(request.POST.get("otp"))
        # print(type(otp1))
        new_password = request.POST.get("password")
        rnew_password = request.POST.get("con-password")
        if new_password == rnew_password:
            if otp == otp1 and duration <= timedelta(minutes=5):
                user = User.objects.get(username=email)
                user.set_password(new_password)
                user.save()
                return redirect(user_login)
            elif otp == otp1 and duration > timedelta(minutes=5):
                messages.warning(request, "Time exceeded !!")
            else:
                messages.warning(request, "Invalid otp")
        else:
            messages.warning(request, "Password Mismatch")
    return render(request, "user_password_reset.html")


def user_logout(request):
    logout(request)
    return redirect(reverse('home'))

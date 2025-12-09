from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.urls import reverse
from django.contrib import messages
import random
from django.core.mail import send_mail
from datetime import datetime, timedelta
from django.conf import settings
from .models import *
from main.models import *
from user.models import *
from doctor.models import *
from main.views import *

# Create your views here.


def lab_reg(request):
    if User.objects.exists():
        messages.warning(request, "Registration is not allowed as a user already exists.")
        return redirect(lab_log)

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        confirm_password = request.POST.get("re_password")
        print(username, password, confirm_password)
        if password == confirm_password:

            if User.objects.filter(username=username).exists():
                messages.warning(request, "Email exist")
            else:
                user = User.objects.create_user(username=username, password=password, is_superuser=1)
                user.save()
                print("Data Inserted")
                return redirect(reverse('home'))
        else:
            messages.warning(request, "Password mismatch")
    return render(request, "lab_reg.html")


def lab_log(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            lab = User.objects.get(username=user)
            if lab.is_superuser is True:
                login(request, user)
                return redirect(lab_dashboard)
        else:
            messages.warning(request, "Account not found")

    return render(request, "lab_log.html")


def lab_otp(request):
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
            return redirect(lab_reset)
        else:
            messages.warning(request, "Account not Found")

    return render(request, "lab_otp.html")


def lab_reset(request):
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
        new_password = request.POST.get("password")
        re_password = request.POST.get("re_password")
        if new_password == re_password:
            if otp == otp1 and duration <= timedelta(minutes=5):
                user = User.objects.get(username=email)
                user.set_password(new_password)
                user.save()
                return redirect(lab_log)
            elif otp == otp1 and duration > timedelta(minutes=5):
                messages.warning(request, "Time exceeded !!")
                return redirect(lab_otp)
            else:
                messages.warning(request, "Invalid otp")
        else:
            messages.warning(request, "Password Mismatch")

    return render(request, "lab_reset.html")


def lab_dashboard(request):
    return render(request, "lab_dashboard.html")


def lab_logout(request):
    logout(request)
    return redirect(reverse('home'))


def user_details(request):
    if not request.user.is_authenticated:
        return redirect('login')

    users = User.objects.filter(is_superuser=False)  # Fetch all non-superusers

    user_data = []
    for user in users:
        mobile = UserReg.objects.filter(user=user).order_by('-id').first()  # Get latest mobile entry
        user_data.append({
            'name': user.first_name,
            'email': user.username,
            'mobile': mobile.mobile if mobile else 'N/A'  # Handle cases with no mobile
        })
        print(user_data)
    return render(request, 'user_details.html', {'users': user_data})


def view_prediction(request):
    images = RetinaImage.objects.exclude(prediction__in=["No DR", "Not an eye scan"]).order_by('-created_at')
    return render(request, "view_prediction.html", {"images": images})


def show_doc_feedbacks(request):
    feedbacks = Feedback.objects.all()
    return render(request, "show_doc_feedbacks.html", {"feedbacks": feedbacks})

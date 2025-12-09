from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth import logout
from django.contrib import messages
from .models import *
from main.models import *
from django.urls import reverse
import random
from django.core.mail import send_mail
from django.conf import settings
from datetime import datetime, timedelta
from main.views import *

# Create your views here.


def doctor_dashboard(request):
    return render(request, "doctor_dashboard.html")


def doctor_registration(request):
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        password = request.POST.get('password')
        re_password = request.POST.get('re_password')
        print(name, email, mobile, password, re_password)

        if DoctorReg.objects.exists():
            messages.error(request, "Registration is closed. A doctor is already registered.")
            return redirect(reverse('home'))

        if password == re_password:
            if DoctorReg.objects.filter(email=email).exists():
                messages.warning(request, "Email exist")

            else:
                password = make_password(password)
                print(password)
                doctor_reg = DoctorReg.objects.create(name=name, email=email, mobile=mobile, password=password)
                doctor_reg.save()
                print("Data Inserted")
                return redirect(reverse('home'))

    return render(request, "doctor_registration.html")


def doctor_login(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        print(email, password)
        doctor = DoctorReg.objects.filter(email=email).first()
        print(doctor)
        if doctor and check_password(password, doctor.password):
            request.session['doctor'] = email
            return redirect(doctor_dashboard)
        else:
            messages.warning(request, "Account not found")

    return render(request, "doctor_login.html")


def doctor_otp_gen(request):
    if request.method == "POST":
        email = request.POST.get("email")
        if DoctorReg.objects.filter(email=email).exists():
            def generate_otp():
                return random.randint(1000, 9999)

            otp = generate_otp()
            send_mail("OTP for Password Reset", f"Your OTP for forgot password verification is {otp}",
                      settings.EMAIL_HOST_USER, [email])
            request.session['otp'] = otp
            request.session['email'] = email
            request.session['time'] = str(datetime.now())
            return redirect(doctor_password_reset)
        else:
            messages.warning(request, "Account not Found")
    return render(request, "doc_otp_gen.html")


def doctor_password_reset(request):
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
        re_new_password = request.POST.get("conf_password")
        if new_password == re_new_password:
            if otp == otp1 and duration <= timedelta(minutes=5):
                doctor = DoctorReg.objects.get(email=email)
                doctor.password = make_password(new_password)
                doctor.save()
                return redirect(doctor_login)
            elif otp == otp1 and duration > timedelta(minutes=5):
                messages.warning(request, "Time exceeded !!")
            else:
                messages.warning(request, "Invalid otp")
        else:
            messages.warning(request, "Password Mismatch")
    return render(request, "doc_password_reset.html")


def doc_signout(request):
    logout(request)
    return redirect(reverse('home'))


def view_patient_record(request):
    images = RetinaImage.objects.exclude(prediction__in=["No DR", "Not an eye scan"]).order_by('-created_at')
    return render(request, "view_patient_record.html", {"images": images})


def send_feedback(request, user_id):
    user = get_object_or_404(User, id=user_id)
    latest_prediction = RetinaImage.objects.filter(user=user).exclude(
        prediction__in=["No DR", "Not an eye scan"]).order_by('-created_at').first()

    if request.method == 'POST':
        feedback_text = request.POST.get('feedback')
        if feedback_text:
            feedback = Feedback.objects.create(user=user, prediction=latest_prediction.prediction,
                                               feedback_text=feedback_text)
            feedback.save()
            # Sending email to user
            send_mail(
                subject="Your Diabetic Retinopathy Prediction Feedback",
                message=f"Hello {user.first_name},\n\nYour prediction result: {latest_prediction.prediction}\n\nFeedback: {feedback_text}\n\nThank you!",
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[user.email],
            )
            messages.success(request, "Feedback sent successfully!")
            return redirect(view_patient_record)
    return render(request, "send_feedback.html", {"user": user, "prediction": latest_prediction})


def show_feedbacks(request):
    feedbacks = Feedback.objects.all()
    return render(request, "show_feedbacks.html", {"feedbacks": feedbacks})


def edit_feedback(request, feedback_id):
    feedback = get_object_or_404(Feedback, id=feedback_id)

    if request.method == 'POST':
        new_feedback_text = request.POST.get('feedback')
        if new_feedback_text:
            feedback.feedback_text = new_feedback_text
            feedback.save()

            # Sending email notification to user
            send_mail(
                subject="Your Diabetic Retinopathy Prediction Feedback Updated",
                message=f"Hello {feedback.user.first_name},\n\nYour feedback has been updated:\n\n{new_feedback_text}\n\nThank you!",
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[feedback.user.email],
            )

            messages.success(request, "Feedback updated successfully!")
            return redirect(view_patient_record)

    return render(request, "edit_feedback.html", {"feedback": feedback})

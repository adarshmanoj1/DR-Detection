from django.urls import path
from .views import *

urlpatterns = [
    path('', doctor_registration, name="doctor_registration"),
    path('doctor_login/', doctor_login, name="doctor_login"),
    path("doctor_logout/", doc_signout, name="doctor_logout"),
    path('doctor_otp_gen/', doctor_otp_gen, name="doctor_otp_gen"),
    path('doctor_password_reset', doctor_password_reset, name="doctor_password_reset"),
    path('doctor_dashboard', doctor_dashboard, name="doctor_dashboard"),
    path('view_patient_record', view_patient_record, name="view_patient_record"),
    path('send_feedback/<int:user_id>/', send_feedback, name="send_feedback"),
    path('edit_feedback/<int:feedback_id>/', edit_feedback, name="edit_feedback"),
    path('show_feedbacks/', show_feedbacks, name="show_feedbacks")
]

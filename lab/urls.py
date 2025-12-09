from django.urls import path
from .views import *

urlpatterns = [
    path('', lab_reg, name="lab_reg"),
    path('lab_log/', lab_log, name="lab_log"),
    path("lab_otp/", lab_otp, name="lab_otp"),
    path('lab_reset/', lab_reset, name="lab_reset"),
    path('lab_dashboard/', lab_dashboard, name="lab_dashboard"),
    path('lab_logout/', lab_logout, name="lab_logout"),
    path('user_details/', user_details, name="user_details"),
    path('view_prediction/', view_prediction, name="view_prediction"),
    path('show_doc_feedbacks/', show_doc_feedbacks, name="show_doc_feedbacks")
]

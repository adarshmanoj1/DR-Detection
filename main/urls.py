from django.urls import path
from .views import *

urlpatterns = [
    path("", home, name="home"),
    path("prediction/", prediction, name="prediction"),
    path("doc_feedback/", doc_feedback, name="doc_feedback")
]

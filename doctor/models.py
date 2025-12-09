from django.db import models
from django.contrib.auth.models import User
# Create your models here.


class DoctorReg(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    mobile = models.CharField(max_length=15)
    password = models.CharField(max_length=50)


class Feedback(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    prediction = models.CharField(max_length=255)
    feedback_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback for {self.user.username} - {self.prediction}"


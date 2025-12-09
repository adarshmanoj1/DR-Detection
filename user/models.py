from django.db import models
from django.contrib.auth.models import User
# Create your models here.


class UserReg(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    mobile = models.CharField(max_length=16)
    feedback_given = models.BooleanField(default=False)

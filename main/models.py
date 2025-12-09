from django.db import models
from django.contrib.auth.models import User
# Create your models here.


class RetinaImage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    image = models.FileField(upload_to='retina_scans/')  # Change this path
    prediction = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

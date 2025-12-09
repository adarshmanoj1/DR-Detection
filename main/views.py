from django.contrib import messages
from django.shortcuts import render

import cv2
from tensorflow import keras
import os
import numpy as np
from .models import *
from doctor.models import *

# Create your views here.

model1 = keras.models.load_model(r'D:\Diabetic Retinopathy\Retinopathy\data\drdd61.h5')
model2 = keras.models.load_model(r'D:\Diabetic Retinopathy\Retinopathy\data\eye_scan_classifier.h5')


def home(request):
    return render(request, "home.html")


def prediction(request):
    if request.method == 'POST':
        # Ensure MEDIA directory exists
        upload_dir = 'media/retina_scans'
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)

        # Delete only previous images of the same user (optional)
        RetinaImage.objects.filter(user=request.user).delete()

        image = request.FILES.get('img')
        if image:
            # Save image to correct path
            retina_image = RetinaImage(user=request.user, image=image)
            retina_image.save()

            # Read and preprocess image
            image_path = retina_image.image.path
            image_arr = cv2.imread(image_path)
            image_resize = cv2.resize(image_arr, (80, 80))
            image_norm = image_resize / 255
            img = np.expand_dims(image_norm, axis=0)

            # Eye scan detection
            is_eye_scan = model2.predict(img)[0][0]
            if is_eye_scan > 0.5:
                dr_class = model1.predict(img)
                a = np.argmax(dr_class)
                label = ['No DR', 'Mild Non-Proliferative DR', 'Moderate Non-Proliferative DR',
                         'Severe Non-Proliferative DR', 'Proliferative DR']
                predicted_label = label[a]
                retina_image.prediction = predicted_label
                retina_image.save()
                messages.success(request, predicted_label)
            else:
                retina_image.prediction = "Not an eye scan"
                retina_image.save()
                messages.warning(request, "Image is NOT an eye scan")

    return render(request, "prediction.html")


def doc_feedback(request):
    feedbacks = Feedback.objects.filter(user=request.user).order_by('-created_at')
    return render(request, "doc_feedback.html", {"feedbacks": feedbacks})

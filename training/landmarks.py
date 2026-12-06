"""Extração da malha facial com o MediaPipe Face Landmarker.

Baixa o modelo face_landmarker.task na primeira execução e, para uma imagem BGR,
devolve as medidas de geometry.describe (ou None sem rosto).
Roda na .venv-mp (Python 3.12, MediaPipe 0.10.21).
"""

import os

import cv2
import mediapipe as mp
import numpy as np
import requests
from mediapipe.tasks.python import BaseOptions, vision

import geometry

MODEL_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "face_landmarker.task")


class FaceAnalyzer:
    def __init__(self):
        if not os.path.exists(MODEL_PATH):
            os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
            r = requests.get(MODEL_URL, timeout=60)
            r.raise_for_status()
            open(MODEL_PATH, "wb").write(r.content)
        options = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=MODEL_PATH, delegate=BaseOptions.Delegate.CPU), num_faces=1)
        self.landmarker = vision.FaceLandmarker.create_from_options(options)

    def analyze(self, bgr):
        h, w = bgr.shape[:2]
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        result = self.landmarker.detect(image)
        if not result.face_landmarks:
            return None
        pts = np.array([[p.x * w, p.y * h] for p in result.face_landmarks[0]])
        return geometry.describe(pts, w, h)

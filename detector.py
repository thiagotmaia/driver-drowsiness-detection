"""Detector de olhos fechados e bocejo com YOLOv8 (Ultralytics).

Carrega o modelo de config.MODEL_PATH e, para cada frame BGR, informa se há olhos
fechados (classe config.CLOSED_CLASS), se há bocejo (config.YAWN_CLASS), as
confianças e o tempo de inferência em ms. Usado por main.py.
"""
import config
from ultralytics import YOLO
import cv2

class EyeDetector:
    def __init__(self):
        self.model = YOLO(config.MODEL_PATH)
        self.closed_conf = 0.0
        self.yawning = False
        self.yawn_conf = 0.0
        self.inference_ms = 0.0

    def detect(self, frame):
        results = self.model(frame, conf=config.CONF_THRESHOLD, verbose=False)

        eye_closed = False
        self.closed_conf = 0.0
        self.yawning = False
        self.yawn_conf = 0.0
        self.inference_ms = results[0].speed["inference"]

        for r in results:
            for box in r.boxes:

                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cls = int(box.cls)
                conf = float(box.conf)

                label = self.model.names[cls].lower()

                is_closed_label = config.CLOSED_CLASS in label

                # COR DO BOX
                color = (0,0,255) if is_closed_label else (0,255,0)

                # DESENHA O QUADRADO
                cv2.rectangle(frame, (x1,y1), (x2,y2), color, 2)

                # TEXTO DO BOX
                text = f"{label} {conf:.2f}"
                cv2.putText(frame, text, (x1, y1-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

                # CONTROLE DE ESTADO
                if is_closed_label:
                    eye_closed = True
                    self.closed_conf = max(self.closed_conf, conf)
                if config.YAWN_CLASS in label:
                    self.yawning = True
                    self.yawn_conf = max(self.yawn_conf, conf)

        return eye_closed
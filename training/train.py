"""Treino do YOLOv8n a partir de yolov8n.pt com o data.yaml do dataset preparado.

Exemplo: python training/train.py --data data/yolo/data.yaml --epochs 100 --device mps
Os pesos e gráficos ficam em <project>/<name>/. --resume continua um treino interrompido.
"""

import argparse
from pathlib import Path

from ultralytics import YOLO

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="data/yolo/data.yaml")
ap.add_argument("--epochs", type=int, default=100)
ap.add_argument("--batch", type=int, default=16)
ap.add_argument("--name", default="drowsiness_v1")
ap.add_argument("--project", default="runs", help="no Colab, aponte para uma pasta do Drive para não perder o treino")
ap.add_argument("--device", default="", help="vazio = automático; no Mac com chip Apple use mps")
ap.add_argument("--resume", default="", help="caminho do last.pt para continuar um treino interrompido")
args = ap.parse_args()

if args.resume:
    YOLO(args.resume).train(resume=True)
    raise SystemExit

# imgsz/batch/epochs conforme TCI (seção 3.2). degrees=5: rotação pequena para não destruir o rótulo de cabeça inclinada.
YOLO("yolov8n.pt").train(
    data=args.data, imgsz=640, batch=args.batch, epochs=args.epochs,
    seed=0, degrees=5, fliplr=0.5, hsv_v=0.4, project=str(Path(args.project).resolve()), name=args.name, plots=True, device=args.device or None,
)

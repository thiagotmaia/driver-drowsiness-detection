"""Mede latência de inferência e FPS do detector em um vídeo.

Rodar na máquina-alvo, num terminal normal, sem outros programas pesados abertos:
    python benchmark.py --video teste.mp4 --frames 300
"""
import argparse
import json
import platform
import time

import cv2
import torch
import ultralytics

from detector import EyeDetector

ap = argparse.ArgumentParser()
ap.add_argument("--video", default="teste.mp4")
ap.add_argument("--frames", type=int, default=300)
ap.add_argument("--warmup", type=int, default=10)
ap.add_argument("--out", default="benchmark.json")
args = ap.parse_args()

det, cap = EyeDetector(), cv2.VideoCapture(args.video)
inferencia, deteccao = [], []
n = 0
while n < args.frames + args.warmup:
    ok, frame = cap.read()
    if not ok:
        break
    t = time.perf_counter()
    det.detect(frame)
    ms = (time.perf_counter() - t) * 1000
    if n >= args.warmup:
        inferencia.append(det.inference_ms)
        deteccao.append(ms)
    n += 1


def resumo(x):
    x = sorted(x)
    return {"media": sum(x) / len(x), "mediana": x[len(x) // 2], "p95": x[max(int(0.95 * len(x)) - 1, 0)], "min": x[0], "max": x[-1]}


if not inferencia:
    raise SystemExit("Nenhum frame medido: confira --video.")
out = {
    "amostras": len(inferencia),
    "inferencia_ms": resumo(inferencia),
    "deteccao_completa_ms": resumo(deteccao),
    "fps_deteccao": 1000 / (sum(deteccao) / len(deteccao)),
    "ambiente": {
        "so": platform.platform(), "cpu": platform.processor() or platform.machine(), "python": platform.python_version(),
        "torch": torch.__version__, "ultralytics": ultralytics.__version__,
        "dispositivo": str(getattr(getattr(det.model, "predictor", None), "device", "?")),
        "mps": torch.backends.mps.is_available(), "cuda": torch.cuda.is_available(),
    },
    "observacao": "FPS considera só detect() (inferência + desenho); não inclui captura da câmera nem cv2.imshow.",
}
json.dump(out, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))

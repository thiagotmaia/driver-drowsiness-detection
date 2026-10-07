"""Avalia o modelo no split de teste: P/R/F1/mAP por classe, matriz de confusão e latência de inferência."""
import argparse
import glob
import json
import statistics
from pathlib import Path

import yaml
from ultralytics import YOLO

ap = argparse.ArgumentParser()
ap.add_argument("--weights", default="runs/drowsiness_v1/weights/best.pt")
ap.add_argument("--data", default="data/yolo/data.yaml")
ap.add_argument("--out", default="runs/avaliacao")
ap.add_argument("--split", default="test", choices=["test", "val"])
args = ap.parse_args()
args.out = str(Path(args.out).resolve())  # caminho relativo faz o Ultralytics criar runs/detect/...

model = YOLO(args.weights)
m = model.val(data=args.data, split=args.split, imgsz=640, plots=True, project=args.out, name=args.split, exist_ok=True)

per_class = {}
for k, ci in enumerate(m.box.ap_class_index):
    p, r = float(m.box.p[k]), float(m.box.r[k])
    per_class[m.names[int(ci)]] = {"precision": p, "recall": r, "f1": 2 * p * r / (p + r + 1e-9), "mAP50": float(m.box.ap50[k])}

cfg = yaml.safe_load(open(args.data))
imgs = sorted(glob.glob(str(Path(args.data).parent / cfg[args.split] / "*.jpg")))[:200]
inf_ms = []
for i, img in enumerate(imgs):  # uma imagem por vez: com stream=True o Ultralytics repete o mesmo tempo em todas
    r = model.predict(img, imgsz=640, verbose=False)[0]
    if i >= 5:  # descarta aquecimento
        inf_ms.append(r.speed["inference"])

out = {
    "geral": {"precision": float(m.box.mp), "recall": float(m.box.mr), "mAP50": float(m.box.map50), "mAP50-95": float(m.box.map)},
    "por_classe": per_class,
    "latencia_inferencia_ms": {
        "amostras": len(inf_ms),
        "media": statistics.mean(inf_ms) if inf_ms else None,
        "p95": sorted(inf_ms)[int(0.95 * len(inf_ms)) - 1] if inf_ms else None,
    },
}
json.dump(out, open(f"{m.save_dir}/metricas.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
print("Matriz de confusão e curvas em:", m.save_dir)

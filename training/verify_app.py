"""Verifica o detector do APP (EyeDetector, mesma confiança do config.py) contra a anotação humana do DMD.

Diferente do evaluate.py (mAP por caixa), mede a decisão que o app usa: "olhos fechados?" e "bocejo?" por frame.
Uso: python training/verify_app.py --root ~/Documents/tcc/dmd --model models/dmd_v2.pt --only gA_5,gZ_37
Atenção: só vale como teste para participantes que não estavam no treino do modelo avaliado.
"""
import argparse
import json
import os
import sys

import cv2

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa: E402
from dmd_labels import load_states  # noqa: E402
from prepare_dmd import find_pairs  # noqa: E402


def taxas(m):
    vp, fp, fn, vn = m["VP"], m["FP"], m["FN"], m["VN"]
    n = vp + fp + fn + vn
    return {**m, "frames": n, "precisao": vp / (vp + fp) if vp + fp else None, "recall": vp / (vp + fn) if vp + fn else None,
            "acuracia": (vp + vn) / n if n else None}


def soma(a, b):
    return {k: a[k] + b[k] for k in a}


ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True)
ap.add_argument("--model", default=config.MODEL_PATH)
ap.add_argument("--only", required=True, help="participantes, ex.: gA_5,gZ_37")
ap.add_argument("--every", type=int, default=3)
ap.add_argument("--out", default="")
args = ap.parse_args()

config.MODEL_PATH = args.model
from detector import EyeDetector  # noqa: E402  (lê config.MODEL_PATH no construtor)

det = EyeDetector()
vazio = {"VP": 0, "FP": 0, "FN": 0, "VN": 0}
res = {}
for subj, face, ann in find_pairs(os.path.expanduser(args.root)):
    if subj not in args.only.split(","):
        continue
    states, cap = load_states(ann), cv2.VideoCapture(face)
    olhos, bocejo = dict(vazio), dict(vazio)
    f = -1
    while True:
        ok, frame = cap.read()
        f += 1
        if not ok or f >= len(states):
            break
        s = states[f]
        if f % args.every or s["occ"] or s["eyes"] is None:  # só frames com olho anotado aberto/fechado, sem oclusão
            continue
        fechado = det.detect(frame)
        real = s["eyes"] == "close"
        olhos["VP" if fechado and real else "FP" if fechado else "FN" if real else "VN"] += 1
        bocejo["VP" if det.yawning and s["yawn"] else "FP" if det.yawning else "FN" if s["yawn"] else "VN"] += 1
    r = res.setdefault(subj, {"olhos_fechados": dict(vazio), "bocejo": dict(vazio)})
    r["olhos_fechados"], r["bocejo"] = soma(r["olhos_fechados"], olhos), soma(r["bocejo"], bocejo)

out = {"modelo": args.model, "confianca": config.CONF_THRESHOLD, "um_frame_a_cada": args.every,
       "por_participante": {p: {k: taxas(v) for k, v in r.items()} for p, r in res.items()}}
total = {"olhos_fechados": dict(vazio), "bocejo": dict(vazio)}
for r in res.values():
    total = {k: soma(total[k], r[k]) for k in total}
out["total"] = {k: taxas(v) for k, v in total.items()}
print(json.dumps(out, indent=1, ensure_ascii=False))
if args.out:
    json.dump(out, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

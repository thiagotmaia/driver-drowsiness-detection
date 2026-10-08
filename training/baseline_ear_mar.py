"""Linha de base geométrica (EAR/MAR com landmarks do MediaPipe) contra a anotação humana do DMD.

Mesmos frames e critério do verify_app.py (1 a cada 3, olho anotado aberto/fechado, sem oclusão), para comparar
com o YOLO. Olho fechado = EAR < limiar; bocejo = MAR > limiar. Limiares calibrados (melhor F1) SÓ na validação
e aplicados sem mudança no teste; também reporta os limiares fixos do prepare_dataset.py. Sem rosto detectado
= "aberto / sem bocejo" (o app também não alerta sem detecção).

    .venv-mp/bin/python training/baseline_ear_mar.py --root ~/Documents/tcc/dmd --val gB_6,gB_9,gE_29 --test gA_5,gZ_37
(.venv-mp = Python 3.12 + MediaPipe 0.10.21; o MediaPipe 1.0.1 da .venv aborta no macOS, ver EXP-001.)
"""
import argparse
import json
import os
import time

import cv2
import numpy as np

from dmd_labels import load_states
from landmarks import FaceAnalyzer
from prepare_dataset import EAR_CLOSED, MAR_YAWN
from prepare_dmd import find_pairs


def extrair(root, subjs, every, cache):
    """Por frame avaliado: (participante, EAR, MAR, olho fechado?, bocejo?). EAR/MAR = None sem rosto. Cacheado em JSON."""
    if os.path.exists(cache):
        return json.load(open(cache))
    fa, linhas, ms = FaceAnalyzer(), [], []
    for subj, face, ann in find_pairs(root):
        if subj not in subjs:
            continue
        states, cap, f = load_states(ann), cv2.VideoCapture(face), -1
        while True:
            ok, frame = cap.read()
            f += 1
            if not ok or f >= len(states):
                break
            s = states[f]
            if f % every or s["occ"] or s["eyes"] is None:
                continue
            t = time.perf_counter()
            d = fa.analyze(frame)
            ms.append((time.perf_counter() - t) * 1000)
            linhas.append([subj, d and d["ear"], d and d["mar"], s["eyes"] == "close", s["yawn"]])
    out = {"frames": linhas, "landmarks_ms_media": float(np.mean(ms)), "landmarks_ms_p95": float(np.percentile(ms, 95))}
    json.dump(out, open(cache, "w"))
    return out


def matriz(pred, real):
    vp = sum(p and r for p, r in zip(pred, real))
    fp = sum(p and not r for p, r in zip(pred, real))
    fn = sum(r and not p for p, r in zip(pred, real))
    vn = len(pred) - vp - fp - fn
    prec = vp / (vp + fp) if vp + fp else None
    rec = vp / (vp + fn) if vp + fn else None
    f1 = 2 * prec * rec / (prec + rec) if prec and rec else 0.0
    return {"VP": vp, "FP": fp, "FN": fn, "VN": vn, "frames": len(pred), "precisao": prec, "recall": rec, "f1": f1,
            "acuracia": (vp + vn) / len(pred) if pred else None}


def decide(linhas, sinal, limiar):
    """sinal 'olhos': EAR < limiar; 'bocejo': MAR > limiar. Devolve (predito, real)."""
    i, j = (1, 3) if sinal == "olhos" else (2, 4)
    pred = [x[i] is not None and (x[i] < limiar if sinal == "olhos" else x[i] > limiar) for x in linhas]
    return pred, [x[j] for x in linhas]


def melhor_limiar(linhas, sinal, grade):
    return max(grade, key=lambda t: matriz(*decide(linhas, sinal, t))["f1"])


ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True)
ap.add_argument("--val", required=True)
ap.add_argument("--test", required=True)
ap.add_argument("--every", type=int, default=3)
ap.add_argument("--cache", default="runs/baseline_ear_mar_frames.json")
ap.add_argument("--out", default="runs/baseline_ear_mar.json")
args = ap.parse_args()

val_s, test_s = args.val.split(","), args.test.split(",")
dados = extrair(os.path.expanduser(args.root), val_s + test_s, args.every, args.cache)
val = [x for x in dados["frames"] if x[0] in val_s]
grades = {"olhos": np.round(np.arange(0.10, 0.351, 0.005), 3).tolist(), "bocejo": np.round(np.arange(0.10, 0.801, 0.01), 3).tolist()}
calibrado = {s: melhor_limiar(val, s, grades[s]) for s in grades}
fixo = {"olhos": EAR_CLOSED, "bocejo": MAR_YAWN}

out = {"criterio": "olho fechado = EAR < limiar; bocejo = MAR > limiar; sem rosto = aberto/sem bocejo",
       "limiar_calibrado_na_validacao": calibrado, "limiar_fixo_prepare_dataset": fixo,
       "landmarks_ms_media": dados["landmarks_ms_media"], "landmarks_ms_p95": dados["landmarks_ms_p95"], "resultados": {}}
for nome, subjs in [("validacao", val_s)] + [(p, [p]) for p in test_s] + [("teste_total", test_s)]:
    linhas = [x for x in dados["frames"] if x[0] in subjs]
    out["resultados"][nome] = {"sem_rosto": sum(x[1] is None for x in linhas), **{
        f"{s}_{k}": matriz(*decide(linhas, s, lim[s])) for s in grades for k, lim in (("calibrado", calibrado), ("fixo", fixo))}}
json.dump(out, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))

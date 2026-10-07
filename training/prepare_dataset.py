"""Gera o dataset YOLO a partir de vídeos listados em um manifest CSV.

Classe do frame = protocolo da gravação (coluna `class` do manifest).
Caixa do frame = landmarks faciais. EAR/MAR/roll só descartam frames ambíguos.
Divisão treino/val/teste por SUJEITO (nunca por frame) dentro de cada fonte.
"""
import argparse
import csv
import json
import os
import random
from collections import Counter

import cv2

CLASSES = ["olhos_abertos", "olhos_fechados", "bocejo", "cabeca_inclinada"]
# MAR_YAWN=0.3: ~2x o p99 do MAR em frames sem bocejo (0,15; DMD, 2 participantes); frames de transição ficam de fora.
ROLL_TILT, MAR_YAWN, EAR_OPEN, EAR_CLOSED = 15.0, 0.3, 0.22, 0.18
SPLITS = ("train", "val", "test")


def split_subjects(subjects, seed=0):
    s = sorted(set(subjects))
    random.Random(seed).shuffle(s)
    n = len(s)
    n_test = max(1, round(n * 0.1)) if n >= 3 else 0
    n_val = max(1, round(n * 0.2)) if n >= 2 else 0
    out = {}
    for i, name in enumerate(s):
        out[name] = "test" if i < n_test else "val" if i < n_test + n_val else "train"
    return out


def split_subjects_weighted(weights, seed=0, ratios=(0.7, 0.2, 0.1)):
    """Atribui cada sujeito (nunca dividido) a treino/val/teste para se aproximar de 70/20/10 em peso (nº de frames)."""
    total = sum(weights.values())
    alvo = dict(zip(SPLITS, (r * total for r in ratios)))
    atual = dict.fromkeys(SPLITS, 0.0)
    ordem = sorted(weights, key=lambda k: (-weights[k], random.Random(f"{seed}{k}").random()))
    out = {}
    for k in ordem:
        sp = max(SPLITS, key=lambda x: alvo[x] - atual[x])  # o conjunto mais "devendo" em relação à meta
        out[k] = sp
        atual[sp] += weights[k]
    return out


def label_frame(cls, d):
    """Retorna (lista de (classe_id, caixa), motivo_de_descarte)."""
    tilted = d["roll"] >= ROLL_TILT
    if cls != "cabeca_inclinada" and tilted:
        return None, "roll_ambiguo"
    eyes = lambda cid: [(cid, d["eye_r"]), (cid, d["eye_l"])]
    if cls == "olhos_abertos":
        return (None, "ear_ambiguo") if d["ear"] < EAR_OPEN else (eyes(0), None)
    if cls == "olhos_fechados":
        return (None, "ear_ambiguo") if d["ear"] > EAR_CLOSED else (eyes(1), None)
    if cls == "bocejo":
        return (None, "boca_fechada") if d["mar"] < MAR_YAWN else ([(2, d["mouth"])], None)
    if cls == "cabeca_inclinada":
        if not tilted:
            return None, "roll_insuficiente"
        return (None, "ear_ambiguo") if d["ear"] < EAR_OPEN else (eyes(0) + [(3, d["face"])], None)
    if cls == "fala":  # só negativos para "bocejo"; imagem sem rótulos
        return [], None
    raise ValueError(f"classe desconhecida no manifest: {cls}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default="data/manifest.csv")
    ap.add_argument("--out", default="data/yolo")
    ap.add_argument("--every", type=int, default=5, help="1 frame a cada N")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    from landmarks import FaceAnalyzer  # import tardio: os testes não precisam do MediaPipe

    rows = list(csv.DictReader(open(args.manifest, encoding="utf-8")))
    by_source = {}
    for r in rows:
        by_source.setdefault(r["source"], set()).add(r["subject"])
    split_of = {(src, sub): sp for src, subs in by_source.items() for sub, sp in split_subjects(subs, args.seed).items()}

    for sp in SPLITS:
        for kind in ("images", "labels"):
            os.makedirs(os.path.join(args.out, sp, kind), exist_ok=True)

    analyzer = FaceAnalyzer()
    boxes, images, dropped = Counter(), Counter(), Counter()
    for r in rows:
        sp = split_of[(r["source"], r["subject"])]
        cap = cv2.VideoCapture(r["video"])
        stem = f'{r["source"]}_{r["subject"]}_{os.path.splitext(os.path.basename(r["video"]))[0]}'
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            i += 1
            if i % args.every:
                continue
            d = analyzer.analyze(frame)
            if d is None:
                dropped[(r["class"], "sem_rosto")] += 1
                continue
            labels, why = label_frame(r["class"], d)
            if labels is None:
                dropped[(r["class"], why)] += 1
                continue
            name = f"{stem}_{i:06d}"
            cv2.imwrite(os.path.join(args.out, sp, "images", name + ".jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
            with open(os.path.join(args.out, sp, "labels", name + ".txt"), "w") as f:
                for cid, (cx, cy, bw, bh) in labels:
                    f.write(f"{cid} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}\n")
                    boxes[(sp, CLASSES[cid])] += 1
            images[(sp, r["class"])] += 1
        cap.release()

    with open(os.path.join(args.out, "data.yaml"), "w") as f:
        f.write(f"train: train/images\nval: val/images\ntest: test/images\nnames:\n")
        f.writelines(f"  {i}: {c}\n" for i, c in enumerate(CLASSES))

    report = {
        "seed": args.seed, "every": args.every,
        "thresholds": {"roll_tilt": ROLL_TILT, "mar_yawn": MAR_YAWN, "ear_open": EAR_OPEN, "ear_closed": EAR_CLOSED},
        "subjects_per_split": dict(Counter(split_of.values())),
        "images_por_split_e_clip": {f"{k[0]}/{k[1]}": v for k, v in sorted(images.items())},
        "caixas_por_split_e_classe": {f"{k[0]}/{k[1]}": v for k, v in sorted(boxes.items())},
        "descartados": {f"{k[0]}/{k[1]}": v for k, v in sorted(dropped.items())},
    }
    json.dump(report, open(os.path.join(args.out, "prepare_report.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(report, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

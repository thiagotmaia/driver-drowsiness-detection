"""Gera frames+rótulos YOLO a partir do DMD (drowsiness, RGB), usando as anotações humanas do dataset.

Classe = anotação do DMD (olho aberto/fechado, bocejo). Caixa = landmarks. Divisão por participante (grupo+pasta).
Uso: python training/prepare_dmd.py --root ~/Documents/tcc/dmd [--dry-run]
"""
import argparse
import glob
import json
import os
import re
from collections import Counter

import cv2

from dmd_labels import load_states, wanted
from prepare_dataset import CLASSES, MAR_YAWN, ROLL_TILT, SPLITS, split_subjects_weighted


def session_tag(face_path):
    """Identifica a sessão (data/hora do nome do arquivo); evita que 2 sessões do mesmo participante se sobrescrevam."""
    return re.sub(r"\W+", "-", os.path.basename(face_path).split("_s5_")[1].split("_rgb")[0])


def find_pairs(root):
    pairs = []
    for face in sorted(glob.glob(os.path.join(root, "g*", "*", "s5", "*_rgb_face.mp4"))):
        ann = face.replace("_rgb_face.mp4", "_rgb_ann_drowsiness.json")
        if os.path.exists(ann):
            parts = face.split(os.sep)
            pairs.append((parts[-4] + "_" + parts[-3], face, ann))
    return pairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", default="data/yolo")
    ap.add_argument("--every", type=int, default=6)
    ap.add_argument("--every-closed", type=int, default=2)
    ap.add_argument("--every-yawn", type=int, default=2)
    ap.add_argument("--every-tilt", type=int, default=2, help="varredura mais densa só para achar frames inclinados (>= ROLL_TILT)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-width", type=int, default=640, help="reduz o frame salvo (treino usa 640 de qualquer forma)")
    ap.add_argument("--only", default="", help="participantes separados por vírgula, ex.: gA_1,gB_6 (conferência rápida)")
    ap.add_argument("--dry-run", action="store_true", help="só conta frames a partir do JSON, sem abrir vídeo")
    args = ap.parse_args()

    pairs = find_pairs(args.root)
    peso = Counter()  # peso de cada participante = frames anotados amostrados (só JSON, sem abrir vídeo)
    for subject, _, ann in pairs:
        st = load_states(ann)
        peso[subject] += sum(wanted(x, f, args.every, args.every_closed, args.every_yawn) for f, x in enumerate(st))
    split_of = split_subjects_weighted(dict(peso), args.seed)  # usa TODOS os participantes, mesmo com --only
    total = sum(peso.values())
    prop = {sp: round(100 * sum(w for k, w in peso.items() if split_of[k] == sp) / total, 1) for sp in SPLITS}
    print("divisão por participante (peso em frames amostrados), % treino/val/teste:", prop)
    if args.only:
        pairs = [p for p in pairs if p[0] in args.only.split(",")]
    print(f"{len(pairs)} vídeo(s) de {len({p[0] for p in pairs})} participante(s); split de todos: {dict(Counter(split_of.values()))}")

    analyzer = None if args.dry_run else __import__("landmarks").FaceAnalyzer()
    if not args.dry_run:
        for sp in SPLITS:
            for kind in ("images", "labels"):
                os.makedirs(os.path.join(args.out, sp, kind), exist_ok=True)

    candidatos, imagens, caixas, dropped, inclinadas = Counter(), Counter(), Counter(), Counter(), Counter()
    for subject, face, ann in pairs:
        states, sp, tag = load_states(ann), split_of[subject], session_tag(face)
        alvo = {f for f, s in enumerate(states) if wanted(s, f, args.every, args.every_closed, args.every_yawn)}
        varredura = {f for f, s in enumerate(states) if not s["occ"] and (s["eyes"] or s["yawn"]) and f % args.every_tilt == 0}
        todo = alvo | varredura  # frames fora de `alvo` só entram se estiverem inclinados
        for f in alvo:
            s = states[f]
            candidatos[(sp, "olhos_" + {"open": "abertos", "close": "fechados"}[s["eyes"]]) if s["eyes"] else (sp, "so_bocejo")] += 1
            candidatos[(sp, "bocejo")] += s["yawn"]
        if args.dry_run:
            continue
        cap = cv2.VideoCapture(face)
        i = 0
        while todo and cap.isOpened():
            ok, frame = cap.read()
            if not ok:
                break
            if i in todo:
                s = states[i]
                d = analyzer.analyze(frame)
                inclinada = d is not None and d["roll"] >= ROLL_TILT
                if i not in alvo and not inclinada:
                    d = None  # frame da varredura densa sem inclinação: ignorar sem contar
                    i += 1
                    continue
                if d is None:
                    dropped["sem_rosto"] += 1
                elif s["yawn"] and d["mar"] < MAR_YAWN:
                    dropped["bocejo_boca_fechada"] += 1
                else:
                    labels = []
                    if s["eyes"]:
                        cid = 0 if s["eyes"] == "open" else 1
                        labels += [(cid, d["eye_r"]), (cid, d["eye_l"])]
                    if s["yawn"]:
                        labels.append((2, d["mouth"]))
                    if inclinada:  # regra geométrica: roll >= ROLL_TILT (declarar no texto)
                        labels.append((3, d["face"]))
                        inclinadas[subject] += 1
                    name = f"dmd_{subject}_{tag}_{i:06d}"
                    if frame.shape[1] > args.max_width:
                        frame = cv2.resize(frame, (args.max_width, round(frame.shape[0] * args.max_width / frame.shape[1])), interpolation=cv2.INTER_AREA)
                    cv2.imwrite(os.path.join(args.out, sp, "images", name + ".jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
                    with open(os.path.join(args.out, sp, "labels", name + ".txt"), "w") as fh:
                        fh.writelines(f"{c} {x:.6f} {y:.6f} {w:.6f} {h:.6f}\n" for c, (x, y, w, h) in labels)
                    imagens[sp] += 1
                    for c, _ in labels:
                        caixas[(sp, CLASSES[c])] += 1
            i += 1
        cap.release()

    if not args.dry_run:
        with open(os.path.join(args.out, "data.yaml"), "w") as fh:
            fh.write("train: train/images\nval: val/images\ntest: test/images\nnames:\n")
            fh.writelines(f"  {i}: {c}\n" for i, c in enumerate(CLASSES))

    rel = {"fonte": "DMD drowsiness (RGB, câmera do rosto)", "every": args.every, "every_closed": args.every_closed,
           "participantes_por_split": dict(Counter(split_of.values())),
           "frames_candidatos_pela_anotacao": {f"{k[0]}/{k[1]}": v for k, v in sorted(candidatos.items())}}
    if not args.dry_run:
        rel.update(imagens_por_split=dict(imagens), caixas={f"{k[0]}/{k[1]}": v for k, v in sorted(caixas.items())}, descartados=dict(dropped),
                   cabeca_inclinada_por_participante=dict(sorted(inclinadas.items())), divisao_pct_treino_val_teste=prop)
        json.dump(rel, open(os.path.join(args.out, "prepare_dmd_report.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(rel, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

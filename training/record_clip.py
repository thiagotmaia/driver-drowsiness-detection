"""Grava um clipe da webcam e registra no manifest. Uso (na raiz do projeto):

    python training/record_clip.py --subject s01 --classe cabeca_inclinada --obs "luz_normal,sem_oculos"
"""
import argparse
import csv
import os
import time

import cv2

TEXTOS = {
    "olhos_abertos": "Olhe para a camera e pisque normalmente",
    "olhos_fechados": "Feche os olhos ~3 s, abra ~1 s, repita",
    "cabeca_inclinada": "Olhos ABERTOS. Orelha ao ombro ~3 s de cada lado, volte ao centro entre eles",
}

ap = argparse.ArgumentParser()
ap.add_argument("--subject", required=True, help="codigo do participante, ex.: s01 (sem nome)")
ap.add_argument("--classe", required=True, choices=list(TEXTOS))
ap.add_argument("--seconds", type=int, default=30)
ap.add_argument("--obs", default="", help="ex.: luz_normal,sem_oculos")
ap.add_argument("--camera", type=int, default=0)
ap.add_argument("--root", default="data/raw/proprio")
ap.add_argument("--manifest", default="data/manifest.csv")
args = ap.parse_args()

cap = cv2.VideoCapture(args.camera)
ok, frame = cap.read()
if not ok:
    raise SystemExit("Nao consegui abrir a webcam (permissao de camera no macOS?).")
h, w = frame.shape[:2]
os.makedirs(os.path.join(args.root, args.subject), exist_ok=True)
tag = args.obs.replace(",", "_") or "base"
path = os.path.join(args.root, args.subject, f"{args.classe}_{tag}.mp4")
out = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), 30, (w, h))


def mostrar(img, linhas, cor=(255, 255, 255)):
    vis = cv2.flip(img, 1)  # espelho só na tela; o arquivo grava sem espelhar
    for i, t in enumerate(linhas):
        cv2.putText(vis, t, (20, 40 + 35 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.8, cor, 2)
    cv2.imshow("Gravacao", vis)
    return cv2.waitKey(1) == 27


t0, abortado = time.time(), False
while time.time() - t0 < 5 and not abortado:  # contagem regressiva
    ok, frame = cap.read()
    abortado = mostrar(frame, [f"Comeca em {5 - int(time.time() - t0)}", TEXTOS[args.classe]], (0, 255, 255))
t0 = time.time()
while time.time() - t0 < args.seconds and not abortado:
    ok, frame = cap.read()
    if not ok:
        break
    out.write(frame)
    abortado = mostrar(frame, [f"GRAVANDO {args.seconds - int(time.time() - t0)} s", TEXTOS[args.classe]], (0, 0, 255))
cap.release(); out.release(); cv2.destroyAllWindows()

if abortado:
    os.remove(path)
    raise SystemExit("Gravacao cancelada (ESC); arquivo removido.")
novo = not os.path.exists(args.manifest)
os.makedirs(os.path.dirname(args.manifest) or ".", exist_ok=True)
with open(args.manifest, "a", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    if novo:
        wr.writerow(["video", "subject", "class", "source", "obs"])
    wr.writerow([path, args.subject, args.classe, "proprio", args.obs])
print("Salvo:", path)

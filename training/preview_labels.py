"""Desenha as caixas dos rótulos sobre imagens aleatórias, para conferir à mão.
Uso: python training/preview_labels.py data/yolo_teste/train [N]   (grava em <pasta>/../preview)
"""
import os
import random
import sys

import cv2

NOMES = ["olhos_abertos", "olhos_fechados", "bocejo", "cabeca_inclinada"]
CORES = [(0, 200, 0), (0, 0, 255), (255, 128, 0), (255, 0, 255)]

pasta, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 24
imgs = sorted(f for f in os.listdir(os.path.join(pasta, "images")) if f.endswith(".jpg"))
random.Random(0).shuffle(imgs)
saida = os.path.join(os.path.dirname(os.path.normpath(pasta)), "preview")
os.makedirs(saida, exist_ok=True)
for nome in imgs[:n]:
    img = cv2.imread(os.path.join(pasta, "images", nome))
    h, w = img.shape[:2]
    for linha in open(os.path.join(pasta, "labels", nome[:-4] + ".txt")):
        c, cx, cy, bw, bh = int(linha.split()[0]), *map(float, linha.split()[1:])
        p1, p2 = (int((cx - bw / 2) * w), int((cy - bh / 2) * h)), (int((cx + bw / 2) * w), int((cy + bh / 2) * h))
        cv2.rectangle(img, p1, p2, CORES[c], 2)
        cv2.putText(img, NOMES[c], (p1[0], max(p1[1] - 6, 12)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, CORES[c], 1)
    cv2.imwrite(os.path.join(saida, nome), img)
print(f"{min(n, len(imgs))} imagens com caixas em {saida}")

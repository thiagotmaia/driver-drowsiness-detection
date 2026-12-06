"""Medidas geométricas da malha facial do MediaPipe (478 pontos).

EAR (abertura dos olhos), MAR (abertura da boca), inclinação da cabeça (roll) e
caixas no formato YOLO. Usado por landmarks.py, prepare_dataset.py e
baseline_ear_mar.py. Testes: python training/test_geometry.py.
"""

import math

import numpy as np

# Índices da malha facial do MediaPipe (478 pontos).
R_EYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 246, 161, 160, 159, 158, 157, 173]
L_EYE = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
R_EAR6 = [33, 160, 158, 133, 153, 144]
L_EAR6 = [362, 385, 387, 263, 373, 380]
MOUTH = [61, 291, 0, 17, 13, 14, 78, 308]
OUTER_EYE_CORNERS = (33, 263)


def ear(p):
    """Eye Aspect Ratio (Soukupová e Čech, 2016); p = 6 pontos [canto, cima, cima, canto, baixo, baixo]."""
    return (np.linalg.norm(p[1] - p[5]) + np.linalg.norm(p[2] - p[4])) / (2 * np.linalg.norm(p[0] - p[3]))


def mar(pts):
    """Mouth Aspect Ratio: abertura interna dos lábios / largura da boca."""
    return np.linalg.norm(pts[13] - pts[14]) / np.linalg.norm(pts[78] - pts[308])


def roll_deg(pts):
    """Inclinação lateral da cabeça: ângulo da linha entre os cantos externos dos olhos (0 = nivelada)."""
    dx, dy = pts[OUTER_EYE_CORNERS[1]] - pts[OUTER_EYE_CORNERS[0]]
    return abs(math.degrees(math.atan2(dy, dx)))


def bbox_yolo(pts, w, h, pad=0.0, min_aspect=0.0):
    """Caixa normalizada (cx, cy, bw, bh) em torno dos pontos; min_aspect garante altura >= min_aspect * largura."""
    x0, y0 = pts.min(axis=0)
    x1, y1 = pts.max(axis=0)
    bw, bh = (x1 - x0) * (1 + 2 * pad), (y1 - y0) * (1 + 2 * pad)
    bh = max(bh, min_aspect * bw)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    x0, x1 = max(cx - bw / 2, 0), min(cx + bw / 2, w)
    y0, y1 = max(cy - bh / 2, 0), min(cy + bh / 2, h)
    return ((x0 + x1) / 2 / w, (y0 + y1) / 2 / h, (x1 - x0) / w, (y1 - y0) / h)


def describe(pts, w, h):
    return {
        "ear": float((ear(pts[R_EAR6]) + ear(pts[L_EAR6])) / 2),
        "mar": float(mar(pts)),
        "roll": float(roll_deg(pts)),
        "eye_r": bbox_yolo(pts[R_EYE], w, h, pad=0.2, min_aspect=0.45),
        "eye_l": bbox_yolo(pts[L_EYE], w, h, pad=0.2, min_aspect=0.45),
        "mouth": bbox_yolo(pts[MOUTH], w, h, pad=0.15),
        "face": bbox_yolo(pts, w, h, pad=0.03),
    }

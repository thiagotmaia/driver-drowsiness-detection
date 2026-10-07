"""Checagem rápida da geometria e da divisão por sujeito: python training/test_geometry.py"""
import numpy as np

import geometry as g
from prepare_dataset import CLASSES, label_frame, split_subjects


def fake_face(eye_open=0.3, mouth_open=0.0, tilt_deg=0.0, w=640, h=480):
    pts = np.zeros((478, 2))
    pts[:] = (w / 2, h / 2)
    t = np.radians(tilt_deg)
    rot = lambda x, y: (w / 2 + x * np.cos(t) - y * np.sin(t), h / 2 + x * np.sin(t) + y * np.cos(t))
    for outer, inner, up1, up2, lo2, lo1, sx in (
        (33, 133, 160, 158, 153, 144, -1), (263, 362, 385, 387, 373, 380, 1),
    ):
        cx = sx * 90
        pts[outer], pts[inner] = rot(cx + sx * 30, -40), rot(cx - sx * 30, -40)
        e = eye_open * 60 / 2
        pts[up1], pts[up2] = rot(cx + sx * 10, -40 - e), rot(cx - sx * 10, -40 - e)
        pts[lo1], pts[lo2] = rot(cx + sx * 10, -40 + e), rot(cx - sx * 10, -40 + e)
    for i in g.R_EYE:
        pts[i] = pts[i] if (pts[i] != (w / 2, h / 2)).any() else pts[33]
    for i in g.L_EYE:
        pts[i] = pts[i] if (pts[i] != (w / 2, h / 2)).any() else pts[263]
    pts[78], pts[308] = rot(-30, 80), rot(30, 80)
    pts[13], pts[14] = rot(0, 80 - mouth_open * 30), rot(0, 80 + mouth_open * 30)
    pts[61], pts[291], pts[0], pts[17] = pts[78], pts[308], pts[13], pts[14]
    return pts


def test_geometry():
    assert g.roll_deg(fake_face()) < 0.5
    assert abs(g.roll_deg(fake_face(tilt_deg=20)) - 20) < 0.5
    assert g.ear(fake_face(eye_open=0.1)[g.R_EAR6]) < g.ear(fake_face(eye_open=0.4)[g.R_EAR6])
    assert g.mar(fake_face(mouth_open=1.0)) > g.mar(fake_face(mouth_open=0.0))
    cx, cy, bw, bh = g.bbox_yolo(np.array([[100.0, 100.0], [140.0, 104.0]]), 640, 480, pad=0.2, min_aspect=0.5)
    assert bh >= 0.5 * bw * 640 / 480 - 1e-9 and 0 <= cx <= 1 and 0 <= cy <= 1


def test_label_rules():
    d = lambda **k: {**g.describe(fake_face(), 640, 480), **k}
    assert label_frame("olhos_abertos", d(ear=0.30))[0] == [(0, d()["eye_r"]), (0, d()["eye_l"])]
    assert label_frame("olhos_abertos", d(ear=0.20))[1] == "ear_ambiguo"
    assert label_frame("olhos_fechados", d(ear=0.10))[0][0][0] == 1
    assert label_frame("olhos_fechados", d(ear=0.25))[1] == "ear_ambiguo"
    assert label_frame("bocejo", d(mar=0.9))[0][0][0] == 2
    assert label_frame("bocejo", d(mar=0.1))[1] == "boca_fechada"
    assert label_frame("olhos_abertos", d(roll=30.0))[1] == "roll_ambiguo"
    assert [c for c, _ in label_frame("cabeca_inclinada", d(roll=30.0, ear=0.3))[0]] == [0, 0, 3]
    assert label_frame("cabeca_inclinada", d(roll=2.0))[1] == "roll_insuficiente"
    assert label_frame("fala", d())[0] == []
    assert len(CLASSES) == 4


def test_split_sem_vazamento():
    subs = [f"s{i:02d}" for i in range(20)]
    sp = split_subjects(subs, seed=0)
    assert sp == split_subjects(subs, seed=0)
    assert sorted(set(sp.values())) == ["test", "train", "val"]
    assert list(sp.values()).count("test") == 2 and list(sp.values()).count("val") == 4
    assert set(split_subjects(["a"]).values()) == {"train"}


if __name__ == "__main__":
    test_geometry()
    test_label_rules()
    test_split_sem_vazamento()
    print("OK: geometria, regras de rótulo e divisão por sujeito")

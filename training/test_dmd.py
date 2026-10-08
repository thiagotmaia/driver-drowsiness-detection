"""python training/test_dmd.py  (roda sem vídeo nem rostos)"""
from dmd_labels import frame_states, wanted


def acao(tipo, *iv):
    return {"type": tipo, "frame_intervals": [{"frame_start": a, "frame_end": b} for a, b in iv]}


ol = {"frame_intervals": [{"frame_start": 0, "frame_end": 19}], "actions": {
    "0": acao("eyes_state/open", (0, 9)), "1": acao("eyes_state/close", (12, 15)),
    "2": acao("eyes_state/closing", (10, 11)),
    "3": acao("blinks/blinking", (10, 17)),                 # a piscada cobre o 'close': NÃO pode descartá-lo
    "4": acao("yawning/Yawning without hand", (5, 7)),
    "5": acao("occlusion/face", (18, 19)),
    "6": acao("yawning/Yawning with hand", (0, 2))}}
s = frame_states(ol)
assert len(s) == 20
assert s[3]["eyes"] == "open" and not s[3]["yawn"]
assert s[6]["eyes"] == "open" and s[6]["yawn"]            # bocejo com olhos abertos: rotula olhos E boca
assert s[10]["eyes"] is None                              # transição (closing) é descartada
assert s[13]["eyes"] == "close"                           # fechado dentro de piscada continua fechado
assert s[18]["occ"]
assert s[1]["eyes"] == "open" and not s[1]["yawn"]        # bocejo COM mão: sem rótulo de boca, olhos mantidos
assert wanted(s[13], 13, every=6, every_closed=2) is False and wanted(s[12], 12, every=6, every_closed=2)
assert wanted(s[6], 6, every=6, every_closed=2) and not wanted(s[3], 3, every=6, every_closed=2)
assert not wanted(s[18], 18, every=6, every_closed=2)     # oclusão
from prepare_dmd import session_tag
a = session_tag("/x/gB/10/s5/gB_10_s5_2019-03-12T10;35;20+01;00_rgb_face.mp4")
b = session_tag("/x/gB/10/s5/gB_10_s5_2019-03-13T14;17;28+01;00_rgb_face.mp4")
assert a != b and a == "2019-03-12T10-35-20-01-00"    # sessões do mesmo participante têm nomes distintos
from prepare_dataset import split_subjects_weighted
w = {f"p{i}": 1000 + 37 * i for i in range(13)}
w.update({"p3": 2100, "p9": 2300})   # participantes com 2 sessões pesam mais
sp = split_subjects_weighted(w)
assert sp == split_subjects_weighted(w) and set(sp) == set(w) and set(sp.values()) == {"train", "val", "test"}
tot = sum(w.values()); pct = {k: sum(v for n, v in w.items() if sp[n] == k) / tot for k in ("train", "val", "test")}
assert abs(pct["train"] - 0.7) < 0.08 and abs(pct["val"] - 0.2) < 0.08 and 0.05 < pct["test"] < 0.16, pct
print("OK: leitura das anotações do DMD e divisão ponderada", {k: round(v, 3) for k, v in pct.items()})

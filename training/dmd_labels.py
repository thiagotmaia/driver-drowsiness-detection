"""Lê as anotações OpenLABEL do DMD (drowsiness) e devolve o estado de cada frame."""
import json


def frame_states(ol):
    """Lista indexada pelo frame: {'eyes': 'open'|'close'|None, 'yawn': bool, 'occ': bool}.

    'yawn' = bocejo SEM mão. Bocejo COM mão é ignorado para a boca: a mão cobre os lábios e os landmarks não
    enxergam a abertura (MAR ~0 nos dados medidos), então não há caixa de boca confiável. Os olhos desses frames valem.

    Piscada (blinks/blinking) é ignorada de propósito: no DMD todo frame 'close' está dentro de uma piscada.
    Transições (opening/closing) ficam com eyes=None e são descartadas.
    """
    n = ol["frame_intervals"][0]["frame_end"] + 1
    states = [{"eyes": None, "yawn": False, "occ": False} for _ in range(n)]
    for a in ol["actions"].values():
        t = a["type"]
        for iv in a["frame_intervals"]:
            for f in range(iv["frame_start"], min(iv["frame_end"], n - 1) + 1):
                if t == "eyes_state/open":
                    states[f]["eyes"] = "open"
                elif t == "eyes_state/close":
                    states[f]["eyes"] = "close"
                elif t.startswith("yawning/") and t.endswith("without hand"):
                    states[f]["yawn"] = True
                elif t.startswith("occlusion"):
                    states[f]["occ"] = True
    return states


def load_states(path):
    return frame_states(json.load(open(path, encoding="utf-8"))["openlabel"])


def wanted(s, f, every, every_closed, every_yawn=2):
    """Amostragem: 1 a cada `every` frames, e mais densa nas classes raras (olhos fechados e bocejo)."""
    if s["occ"] or (s["eyes"] is None and not s["yawn"]):
        return False
    return f % every == 0 or (s["eyes"] == "close" and f % every_closed == 0) or (s["yawn"] and f % every_yawn == 0)

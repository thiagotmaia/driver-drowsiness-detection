"""Resume a latência do alerta (Tabela 3 do TCI) gravada pelo app em config.ALERT_LATENCY_LOG.

1. config.py: ALERT_LATENCY_LOG = "latencia_alerta.jsonl"; rodar `python main.py` com o ESP32 e fechar os olhos várias vezes.
2. python latencia_alerta.py            -> imprime e grava latencia_alerta.json

ms_frame_ate_resposta: captura do frame -> inferência -> lógica -> serial -> firmware aciona LED/buzzer -> resposta volta.
ms_apos_limiar: atraso de amostragem (o limiar de tempo cai entre dois frames). Somar os dois dá o pior caso
do instante teórico do limiar até o acionamento.
"""
import argparse
import json
import statistics

import config


def resumo(xs):
    xs = sorted(xs)
    return {"n": len(xs), "media": statistics.mean(xs), "mediana": statistics.median(xs),
            "p95": xs[max(int(0.95 * len(xs)) - 1, 0)], "min": xs[0], "max": xs[-1]} if xs else {"n": 0}


ap = argparse.ArgumentParser()
ap.add_argument("--log", default=config.ALERT_LATENCY_LOG or "latencia_alerta.jsonl")
ap.add_argument("--out", default="latencia_alerta.json")
args = ap.parse_args()

linhas = [json.loads(x) for x in open(args.log, encoding="utf-8") if x.strip()]
sem_resposta = [x for x in linhas if not x["resposta"]]
ok = [x for x in linhas if x["resposta"]]
out = {
    "trocas_de_estado": len(linhas), "sem_resposta_da_placa": len(sem_resposta),
    "ms_frame_ate_resposta": {"todos": resumo([x["ms_frame_ate_resposta"] for x in ok]),
                              **{f"estado_{e}": resumo([x["ms_frame_ate_resposta"] for x in ok if x["estado"] == e]) for e in "0123"}},
    "ms_serial": resumo([x["ms_serial"] for x in ok]),
    "ms_inferencia": resumo([x["ms_inferencia"] for x in ok if x.get("ms_inferencia") is not None]),
    "ms_apos_limiar": resumo([x["ms_apos_limiar"] for x in ok if x.get("ms_apos_limiar") is not None]),
    "observacao": "Do frame capturado até a resposta do firmware (impressa após acionar LED/buzzer). Não mede o tempo físico do buzzer.",
}
json.dump(out, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))

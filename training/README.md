# Pipeline de treino (YOLOv8n, 4 classes)

Classes (TCI): `olhos_abertos`, `olhos_fechados`, `bocejo`, `cabeca_inclinada`.

## Como os rótulos são gerados (declarar na Metodologia)

- **Classe** = protocolo da gravação (o que a pessoa foi instruída a fazer / o tipo do vídeo). Não é decidida por algoritmo.
- **Caixa** = landmarks faciais do MediaPipe (olhos, boca, rosto).
- EAR, MAR e inclinação (roll) **só descartam frames ambíguos** (transições, boca fechada em vídeo de bocejo etc.). Limiares em `prepare_dataset.py`, **não validados**: ajuste olhando o `prepare_report.json`.
- Divisão 70/20/10 **por sujeito**, dentro de cada fonte (sem vazamento entre treino e teste). Com poucos sujeitos o teste fica minúsculo; confira `subjects_per_split`.
- Limitações conhecidas: em frames de bocejo os olhos ficam sem rótulo; `cabeca_inclinada` = roll ≥ 15° (rotação de 5° no augmentation borra um pouco esse limite); fontes diferentes (câmera, luz) = risco de viés de domínio.

## Fontes de dados

| Fonte | Classes | Acesso |
|---|---|---|
| YawDD | bocejo, fala (negativos) | Aberto, exige conta gratuita da IEEE: https://ieee-dataport.org/open-access/yawdd-yawning-detection-dataset (4,94 GB). Baixe também o `Participants Information` e só mostre frames dos vídeos com "Allow picture to be shared publicly? = Yes" |
| Capturas próprias | olhos abertos/fechados, cabeça inclinada | Termo de consentimento assinado por cada pessoa |
| NTHU-DDD | a definir | Licença assinada pelo coordenador; não redistribuir; só rostos 010 e 021 em publicações |

Nada disso vai para o Git (`data/` e `*.avi` estão no `.gitignore`).

## Protocolo de captura própria

Ver [docs/protocolo_captura.md](../docs/protocolo_captura.md) (roteiro, condições, número de pessoas e script `record_clip.py`).

## Uso

```bash
pip install -r training/requirements.txt
cp training/manifest.example.csv data/manifest.csv    # edite com seus vídeos
python training/test_geometry.py                      # checagem rápida
python training/prepare_dataset.py --every 5          # gera data/yolo + prepare_report.json
python training/train.py                              # 640 px, batch 16, 100 épocas
python training/evaluate.py                           # P/R/F1/mAP, matriz de confusão, latência
```

No Colab (GPU): clonar o repositório, `pip install -r training/requirements.txt`, subir `data/yolo.zip` pelo Drive, descompactar em `data/yolo` e rodar `train.py` e `evaluate.py`. Salve `runs/` no Drive: `results.png`, `confusion_matrix.png`, `F1_curve.png`, `args.yaml` e `metricas.json` são as evidências do treino.

Ao trocar o `best.pt` do app pelo novo, ajuste `CLOSED_CLASS`/`OPEN_CLASS` em `config.py` para `olhos_fechados`/`olhos_abertos`.

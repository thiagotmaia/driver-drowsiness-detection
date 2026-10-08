# Protocolo de captura própria (cabeça inclinada e controles)

O DMD não tem a classe `cabeca_inclinada`; ela vem só destas gravações. Quem grava segue este roteiro.

## Antes de gravar

1. **Autorização assinada** (`docs/termo_consentimento.md`): para integrantes do grupo basta a *versão curta*; para qualquer outra pessoa, o termo completo. Sem autorização, não grava.
2. Cada pessoa recebe um **código** (`s01`, `s02`...). Nada de nome em arquivo ou pasta.
3. Use a **webcam do notebook**, a mesma do protótipo (não celular). Rosto inteiro visível, câmera na altura dos olhos, a 50-70 cm.
4. Feche outros programas que usem a câmera. Os vídeos ficam em `data/raw/proprio/` (fora do Git).

## O que gravar por pessoa

Três clipes por condição. Os dois de controle (abertos e fechados) **são obrigatórios**: sem eles o modelo aprende "webcam de casa = cabeça inclinada" em vez de aprender a inclinação.

| Clipe | Duração | O que fazer |
|---|---|---|
| `olhos_abertos` | 30 s | Olhar para a câmera, piscar normalmente, cabeça reta |
| `olhos_fechados` | 30 s | Fechar os olhos por ~3 s, abrir por ~1 s, repetir. Cabeça reta |
| `cabeca_inclinada` | 40 s | **Cabeça para baixo** (queda da cabeça, como quem cochila): baixar o queixo em direção ao peito por ~3 s, voltar ao centro, e repetir ~10 vezes. Variar a intensidade: leve, média e forte (até uns 45°, sem esconder o rosto da câmera). Pode ser com os olhos abertos ou semicerrados |

**Condições** (repetir os 3 clipes em cada uma):

| Condição | Quem | Código do `--obs` |
|---|---|---|
| Luz normal, sem óculos | todos | `luz_normal,sem_oculos` |
| Luz baixa (só a luz da tela ou uma lâmpada fraca) | todos | `luz_baixa,sem_oculos` |
| Com óculos, luz normal | só quem usa óculos | `luz_normal,com_oculos` |

Isso dá 6 clipes por pessoa (9 com óculos), cerca de 4 minutos de vídeo e ~10 minutos com a preparação.

## Como gravar

Na raiz do projeto, com o ambiente virtual ativo (uma linha por clipe; ele conta 5 s, grava e registra no `data/manifest.csv`):

```bash
python training/record_clip.py --subject s01 --classe cabeca_inclinada --seconds 40 --obs "luz_normal,sem_oculos"
```

Valores de `--classe`: `olhos_abertos`, `olhos_fechados`, `cabeca_inclinada`. ESC cancela e apaga o arquivo.

## Dicas para a inclinação valer

- A classe `cabeca_inclinada` passa a significar **cabeça para baixo (queda para frente)**. **Não** é olhar para o lado nem inclinar a orelha para o ombro.
- Mantenha o rosto voltado para a câmera e os dois olhos visíveis. Não baixe tanto que o rosto saia da imagem ou fique coberto, senão o detector de rosto falha.
- Cabelo e mão não devem cobrir os olhos.
- Não grave com a pessoa rindo ou falando: isso confunde os controles.

## Quantas pessoas

A divisão treino/validação/teste é **por pessoa**, então o que limita a classe `cabeca_inclinada` é o **número de pessoas**, não de minutos.

| Pessoas | O que dá |
|---|---|
| 3 (só o grupo) | Teste de uma pessoa só: o resultado dessa classe é exploratório, e a análise precisa dizer isso |
| 5 | 3 treino, 1 validação, 1 teste: mínimo aceitável |
| 8-10 | 5-7 treino, 2 validação, 1 teste: alvo |

Se der, 8 a 10 pessoas (colegas, família), cada uma com termo assinado.

## Conferir logo na primeira pessoa

Depois de gravar a primeira pessoa, rode a extração e veja `descartados` no relatório. Se quase todos os frames de `cabeca_inclinada` aparecerem como `roll_insuficiente`, a pessoa inclinou pouco (o limite é 15°); regrave com mais amplitude antes de gravar as outras.

```bash
python training/prepare_dataset.py --manifest data/manifest.csv --out data/yolo_proprio
```

# Regras do grupo

Valem para todos que mexem neste repositório. Em caso de dúvida, pergunte antes de commitar.

## 1. Branches e Pull Requests

- A `main` é sempre estável. **Ninguém commita direto nela.**
- Uma branch por tarefa, com prefixo do tipo da mudança: `feat/dashboard`, `fix/serial-port`, `docs/guia-usuario`, `chore/gitignore`.
- Cada pessoa faz o **próprio commit e push**. Antes de abrir o PR, rode o que você mexeu.
- O PR tem um resumo do que mudou e um plano de teste (o que foi testado e o que falta).
- Merge no GitHub com **Squash and merge**, editando a mensagem final para seguir a regra de commits abaixo.
- Depois do merge, apague a branch e atualize a sua: `git checkout main && git pull`.

## 2. Commits semânticos (Conventional Commits)

Formato: `tipo(escopo opcional): descrição`

```text
feat(firmware): add serial listener to ESP32 panel
fix(vision): load model from config path
docs: update user guide installation section
```

| Tipo | Quando usar |
|---|---|
| `feat` | funcionalidade nova |
| `fix` | correção de bug |
| `docs` | só documentação |
| `refactor` | muda a estrutura sem mudar o comportamento |
| `test` | testes |
| `perf` | ganho de desempenho |
| `chore` | tarefas de manutenção (gitignore, dependências, organização de arquivos) |

Regras:

- **Espaço depois dos dois pontos** (`feat: add`, nunca `feat:add`).
- Descrição em inglês, no imperativo, minúscula, sem ponto final, até 72 caracteres.
- Uma mudança lógica por commit. Escopos sugeridos: `vision`, `firmware`, `training`, `api`, `dashboard`, `docs`.
- Para o git recusar mensagens fora do padrão, rode **uma vez** no seu computador:

```bash
git config core.hooksPath .githooks
```

## 3. Dados, licenças e privacidade

- **Nunca** commitar vídeos, frames, datasets ou rostos. `data/`, `datasets/`, `*.avi` e `runs/` já estão no `.gitignore`.
- **NTHU-DDD:** não redistribuir; só os rostos dos sujeitos 010 e 021 podem aparecer em publicações; citar Weng, Lai e Lai (ACCV Workshop, 2016).
- **YawDD:** só mostrar frames dos vídeos marcados "Yes" na planilha de participantes; citar Abtahi et al. (IEEE Dataport, 2020).
- **Capturas próprias:** só com termo de consentimento assinado.
- Nada de senhas, tokens ou chaves no Git. Use `.env` (ignorado) e deixe um `.env.example`.

## 4. Uso de IA (exigido na declaração da qualificação)

- **Registre cada uso** no registro interno do grupo (fora do repositório), no mesmo dia: quem, ferramenta, versão do modelo, o que foi gerado e onde entrou.
- Guarde seus **prompts e as respostas brutas fora do repositório** (podem conter dados pessoais). A banca pode pedir.
- **Não envie rostos, dados pessoais nem arquivos de dataset** a nenhuma ferramenta de IA.
- A IA pode ajudar com código, scripts e organização de dados. **Não** escreve análise de resultados, conclusões, discussão crítica nem referências bibliográficas: isso é autoria humana.
- Tudo que a IA gerar deve ser **revisado e executado** por quem usou. Quem apresentar a parte no vídeo precisa saber explicá-la.
- Toda referência e todo número do texto devem ser conferidos na fonte original.

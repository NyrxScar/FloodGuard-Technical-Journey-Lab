# Fase 7: Nowcasting de inundação urbana com U-RNN

| | |
|---|---|
| **Período** | 20/06–04/07/2026 |
| **Status** | **Executado**: reprodução de inferência em CPU com pesos pré-treinados. Métricas **reproduzidas exatamente** em 2026-12-15. Sem treino próprio nem adaptação ao Brasil |
| **Avaliação** | "Concluída dentro do esperado" (1 pt), com uma trilha de aprendizagem em 10 passos |
| **Autoria** | Estudo, guia de execução e adaptações para CPU: Nyrx. Código, pesos e dataset: Cao et al. ([holmescao/U-RNN](https://github.com/holmescao/U-RNN), MIT) |
| **Entrega** | [`repositorio-entregue/README.md`](repositorio-entregue/README.md) e [`repositorio-entregue/U-RNN/README.md`](repositorio-entregue/U-RNN/README.md) |

## Contexto e problema
O HAND da Fase 6 é estático. O **nowcasting** prevê como a lâmina d'água evolui
nas próximas horas a partir da chuva. É o componente de **perigo dinâmico** da
arquitetura conceitual.

## Objetivos
Estudar o artigo U-RNN (Cao et al., 2025), reproduzir o pipeline oficial e
relacioná-lo ao Americas TechGuard.

## Conceitos e tecnologias
Nowcasting; U-Net com ConvGRU ("U-like"); *Sliding Window-based Pre-warming*
(SWP); UrbanFlood24 Lite (8 m, passos de 10 min, 36 passos = 6 h, 128 × 128);
métricas R², RMSE, MAE e CSI; PyTorch.
Ver [tutorial U-RNN em CPU](../../materiais-educacionais/tutoriais/06-u-rnn-em-cpu.md).

## O que foi realizado
- Estudo técnico: problema, entradas e saídas, arquitetura e SWP.
- Adaptação para um computador Windows **sem GPU**: `configs/lite.yaml` e uma
  linha de `ConvRNN.py`.
- Inferência com os **pesos pré-treinados dos autores** nos 4 eventos de teste,
  com métricas e figuras.
- Guia de execução passo a passo, com 11 etapas.

## Resultados (reexecução independente em 2026-12-15)
| Evento | R² | RMSE (m) | CSI |
|---|---|---|---|
| r100y | 0,9808 | 0,0197 | 0,9418 |
| r300y_p0.6 | 0,9919 | 0,0143 | 0,9465 |
| r200y | 0,9921 | 0,0137 | 0,9579 |
| r300y_p0.8 | 0,9912 | 0,0146 | 0,9587 |
| **Média** | **0,9890** | **0,0156** | **0,9512** |

Evidência: [log da reexecução](evidencias/reexecucao-inferencia-cpu-2026-12-15.txt)
(saída 0, 22,5 s, torch 2.15.0+cpu). Os valores são idênticos aos do README entregue.

## Interpretação (revisão técnica)
- **R² ≠ precisão.** R² = 0,989 significa que o modelo explica cerca de 98,9 % da
  variância da lâmina prevista. Não quer dizer "98,9 % de acerto" ([R1](../../docs/revisao-tecnica.md#r1-r²-interpretado-como-precisão-u-rnn)).
- Os eventos de teste são **sintéticos** e da **mesma localidade** do treino. As
  métricas não dizem nada sobre Blumenau.
- Os passos 0/11/23/35 correspondem a cerca de 10, 120, 240 e 360 min ([R3](../../docs/revisao-tecnica.md#r3-passos-temporais-do-urbanflood24-lite)).
- O README entregue diz que `.cuda()` foi trocado por `.cpu()`, mas a linha 136 de
  `ConvRNN.py` mantém `.cuda()`. Ela não é executada no caminho usado ([R2](../../docs/revisao-tecnica.md#r2-readme--código-cuda--cpu-u-rnn)).

Essas observações foram acrescentadas como **nota no topo** do README entregue. O
texto original foi mantido.

## Dificuldades, limitações e soluções
| Dificuldade ou limitação | Solução ou situação |
|---|---|
| Sem GPU | CPU com pesos prontos. O treino não foi feito nem na entrega original |
| Feedback: "muito dependente da estrutura oficial", sem adaptação ao Brasil, sem camada de alerta | Registrado. A trilha de 10 passos do orientador virou a [espinha da camada educacional](../../materiais-educacionais/README.md#método-a-trilha-de-10-passos) |
| Dataset e checkpoint não versionados | Links de download no README entregue |
| **Não integrado à PoC nem ao MVP** | Aparece apenas no roadmap ([arquitetura](../../docs/arquitetura-geral.md)) |

## Aprendizados
Separar a dificuldade de infraestrutura da dificuldade de programação. Ler
métricas com rigor. Saber que reproduzir é o primeiro passo, e não o resultado final.

## Relação com outras fases
Complementa a Fase 6 (estático × dinâmico). Seria a camada de perigo da Fase 8 e
da PoC em versões futuras.

## Material dos orientadores (local, não versionado)
`material-orientadores/`: enunciado, orientações e feedback, de onde vem a trilha de 10 passos.

## Referências
[Cao et al., 2025](../../docs/referencias.md#artigos-científicos-centrais).

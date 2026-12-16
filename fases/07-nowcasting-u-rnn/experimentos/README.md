# Fase 7: experimentos de treino do U-RNN em CPU (etapa 2026-12)

Esta pasta registra a **retomada do treino** do U-RNN, que nunca tinha sido feita: a entrega
original só reproduziu a **inferência** com os pesos dos autores. Tudo aqui foi executado
neste repositório. Quando um resultado não foi obtido, isso está dito. Treino,
validação, teste e inferência são reportados **separadamente**.

| Arquivo | Para quê |
|---|---|
| [`treino_urnn.py`](treino_urnn.py) | Harness de treino: importa o `main.py` e o `test.py` originais sem reescrever o modelo |
| [`baseline_analogo.py`](baseline_analogo.py) | Linhas de base "evento análogo" e "tudo seco", além da detecção de duplicatas |
| [`curvas_treino.py`](curvas_treino.py) | Curvas de perda de treino e de métricas de validação (PNG) a partir do `history.csv` |
| `resultados/<run>/` | `history.csv`, `ambiente.json`, `config.json`, `status.json`, `eventos_*.txt` (checkpoints `.pth.tar` não versionados) |
| [`resultados/baselines.json`](resultados/baselines.json) | Métricas das linhas de base no teste |
| [`rnn-nivel-blumenau/`](rnn-nivel-blumenau/README.md) | **Experimento separado (2026-12-16):** GRU que prevê o nível do Itajaí-Açu em Blumenau de 1 a 6 h à frente, com dados reais da ANA |

## 1. Hardware e dispositivo

| Item | Valor (medido) |
|---|---|
| CPU | Intel Core i5-13420H, 12 threads lógicas |
| RAM | 15 GiB, com 1–4 GiB livres durante os testes (navegador e outros programas abertos; swap cheia) |
| GPU | **Nenhuma compatível.** Só a iGPU Intel UHD, sem Level Zero/OpenCL ICD. `torch.cuda`, `torch.xpu` e `torch.mps` indisponíveis |
| Software | Python 3.12.3, torch 2.15.0+cpu, numpy 2.5.5, Linux x86_64 |

### Portabilidade CPU/GPU (corrigida no código entregue, marcada com `[2026-12]`)
| Arquivo | Antes | Depois |
|---|---|---|
| `src/lib/model/networks/ConvRNN.py:136` | `torch.zeros(...).cuda()`: quebrava na CPU | `device=inputs.device, dtype=inputs.dtype` |
| `ConvRNN.py:146` | `.cpu()` (adaptação da entrega): quebraria na GPU | `device=htprev.device` |
| `src/lib/model/networks/decoder.py:132` | `zeros_like(...).cuda()` | `zeros_like(...)` |
| `main.py` | estado do otimizador com `v.cuda()`; `pin_memory=True` | `v.to(device)`; `pin_memory=torch.cuda.is_available()` (também em `test.py`) |
| `config.py` + `torch_utils.select_device` | `--device` com padrão `"0"` (GPU 0) | padrão `"auto"`: CUDA se houver, senão CPU |
| `src/lib/utils/exp_record.py` | `import git` no topo (GitPython **não declarado** nos requirements) | import dentro de `git_code()`, que nunca é chamada |

**Teste de regressão:** `test.py` com os pesos dos autores, **sem** `--device` (auto → cpu), em cópia
isolada, deu métricas **idênticas** às de antes (R² 0,9890, RMSE 0,0156 m, CSI 0,9512), em 19 s e com
pico de RSS de 442 MB.

### CPU × GPU
**Não foi possível medir em GPU**: não há GPU compatível no equipamento, e o pedido de não
presumir a GPU foi seguido. O que foi medido é a **escalabilidade na CPU**: uma janela SWP
(seq 9) com forward e backward leva 2,5 s com 1 thread, 1,7 s com 2, 1,7 s com 4 e 2,0 s com 8. Acima de 2
threads não há ganho. O modelo tem 3.041.586 parâmetros, e o treino tem pico de RSS de cerca de 2,5–2,8 GB.
Disputar a CPU com outro processo pesado elevou a época de cerca de 36 s para cerca de 60 s.
**Referência declarada, não medida:** o `configs/lite.yaml` dos autores informa cerca de 3,5 h para 1000 épocas numa RTX 4090, ou seja, ~12,6 s por época, contra os 39,5 s por época medidos aqui em CPU (cerca de 3×). As configurações podem diferir (o lote, por exemplo), então essa razão é só uma ordem de grandeza.
Para medir em GPU (por exemplo, no Colab): `python treino_urnn.py --run gpu-teste --device cuda ...`,
e compare `seg_treino` no `history.csv` e o `ambiente.json`.

## 2. Revisão do pipeline (antes de treinar)
| Ponto | Situação |
|---|---|
| Passo temporal | 10 min; 36 passos = 6 h. A chuva tem 18 passos (3 h), e o restante é preenchido com zeros |
| Normalização | Constantes fixas (`rain_max`, `cumsum_rain_max`, `flood_max`). O DEM é normalizado pelo próprio min/max (estático). **Sem vazamento** de estatísticas do teste |
| Entradas | 9 canais = 3 de chuva recente + 3 de chuva acumulada (`historical_nums=3`) + DEM + impermeabilização + bueiros |
| Divisão no upstream | Só treino (8) e teste (4) em `location1`. O `main.py` avalia **no teste** a cada 50 épocas e escolhe o "melhor" modelo pela **perda de treino da última amostra** |
| Divisão no harness | Validação = `r100y_p0.7_d3h` e `r500y_p0.6_d3h`, retirados do treino (6 eventos de treino). O teste é usado só com `--final-test`. Um assert impede a interseção entre os conjuntos |
| Agendador | `WarmUpCosineAnneal`: lr = 0 na época 1 (o primeiro passo não altera os pesos) |
| Docstring da perda | Descreve um currículo (peso 10× para `cls` antes da época 500) que o código **não aplica**: o peso é sempre 0,1 |

### Defeito no treino original: cabeça cls sem gradiente
No `--modo original` (fiel ao `main.py`), a perda **trava** em 1,137433722615242 a partir da
época 3 (run `02-reduzido-20ep`, interrompido na época 13; `status.json` registra o SIGTERM).
Causa, verificada no código:
1. `ED.forward` descarta o canal `cls` da cabeça e devolve só `reg`.
2. `accumulate_predictions` limiariza o próprio `reg` (0/1) para formar o "cls", que não é diferenciável.
3. A máscara rígida `correction_depth` zera `reg` onde o "cls" é 0. Quando o `reg` cai abaixo do limiar,
   tudo vira zero e nenhum gradiente volta.

**Correção sem tocar no código entregue:** `--modo duas-cabecas` (padrão do harness) usa os dois
canais da cabeça (`reg` e a probabilidade `cls`) na perda original `FocalBCE_and_WMSE`, desliga a máscara
**só durante o treino** e a mantém na avaliação, como na inferência dos autores. Não se sabe se os
autores treinaram com outra versão do código.

## 3. Treino progressivo
| Run | Modo | Épocas | Situação | Tempo | Resultado |
|---|---|---|---|---|---|
| 01, 01b, 03 (fumaça) | original e duas-cabeças | 1–2 | ok (fora do repositório, só para depuração) | 1–4 min | Pipeline e checkpoints funcionam. A 1ª fumaça levou 209 s/evento por carga externa na máquina; refeita: 9–12 s/evento |
| `02-reduzido-20ep` | original | 13/20 | **interrompido** (SIGTERM, perda constante, defeito acima) | 8 min | Melhor RMSE de validação: 0,160 m (≈ "tudo seco") |
| `04-reduzido-duas-cabecas-20ep` | duas-cabeças | 20/20 | concluído | 15,7 min | Tabela abaixo |
| `05-completo-duas-cabecas-200ep` | duas-cabeças | 200/200 | concluído em 2 sessões (pausa por suspensão do computador, retomado com `--resume`) | 130,9 min de treino + 1,5 min de validação | Tabelas no § 4 |

Hiperparâmetros comuns: lr 0,01 → 1e-4 (cosseno), Adam (do `main.py`), `seq_num` 9, clip de
gradiente 1,0, semente 42, 4 threads, `FocalBCE_and_WMSE`, `cls_thred` 0,5. Warm-up: 2 épocas (run 04)
e 10 (run 05).

**Run 04: validação** (2 eventos; perda de treino 0,244 → 0,0112):

| Época | R² | RMSE (m) | CSI |
|---|---|---|---|
| 5 | 0,569 | 0,100 | 0,766 |
| 10 | 0,416 | 0,118 | 0,221 |
| 15 | 0,682 | 0,087 | 0,498 |
| 20 | **0,850** | **0,060** | 0,692 |

**Run 04: teste** (avaliado uma vez, no fim, com `--final-test`): R² 0,8599, RMSE 0,0572 m, MAE 0,0219 m, CSI 0,6996.

![Curvas do run 04](resultados/04-reduzido-duas-cabecas-20ep/curvas.png)

Figura gerada por [`curvas_treino.py`](curvas_treino.py) (`python curvas_treino.py --run <run>`).

## 4. Treino completo (run 05)

### Execução
| Item | Valor |
|---|---|
| Épocas | 200 (warm-up de 10; lr 0,01 → 1e-4, cosseno) |
| Tempo de treino | **130,9 min** de computação (média de 39,5 s por época, entre 31,6 e 102,9 s), mais 1,5 min de validação (20 avaliações) |
| Memória | Pico de RSS de 2.758 MB (cgroup com `MemoryMax=4500M`) |
| Interrupção | Durante a época 167, o computador **entrou em suspensão** por cerca de 13 h. O `history.csv` registra 46.857 s nessa época, que são tempo de relógio e não de computação, por isso a média acima exclui essa época. Ao acordar, o orçamento `--max-minutes 210` estava estourado; o harness gravou o checkpoint e o motivo em `status.json` e parou. Foi **retomado** com `--resume` (mesmos argumentos), com o lr continuando na curva (0,00086 → 0,00082) |
| Melhor checkpoint | Época **180**, escolhido pelo RMSE de **validação** (0,0103 m) |

### Validação (2 eventos; usada para escolher o checkpoint)
| Época | 10 | 20 | 40 | 60 | 100 | 150 | 180 | 200 |
|---|---|---|---|---|---|---|---|---|
| R² | 0,196 | 0,872 | 0,959 | 0,969 | 0,966 | 0,993 | **0,995** | 0,995 |
| RMSE (m) | 0,138 | 0,055 | 0,031 | 0,027 | 0,028 | 0,013 | **0,0103** | 0,0106 |
| CSI | 0,168 | 0,633 | 0,848 | 0,836 | 0,837 | 0,936 | 0,946 | 0,952 |

![Curvas do run 05](resultados/05-completo-duas-cabecas-200ep/curvas.png)

### Teste (4 eventos; avaliado **uma única vez**, depois do treino)
Métricas por evento (R² / RMSE em m / CSI). Arquivos: `resultados/<run>/metricas_finais_teste.json` e
`resultados/pretreinado-autores/avaliacao_checkpoint_externo.json`.

| Modelo | r100y_p0.5 (**duplicata**) | r300y_p0.6 | r200y_p0.5 | r300y_p0.8 | Média (4) | **Média sem a duplicata (3)** |
|---|---|---|---|---|---|---|
| **U-RNN run 05** (este treino, CPU) | 0,9818 / 0,0192 / 0,966 | 0,9978 / 0,0074 / 0,970 | 0,9974 / 0,0078 / 0,959 | 0,9952 / 0,0108 / 0,956 | 0,9931 / 0,0113 / 0,963 | **0,9968 / 0,0087 / 0,962** |
| U-RNN run 04 (20 épocas) | 0,8822 / 0,0488 / 0,765 | 0,8471 / 0,0623 / 0,668 | 0,8599 / 0,0576 / 0,724 | 0,8504 / 0,0603 / 0,642 | 0,8599 / 0,0572 / 0,700 | 0,8525 / 0,0601 / 0,678 |
| U-RNN pesos dos autores | 0,9808 / 0,0197 / 0,942 | 0,9919 / 0,0143 / 0,946 | 0,9921 / 0,0137 / 0,958 | 0,9912 / 0,0146 / 0,959 | 0,9890 / 0,0156 / 0,951 | 0,9917 / 0,0142 / 0,954 |
| Evento análogo | 1,0000 / 0,0000 / 1,000 | 0,9940 / 0,0123 / 0,941 | 0,9754 / 0,0241 / 0,937 | 0,9892 / 0,0162 / 0,974 | 0,9897 / 0,0132 / 0,963 | 0,9862 / 0,0176 / 0,951 |
| Tudo seco | −0,080 / 0,148 / 0 | −0,088 / 0,166 / 0 | −0,088 / 0,160 / 0 | −0,084 / 0,162 / 0 | −0,085 / 0,159 / 0 | −0,087 / 0,163 / 0 |

### Leitura (com as ressalvas)
- **O treino em CPU funcionou.** Nos 3 eventos de teste independentes, o run 05 tem RMSE menor que o
  dos pesos dos autores (0,0087 × 0,0142 m) e que o do "evento análogo" (0,0176 m), em **cada** evento.
- **Não é "decoreba" da duplicata.** No evento duplicado (cuja lâmina é idêntica à de um evento de
  treino), o run 05 vai *pior* do que nos outros. O análogo acerta 100 % ali, justamente por copiar.
- **Mais épocas importam muito:** de 20 para 200 épocas, o RMSE de teste cai de 0,057 para 0,011 m.
- **Ressalvas que impedem dizer "melhor que o artigo":**
  - só 3 eventos independentes, de **uma** localidade, com **uma** semente;
  - o modelo foi treinado e testado só em `location1`. Os pesos dos autores podem ter sido treinados
    com outra divisão ou com mais localidades, então a comparação não é de igual para igual;
  - o checkpoint foi escolhido com 2 eventos de validação (seleção ruidosa);
  - todos os eventos são **simulados**: nada aqui vale para Blumenau.
- **Pesos dos autores na validação** (R² 0,9903, RMSE 0,0151 m): provavelmente não é independente,
  porque esses 2 eventos fazem parte da lista de treino original do dataset.

## Linhas de base e duplicata no dataset
`baseline_analogo.py` aplica a mesma `compute_metrics` a duas linhas de base no **teste**:

| Modelo | R² | RMSE (m) | CSI | Sem a duplicata: R² / RMSE / CSI |
|---|---|---|---|---|
| U-RNN pré-treinado (autores; inferência) | 0,9890 | 0,0156 | 0,9512 | 0,9917 / 0,0142 / 0,9544 |
| Evento análogo (copia o evento de treino com a chuva mais parecida) | 0,9897 | 0,0132 | 0,9629 | 0,9862 / 0,0176 / 0,9505 |
| Tudo seco (prevê 0) | −0,0849 | 0,1592 | 0 | −0,0865 / 0,1630 / 0 |

**Duplicata:** em `location1`, o `flood.npy` do evento de teste `r100y_p0.5_d3h` é **idêntico**
(SHA-256) ao do evento de treino `r100y_p0.6_d3h`. As chuvas totais são quase iguais (190,3 × 190,4 mm),
mas as séries temporais diferem (distância euclidiana de 32,5 mm entre elas), o que sugere um erro de empacotamento do Lite e não dois eventos
fisicamente equivalentes. Em `location2` e `location3`, os arquivos correspondentes são diferentes.

**Leitura:** no Lite, copiar um evento parecido já rende R² de cerca de 0,99. O R² alto do U-RNN
**não** mostra, sozinho, que o modelo generaliza. Sem a duplicata, o U-RNN pré-treinado supera o
análogo (RMSE 0,0142 × 0,0176), o que é uma vantagem real, mas pequena. Os eventos de validação do harness
provavelmente estavam no treino dos pesos dos autores, então a "validação" do pré-treinado não é
independente.

## Interpretação das métricas
**R² não é precisão**: é a fração da variância explicada, sobre todos os pixels e passos.
O RMSE e o MAE estão em metros. O CSI mede a mancha onde a lâmina máxima passa de 0,15 m. Veja o
[tutorial 08](../../../materiais-educacionais/tutoriais/08-u-rnn-do-zero.md#15-métricas-e-como-não-se-enganar-com-elas).

## Limitações
- Eventos **simulados**, de uma localidade. A validação usa 2 eventos (ruidosa), e o teste, 4 (um deles duplicado).
- 200 épocas em CPU, contra as 1000 da configuração Lite dos autores. O run 05 superou os pesos dos autores no teste de `location1`, mas, pelas ressalvas do § 4, isso **não** demonstra um modelo melhor em geral.
- Sem GPU, não há comparação CPU × GPU medida.
- Nada aqui foi adaptado ou validado para Blumenau.

## Como reproduzir
```bash
cd fases/07-nowcasting-u-rnn/experimentos
export WANDB_MODE=disabled            # o main.py importa o wandb
python treino_urnn.py --run meu-run --epochs 20 --eval-every 5 --warm-up 2 --threads 4
python treino_urnn.py --run meu-run --final-test          # só no fim
python baseline_analogo.py
```
Requer o UrbanFlood24 Lite em `../repositorio-entregue/U-RNN/data/urbanflood24_lite` (veja o README
entregue), além de `torch` e das dependências de `code/requirements.txt`. Limitar a memória (opcional, Linux):
`systemd-run --user --scope -p MemoryMax=4500M python treino_urnn.py ...`.

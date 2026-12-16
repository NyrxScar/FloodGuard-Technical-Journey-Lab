# 8. U-RNN do zero: da memória ao treino, à inferência e às métricas

*Nível: intermediário → avançado · Fase de origem: [07](../../fases/07-nowcasting-u-rnn/README.md) · Escrito em 2026-12 · Pré-requisito: [tutorial 06](06-u-rnn-em-cpu.md) (contexto e inferência)*

Este tutorial segue o caminho **fundamentos → prática → exercícios**. Ele parte
de "por que uma rede precisa de memória" e chega a treinar, avaliar e
interpretar o U-RNN real em CPU. Os números citados foram medidos neste
repositório. Onde um resultado não foi obtido, isso está dito.

---

## Parte 1: Fundamentos

### 1.1 O problema em forma de tensor
Uma inundação urbana vira uma **sequência de mapas**:

| Símbolo | Significado | U-RNN Lite |
|---|---|---|
| T | passos de tempo | 36 passos de **10 min** = 6 h |
| H × W | grade espacial | 128 × 128 pixels de 8 m (~1 km²) |
| C | canais de entrada por passo | 9 = 3 de chuva recente + 3 de chuva acumulada + DEM + impermeabilização + bueiros |
| saída | lâmina d'água por pixel e por passo | 36 mapas 128 × 128 (mm no arquivo; m nas métricas) |

No código, um lote tem a forma `(B, T, C, H, W)`. A chuva dos eventos tem
18 passos (3 h). Os 18 passos seguintes são completados com zeros, e a rede
precisa prever a **recessão** da água sem chuva.

### 1.2 Por que memória?
A lâmina no instante *t* depende de **toda** a chuva até *t* e de para onde a
água já escorreu. Há dois jeitos de dar esse histórico a uma rede:

1. **Pela entrada**: passar a chuva acumulada (o U-RNN faz isso).
2. **Pelo estado**: uma rede recorrente guarda um estado oculto `h_t` que resume o passado.

### 1.3 Da GRU à ConvGRU
A GRU atualiza o estado com duas "portas" que vão de 0 a 1:

```
z_t = σ(W_z · [x_t, h_{t-1}])          porta de atualização: quanto trocar
r_t = σ(W_r · [x_t, h_{t-1}])          porta de reset: quanto do passado usar
h̃_t = tanh(W · [x_t, r_t ⊙ h_{t-1}])   candidato
h_t = (1 − z_t) ⊙ h_{t-1} + z_t ⊙ h̃_t
```

Na **ConvGRU**, os produtos `W ·` viram **convoluções**. O estado passa a ser um
mapa `(canais, H, W)`, e cada pixel "lembra" do que aconteceu com ele **e com os
vizinhos**. Esse é o ingrediente certo para água que escorre. Veja a
implementação com cerca de 10 linhas em
[`CelulaConvGRU`](../exemplos/convgru_didatico.py).

### 1.4 U-Net + ConvGRU = U-RNN
- **U-Net**: um codificador reduz a resolução e capta o contexto (a bacia). Um
  decodificador recupera a resolução, e as *skip connections* trazem o detalhe
  (ruas, quadras).
- **U-RNN**: cada estágio da U-Net é uma ConvGRU. São 3 estados no codificador e 3
  no decodificador, carregados de um passo ao seguinte.
- **Cabeça com dois canais**: `reg` (profundidade) e `cls` (probabilidade de
  "alagado"). Na inferência, a profundidade é zerada onde `cls < 0,5`.
- **SWP** (*Sliding Window-based Pre-warming*): o evento é treinado em **janelas**
  de `seq_num` passos (9 no Lite, ou seja, 4 janelas por evento). Assim, a
  retropropagação através do tempo cabe na memória.

### 1.5 Métricas, e como não se enganar com elas
As métricas vêm de `compute_metrics` em `code/test.py`, calculadas sobre todos os
pixels e passos de um evento e depois tiradas como média entre os eventos.

| Métrica | Fórmula (ideia) | Ótimo | Como ler |
|---|---|---|---|
| **R²** | 1 − Σ(erro²) / Σ(alvo − média)² | 1 | Fração da **variância** explicada. **Não é "% de acerto"**. Pode ser negativo, quando o modelo é pior que prever a média |
| **RMSE** | √média(erro²) | 0 | Erro típico em **metros**. Pune mais os erros grandes |
| **MAE** | média\|erro\| | 0 | Erro médio em metros, menos sensível a picos |
| **CSI** | TP / (TP + FP + FN) | 1 | Acerto da **mancha** onde a lâmina máxima passa de **0,15 m**. Ignora os pixels secos que o modelo acertou (TN) |
| PeakR² | R² só no passo de maior lâmina média | 1 | O modelo acerta o mapa **no pior momento** do evento? |

Três armadilhas medidas neste repositório:
1. **Muitos pixels secos inflam o R².** No experimento didático, um modelo teve
   R² ≈ 0,5 e CSI = 0: acertava a média e errava toda a mancha relevante.
2. **"Tudo seco" é a linha de base mínima.** No teste do U-RNN, ela tem R² ≈ −0,08 e
   RMSE de 0,16 m. Qualquer modelo útil precisa estar bem acima disso.
3. **"Evento análogo" é uma linha de base exigente.** Copiar a lâmina do evento de treino com a
   chuva mais parecida dá R² 0,9897 no teste, **igual** ao do U-RNN pré-treinado
   (0,9890). Os eventos do Lite são muito parecidos entre si, e um deles se
   repete entre treino e teste ([detalhes](../../fases/07-nowcasting-u-rnn/experimentos/README.md#linhas-de-base-e-duplicata-no-dataset)).

### 1.6 Treino × validação × teste
| Conjunto | Para quê | Pode influenciar decisões? |
|---|---|---|
| Treino | ajustar os pesos | sim |
| Validação | escolher a época, o lr, a arquitetura | sim |
| Teste | estimar o desempenho **uma vez**, no fim | **não** |

O script original do U-RNN avalia **no teste** a cada 50 épocas e escolhe o
"melhor" modelo pela perda de treino. O harness deste repositório separa 2
eventos de treino para validação e só toca no teste com `--final-test`.

---

## Parte 2: Prática

### 2.1 Laboratório de brinquedo: a memória ajuda? (~5 min de CPU)
```bash
cd materiais-educacionais/exemplos
python convgru_didatico.py --sementes 1 --epocas 5     # rápido (~30 s)
python convgru_didatico.py                             # completo: 2 condições × 5 sementes
pytest -q test_convgru_didatico.py
```
O exemplo usa um terreno 32 × 32, um simulador simples de escoamento e dois modelos com
capacidade parecida (cerca de 14 mil × 15,6 mil parâmetros). Resultado medido
([saída completa](../exemplos/resultados/convgru-didatico-AB-5sementes.txt)),
no TESTE, com média ± desvio de 5 sementes:

| Condição | Modelo | R² | RMSE (m) | CSI | Vence em RMSE |
|---|---|---|---|---|---|
| **A**: chuva + **chuva acumulada** + relevo | CNN sem memória | **0,894 ± 0,013** | **0,021** | **0,794** | 5/5 |
| | ConvGRU | 0,617 ± 0,279 | 0,040 | 0,272 | 0/5 |
| **B**: só a chuva do instante + relevo | CNN sem memória | −0,153 ± 0,006 | 0,075 | 0,084 | 0/5 |
| | ConvGRU | **0,383 ± 0,244** | **0,054** | 0,000 | **5/5** |

**O que isso ensina** (e o que a hipótese inicial errou):
- A primeira hipótese era "a ConvGRU sempre vence". Ela foi **refutada** na condição A: a chuva
  acumulada já resume o passado, e a rede recorrente é mais difícil de otimizar
  (veja o desvio enorme entre as sementes).
- Sem o resumo pela entrada (B), **só** a rede com memória consegue aprender algo. Mesmo
  assim, ela subestima os picos: o CSI fica em 0.
- Uma semente só teria contado outra história: com a semente 2, em A, a ConvGRU teve CSI 0,857,
  acima da CNN (0,756). Sempre repita com várias sementes.

### 2.2 Inferência com os pesos dos autores
Veja o [tutorial 06](06-u-rnn-em-cpu.md#prática-guiada). Desde 2026-12, o dispositivo
é automático (`--device auto`, o padrão: usa a GPU se houver e, se não, a CPU) e não é
mais preciso editar `.cuda()` no código.

```bash
cd fases/07-nowcasting-u-rnn/repositorio-entregue/U-RNN/code
WANDB_MODE=disabled python test.py --exp_config configs/lite.yaml --timestamp 20260316_130418_443889
```
Esperado: R² 0,9890, RMSE 0,0156 m e CSI 0,9512, em cerca de 20 s numa CPU de notebook.
**Isso é inferência**: nenhum peso foi ajustado.

### 2.3 Treinar (de verdade) em CPU, de forma progressiva
O harness [`treino_urnn.py`](../../fases/07-nowcasting-u-rnn/experimentos/treino_urnn.py)
reaproveita o `main.py` e o `test.py` originais e acrescenta: divisão treino/validação/teste,
checkpoints com retomada, limite de tempo e registro de hardware, memória e tempo.

```bash
cd fases/07-nowcasting-u-rnn/experimentos
export WANDB_MODE=disabled
# 1) fumaça: verifica que tudo roda (1–2 min)
python treino_urnn.py --run fumaca --epochs 2 --train-limit 2 --val-events r100y_p0.7_d3h --eval-every 1
# 2) reduzido: 20 épocas (~15 min em CPU de 4 threads)
python treino_urnn.py --run reduzido --epochs 20 --eval-every 5 --warm-up 2 --threads 4
# 3) retomar depois de uma interrupção (Ctrl+C grava status.json com o motivo):
#    repita os MESMOS argumentos + --resume (o agendador de lr depende de --epochs)
python treino_urnn.py --run reduzido --epochs 20 --eval-every 5 --warm-up 2 --threads 4 --resume
# 4) só no fim: avaliar o melhor checkpoint no TESTE
python treino_urnn.py --run reduzido --final-test
```
Em cada `resultados/<run>/` ficam `history.csv` (perda, lr, tempo e memória por época,
mais as métricas de validação), `ambiente.json`, `config.json` e `status.json`.

**Atenção: o defeito do código original.** Com `--modo original`, a perda trava num
valor constante a partir da época 3, porque a cabeça `cls` nunca recebe gradiente e a máscara
zera a saída. O harness usa por padrão `--modo duas-cabecas`, que treina `reg` e
`cls` separadamente e mantém a máscara só na avaliação. A explicação completa está no
[README dos experimentos](../../fases/07-nowcasting-u-rnn/experimentos/README.md#defeito-no-treino-original-cabeça-cls-sem-gradiente).

### 2.4 GPU (opcional)
Nenhuma GPU compatível estava disponível neste computador (só uma iGPU Intel, sem
suporte no PyTorch instalado), então **não há medição em GPU**. Num ambiente com CUDA
(como o Google Colab), o mesmo comando funciona com `--device cuda` (ou com o padrão
`auto`). Registre o `ambiente.json` para comparar o tempo por época com a CPU.

### 2.5 Ler os resultados do treino
Medido no run `04-reduzido-duas-cabecas-20ep` (CPU, 4 threads, 15,7 min),
só **validação**, 2 eventos:

| Época | R² | RMSE (m) | CSI |
|---|---|---|---|
| 5 | 0,569 | 0,100 | 0,766 |
| 10 | 0,416 | 0,118 | 0,221 |
| 15 | 0,682 | 0,087 | 0,498 |
| 20 | 0,850 | 0,060 | 0,692 |

Leitura: o modelo aprende (sai muito acima do "tudo seco"), mas oscila e ainda está longe
dos pesos dos autores (a configuração Lite deles prevê 1000 épocas em GPU).

**Com 200 épocas** (run 05, 131 min de CPU), o quadro muda. No **teste**, avaliado uma única vez:

| Modelo | R² | RMSE (m) | CSI | Sem a duplicata: R² / RMSE / CSI |
|---|---|---|---|---|
| Run 04 (20 épocas) | 0,8599 | 0,0572 | 0,700 | 0,8525 / 0,0601 / 0,678 |
| **Run 05 (200 épocas)** | **0,9931** | **0,0113** | **0,963** | **0,9968 / 0,0087 / 0,962** |
| Pesos dos autores | 0,9890 | 0,0156 | 0,951 | 0,9917 / 0,0142 / 0,954 |
| Evento análogo (linha de base) | 0,9897 | 0,0132 | 0,963 | 0,9862 / 0,0176 / 0,951 |

Antes de comemorar, leia as ressalvas: são 3 eventos independentes de uma localidade, com uma semente, e os pesos
dos autores podem ter sido treinados de outro jeito. Detalhes e curvas no
[README dos experimentos](../../fases/07-nowcasting-u-rnn/experimentos/README.md#4-treino-completo-run-05).

**Exercício extra:** por que o run 05 vai *pior* justamente no evento duplicado, enquanto o "evento análogo" acerta 100 % nele?

---

## Parte 3: Exercícios
1. **Portas da GRU.** Em `CelulaConvGRU`, force `z = 0` em todos os pixels. O que
   acontece com `h_t`? E com `z = 1`?
2. **Contas de forma.** Com `historical_nums = 5`, quantos canais de entrada o U-RNN teria?
   (Resposta: 5·2 + 3 = 13.)
3. **R² enganoso.** Gere um alvo com 95% de zeros e uma previsão que é sempre a média.
   Calcule o R² e o CSI. Depois troque por uma previsão que acerta só os zeros.
4. **Condição B com mais épocas.** Rode `--condicao B --epocas 80`. O CSI da
   ConvGRU sai do zero? Registre média ± desvio.
5. **Vazamento.** Explique por que escolher a época pelo RMSE **de teste** invalida o
   número final, mesmo que o modelo "não tenha treinado" no teste.
6. **Linha de base primeiro.** Rode `python baseline_analogo.py` na pasta de experimentos
   e diga, com números, o que um modelo treinado precisa superar.
7. **Retomada.** Interrompa um treino com Ctrl+C, confira o `status.json` e retome com
   `--resume`. O `history.csv` continua da época certa?
8. **Do Lite para Blumenau.** Liste os dados que faltariam (DEM em 8 m, impermeabilização,
   bueiros, chuva de radar e lâminas observadas para validar) e onde cada um poderia ser obtido.

Mais exercícios: [exercícios da Fase 7](../exercicios.md#fase-7-u-rnn).

## Limitações honestas
- Todos os eventos são **simulados**, de uma única localidade (`location1`), com 8 eventos
  de treino. A validação usa 2 eventos, e é ruidosa.
- O treino em CPU deste repositório (200 épocas) superou os pesos dos autores em 3 eventos de teste de uma
  localidade, mas isso não prova um modelo melhor em geral (veja as ressalvas nos experimentos).
- Nada aqui foi validado para Blumenau, e o U-RNN **não está integrado** à PoC nem ao MVP.

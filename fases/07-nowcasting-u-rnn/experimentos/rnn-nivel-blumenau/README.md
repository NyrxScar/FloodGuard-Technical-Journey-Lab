# RNN de nível do rio em Blumenau (etapa 2026-12)

Uma rede recorrente (GRU) que prevê o **nível do Itajaí-Açu na régua de Blumenau de 1 a 6 horas
à frente**, treinada com dados reais de telemetria da ANA. Este experimento é **separado do U-RNN**:
o U-RNN prevê a mancha de inundação (mapas de lâmina d'água) e foi treinado no UrbanFlood24.
Para Blumenau não existem mapas de lâmina observados para treinar um modelo de mancha. Existe,
porém, uma série longa de nível e chuva. Por isso a "RNN para Blumenau" é um modelo de **série
temporal do nível**.

Feito em 2026-12-16, a pedido da autora do portfólio. Tudo foi executado nesta máquina, só em CPU.
**Não** foi integrado ao MVP e **não** é sistema de alerta operacional.

| Arquivo | Para quê |
|---|---|
| [`baixar_ana.py`](baixar_ana.py) | Baixa nível e chuva (15 min) das 4 estações, mês a mês, para `dados/brutos/` (não versionado) |
| [`preparar.py`](preparar.py) | Limpeza com regras fixas e agregação horária com máscaras de falta → `dados/processados/horario.npz` |
| [`rnn_nivel.py`](rnn_nivel.py) | Janelas, linhas de base (persistência, tendência, ridge), GRU, métricas, divisões A e B |
| [`resumir.py`](resumir.py) | Gera [`resultados/RESUMO.md`](resultados/RESUMO.md) (todas as tabelas de teste) |
| [`figura_evento.py`](figura_evento.py) | Hidrograma do maior evento do teste |
| [`test_rnn_nivel.py`](test_rnn_nivel.py) | 10 testes com dados sintéticos (janelas, máscaras, métricas, limpeza, GRU) |
| `resultados/<exp>/` | `metricas.json` (com o histórico de validação por época) e `gru_semente0.pt` (pesos, 58–68 kB). As previsões (`previsoes_teste.npz`) não são versionadas porque contêm a série da ANA |

## 1. Dados

| Estação (código ANA) | Rio | Papel |
|---|---|---|
| BLUMENAU (PCD), 83800002 | Itajaí-Açu | **alvo** e entrada |
| RIO DO SUL - NOVO, 83300200 | Itajaí-Açu, montante | entrada (só no experimento B-montante) |
| APIÚNA - RÉGUA NOVA, 83500000 | Itajaí-Açu, montante | idem |
| TIMBÓ NOVO, 83677000 | rio Benedito, afluente | idem |

- **Fonte:** serviço de telemetria da ANA, `telemetriaws1.ana.gov.br/ServiceANA.asmx/DadosHidrometeorologicos`,
  baixado em 2026-12-16, de jan/2013 a dez/2022. Os dados são públicos da ANA, mas os **termos de reuso não
  foram confirmados** (mesma situação das ottobacias em [`docs/dados-e-licencas.md`](../../../../docs/dados-e-licencas.md)).
  Por isso não são redistribuídos aqui: `baixar_ana.py` os reproduz.
- **Mesmo zero da régua oficial?** Os picos da série batem com o que foi publicado: 10,58 m em set/2013 (uma
  reportagem de out/2023 diz que a cheia de 10,61 m "supera a de 2013") e 9,39 m em mai/2022. Por isso as cotas
  do AlertaBlu (4 m atenção, 6 m alerta, 8 m alerta máximo) foram usadas diretamente. Não houve confirmação
  formal com a Defesa Civil.
- **Cobertura de nível (% das horas)**, medida por `preparar.py`:

| ano | Blumenau | Rio do Sul | Apiúna | Timbó |
|---|---|---|---|---|
| 2013 | 96,4 | 99,6 | 99,4 | 58,2 |
| 2014 | 98,3 | 98,9 | 64,7 | 0,0 |
| 2015 | 98,2 | 98,5 | 48,1 | 0,0 |
| 2016 | 94,8 | 99,5 | 64,2 | 65,9 |
| 2017 | 55,2 | 99,9 | 52,4 | 99,7 |
| 2018 | 37,5 | 99,6 | 99,7 | 66,9 |
| 2019 | 94,7 | 17,7 | 99,7 | 87,6 |
| 2020 | 91,1 | 14,3 | 15,2 | 0,0 |
| 2021 | 99,8 | 7,0 | 0,0 | 0,0 |
| 2022 | 47,6 | 0,0 | 0,0 | 0,0 |

  A estação de Blumenau não tem nível na telemetria de 2023 em diante (só chuva), por isso o período termina em 2022.

- **Limpeza** (regras fixadas antes do treino): nível fora de [−0,5; 20] m é descartado; também o nível que se
  afasta mais de 1 m da mediana de 5 leituras (picos isolados de sensor). Chuva fora de [0; 100] mm em
  15 min é descartada. Por hora: nível = média; chuva = soma, se houver pelo menos 3 das 4 leituras.

## 2. Protocolo (fixado antes de treinar)

- **Tarefa:** com as últimas 24 h (nível, chuva e máscara de falta de cada estação), prever a **variação** do nível
  de Blumenau em t+1 … t+6 h. Prever a variação faz da persistência o ponto de partida.
- **Divisões cronológicas por ano**, escolhidas só pela cobertura e pelo número de horas acima das cotas:

| Experimento | Entradas | Treino | Validação | Teste | Horas ≥ 4 m / ≥ 6 m no teste |
|---|---|---|---|---|---|
| **A-local** | só Blumenau | 2013–2018 | 2019–2020 | 2021–2022 | 234 / 89 |
| **B-local** | só Blumenau | 2013–2015 | 2016 | 2017–2018 | 379 / 104 |
| **B-montante** | 4 estações | 2013–2015 | 2016 | 2017–2018 | 379 / 104 |

  O experimento A não usa estações a montante porque elas quase não têm dados em 2019–2022: o modelo veria
  só máscaras vazias no teste. O B existe para medir **se o montante ajuda**. B-local e B-montante usam
  exatamente as mesmas amostras (7.485 no teste).
- **GRU:** 1 camada, 64 unidades, Adam (lr 1e-3), lote 256, MSE sem ponderação, até 40 épocas, com parada
  antecipada pela validação (paciência 8). Três sementes (0, 1, 2). Treino de 1,1 a 2,0 min por semente em CPU.
- **Linhas de base:** persistência (nível fica igual), tendência das últimas 3 h e ridge (α = 10) sobre a janela
  achatada, ajustado só no treino.
- **Métricas, só no teste:** RMSE, MAE, NSE, *skill* em relação à persistência; POD/FAR/CSI do **cruzamento** das
  cotas de 4 m e 6 m (contando só horas em que o rio estava abaixo da cota no instante t); erro no instante do
  pico de cada evento ≥ 4 m.

## 3. Resultados (teste)

Tabelas completas em [`resultados/RESUMO.md`](resultados/RESUMO.md). GRU = média de 3 sementes (desvio ≤ 0,003 m no RMSE).

**RMSE (m)**

| modelo | A-local t+1h | A-local t+3h | A-local t+6h | B-local t+6h | B-montante t+6h |
|---|---|---|---|---|---|
| persistência | 0,107 | 0,277 | 0,386 | 0,368 | 0,368 |
| tendência 3 h | 0,112 | 0,396 | 0,806 | 0,730 | 0,730 |
| ridge | 0,062 | 0,153 | 0,199 | 0,205 | 0,183 |
| **GRU** | **0,053** | **0,124** | **0,163** | **0,166** | **0,152** |

- A GRU reduz o erro quadrático médio em relação à persistência em 76 % (t+1h) a 82 % (t+6h) no experimento A.
  NSE do nível em t+6h: 0,969 (persistência: 0,827).
- **O montante ajuda pouco, mas de forma consistente:** em t+6h, o RMSE da GRU cai de 0,166 para 0,152 m e o do
  ridge de 0,205 para 0,183 m. O ganho deve crescer em horizontes maiores (o tempo de viagem de Rio do Sul até
  Blumenau é de várias horas), **o que não foi testado**.
- **Cruzamento de cotas:** o modelo antecipa algumas subidas que a persistência, por definição, nunca prevê. Mas os
  números vêm de **poucos eventos** (A: 3 eventos ≥ 4 m e 24 horas de cruzamento em t+6h; B: 2 eventos e 13 horas)
  e variam entre sementes. Exemplo: CSI da cota de 4 m em t+6h é 0,28 ± 0,06 no A e 0,77 no B-montante. **Não são
  estimativas estáveis.** No A, a GRU subestima o cruzamento de 6 m (POD 0,20 em t+6h), enquanto a tendência
  acerta mais, mas com mais falsos alarmes no 4 m.
- **Pico:** no maior evento do teste (9,39 m, mai/2022), a GRU acompanha a subida com menos atraso que a
  persistência ([figura](resultados/evento-A-local-t6h.png)). Erro médio absoluto no pico, em t+6h: GRU 0,21 m e
  persistência 0,34 m (A); 0,16 m e 0,40 m (B-montante).

![Maior evento do teste](resultados/evento-A-local-t6h.png)

## 4. Limitações

- **Poucos eventos de cheia no teste.** As métricas gerais são dominadas pelas horas de rio baixo. Para dizer algo
  sobre alerta, seria preciso validar em mais eventos (2008, 2011 e 2023 estão fora da série disponível na telemetria).
- **Sem chuva prevista:** só são usadas observações passadas. Em horizontes maiores, o desempenho depende da
  previsão meteorológica, que não está aqui.
- **Oscilação diária do nível** em rio baixo, visível na figura (cerca de 0,5–0,8 m em 1 dia), provavelmente
  ligada à maré no baixo Itajaí. Não foi investigada. A GRU a reproduz; a persistência não.
- Hiperparâmetros fixos (sem busca). As cotas são as do AlertaBlu; a coincidência do zero da régua foi verificada
  só pelos picos publicados.
- **Não é previsão oficial.** A previsão de nível em Blumenau é feita pela Defesa Civil/AlertaBlu e pela FURB/CEOPS.

## 5. Reproduzir

```bash
pip install numpy pandas torch matplotlib pytest
python baixar_ana.py               # ~50 min; o serviço da ANA é instável e os meses sem dados aparecem como "falhou"
python preparar.py
python rnn_nivel.py --divisao A
python rnn_nivel.py --divisao B
python rnn_nivel.py --divisao B --montante
python resumir.py && python figura_evento.py
pytest -q test_rnn_nivel.py
```

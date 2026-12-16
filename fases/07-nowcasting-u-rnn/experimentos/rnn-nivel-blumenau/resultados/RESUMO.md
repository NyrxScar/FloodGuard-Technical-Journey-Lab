# Resultados — RNN de nível em Blumenau

Gerado por `resumir.py` a partir de `resultados/*/metricas.json`. Só conjunto de **teste**.
GRU: média ± desvio-padrão de 3 sementes.
**Atenção:** os cruzamentos de cota e os picos vêm de poucos eventos (2–3 por experimento); servem como indicação, não como estimativa estável.

## Experimento A-local (1 estação(ões))

Treino 2013–2018, validação 2019–2020, teste 2021–2022. Amostras: {'treino': 39231, 'validacao': 16055, 'teste': 12756}. Horas ≥ 4 m no teste: 234; ≥ 6 m: 89.

**RMSE (m)**

| modelo | t+1h | t+2h | t+3h | t+4h | t+5h | t+6h |
|---|---|---|---|---|---|---|
| persistência | 0.107 | 0.201 | 0.277 | 0.333 | 0.368 | 0.386 |
| tendência 3 h | 0.112 | 0.249 | 0.396 | 0.542 | 0.680 | 0.806 |
| ridge | 0.062 | 0.116 | 0.153 | 0.175 | 0.188 | 0.199 |
| GRU | 0.053 ± 0.000 | 0.094 ± 0.000 | 0.124 ± 0.001 | 0.142 ± 0.001 | 0.153 ± 0.001 | 0.163 ± 0.001 |

**MAE (m)**

| modelo | t+1h | t+2h | t+3h | t+4h | t+5h | t+6h |
|---|---|---|---|---|---|---|
| persistência | 0.080 | 0.152 | 0.211 | 0.255 | 0.283 | 0.298 |
| tendência 3 h | 0.080 | 0.181 | 0.293 | 0.406 | 0.512 | 0.608 |
| ridge | 0.043 | 0.081 | 0.109 | 0.125 | 0.134 | 0.140 |
| GRU | 0.037 ± 0.000 | 0.067 ± 0.000 | 0.089 ± 0.001 | 0.102 ± 0.001 | 0.109 ± 0.002 | 0.116 ± 0.001 |

**NSE do nível**

| modelo | t+1h | t+2h | t+3h | t+4h | t+5h | t+6h |
|---|---|---|---|---|---|---|
| persistência | 0.987 | 0.953 | 0.911 | 0.872 | 0.843 | 0.827 |
| tendência 3 h | 0.985 | 0.928 | 0.818 | 0.659 | 0.463 | 0.246 |
| ridge | 0.996 | 0.984 | 0.973 | 0.964 | 0.959 | 0.954 |
| GRU | 0.997 ± 0.000 | 0.990 ± 0.000 | 0.982 ± 0.000 | 0.976 ± 0.000 | 0.973 ± 0.000 | 0.969 ± 0.000 |

**Skill vs. persistência (1 − MSE/MSE_pers)**

| modelo | t+1h | t+2h | t+3h | t+4h | t+5h | t+6h |
|---|---|---|---|---|---|---|
| persistência | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| tendência 3 h | -0.090 | -0.534 | -1.049 | -1.659 | -2.409 | -3.355 |
| ridge | 0.669 | 0.669 | 0.693 | 0.723 | 0.738 | 0.734 |
| GRU | 0.758 ± 0.003 | 0.781 ± 0.002 | 0.800 ± 0.002 | 0.817 ± 0.002 | 0.828 ± 0.003 | 0.823 ± 0.001 |

**Cruzamento da cota de 4 m** (só horas com o rio abaixo de 4 m em t; t+3h e t+6h)

| modelo | POD t+3h | FAR t+3h | CSI t+3h | POD t+6h | FAR t+6h | CSI t+6h | horas com cruzamento real (acertos+perdas) t+6h |
|---|---|---|---|---|---|---|---|
| persistência | 0.000 | — | 0.000 | 0.000 | — | 0.000 | 24 |
| tendência 3 h | 0.667 | 0.652 | 0.296 | 0.625 | 0.694 | 0.259 | 24 |
| ridge | 0.000 | 1.000 | 0.000 | 0.000 | 1.000 | 0.000 | 24 |
| GRU | 0.417 ± 0.068 | 0.421 ± 0.068 | 0.320 ± 0.057 | 0.347 ± 0.020 | 0.364 ± 0.196 | 0.284 ± 0.056 | 24 |

**Cruzamento da cota de 6 m** (só horas com o rio abaixo de 6 m em t; t+3h e t+6h)

| modelo | POD t+3h | FAR t+3h | CSI t+3h | POD t+6h | FAR t+6h | CSI t+6h | horas com cruzamento real (acertos+perdas) t+6h |
|---|---|---|---|---|---|---|---|
| persistência | 0.000 | — | 0.000 | 0.000 | — | 0.000 | 17 |
| tendência 3 h | 0.667 | 0.000 | 0.667 | 0.647 | 0.154 | 0.579 | 17 |
| ridge | 0.333 | 0.571 | 0.231 | 0.235 | 0.500 | 0.190 | 17 |
| GRU | 0.296 ± 0.052 | 0.000 ± 0.000 | 0.296 ± 0.052 | 0.196 ± 0.028 | 0.000 ± 0.000 | 0.196 ± 0.028 | 17 |

**Erro no pico de eventos ≥ 4 m** (previsão para o instante do pico observado − pico observado, m; média sobre eventos, t+6h)

| modelo | eventos | erro médio | erro médio absoluto |
|---|---|---|---|
| persistência | 3 | -0.335 | 0.335 |
| tendência 3 h | 3 | +0.656 | 0.656 |
| ridge | 3 | -0.400 | 0.400 |
| GRU | 3 | -0.161 | 0.212 |

## Experimento B-local (1 estação(ões))

Treino 2013–2015, validação 2016–2016, teste 2017–2018. Amostras: {'treino': 23715, 'validacao': 8031, 'teste': 7485}. Horas ≥ 4 m no teste: 379; ≥ 6 m: 104.

**RMSE (m)**

| modelo | t+1h | t+2h | t+3h | t+4h | t+5h | t+6h |
|---|---|---|---|---|---|---|
| persistência | 0.099 | 0.187 | 0.258 | 0.311 | 0.347 | 0.368 |
| tendência 3 h | 0.102 | 0.227 | 0.359 | 0.490 | 0.615 | 0.730 |
| ridge | 0.059 | 0.111 | 0.149 | 0.173 | 0.190 | 0.205 |
| GRU | 0.051 ± 0.000 | 0.092 ± 0.000 | 0.121 ± 0.000 | 0.140 ± 0.001 | 0.152 ± 0.001 | 0.166 ± 0.001 |

**MAE (m)**

| modelo | t+1h | t+2h | t+3h | t+4h | t+5h | t+6h |
|---|---|---|---|---|---|---|
| persistência | 0.074 | 0.140 | 0.195 | 0.237 | 0.265 | 0.281 |
| tendência 3 h | 0.073 | 0.165 | 0.266 | 0.366 | 0.461 | 0.548 |
| ridge | 0.042 | 0.080 | 0.108 | 0.124 | 0.134 | 0.142 |
| GRU | 0.037 ± 0.001 | 0.066 ± 0.001 | 0.088 ± 0.001 | 0.100 ± 0.002 | 0.107 ± 0.002 | 0.114 ± 0.002 |

**NSE do nível**

| modelo | t+1h | t+2h | t+3h | t+4h | t+5h | t+6h |
|---|---|---|---|---|---|---|
| persistência | 0.993 | 0.974 | 0.951 | 0.929 | 0.911 | 0.900 |
| tendência 3 h | 0.992 | 0.962 | 0.905 | 0.823 | 0.722 | 0.609 |
| ridge | 0.997 | 0.991 | 0.984 | 0.978 | 0.974 | 0.969 |
| GRU | 0.998 ± 0.000 | 0.994 ± 0.000 | 0.989 ± 0.000 | 0.986 ± 0.000 | 0.983 ± 0.000 | 0.980 ± 0.000 |

**Skill vs. persistência (1 − MSE/MSE_pers)**

| modelo | t+1h | t+2h | t+3h | t+4h | t+5h | t+6h |
|---|---|---|---|---|---|---|
| persistência | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| tendência 3 h | -0.056 | -0.468 | -0.936 | -1.481 | -2.135 | -2.928 |
| ridge | 0.650 | 0.645 | 0.667 | 0.691 | 0.702 | 0.691 |
| GRU | 0.736 ± 0.004 | 0.760 ± 0.002 | 0.781 ± 0.002 | 0.799 ± 0.003 | 0.808 ± 0.003 | 0.797 ± 0.003 |

**Cruzamento da cota de 4 m** (só horas com o rio abaixo de 4 m em t; t+3h e t+6h)

| modelo | POD t+3h | FAR t+3h | CSI t+3h | POD t+6h | FAR t+6h | CSI t+6h | horas com cruzamento real (acertos+perdas) t+6h |
|---|---|---|---|---|---|---|---|
| persistência | 0.000 | — | 0.000 | 0.000 | — | 0.000 | 13 |
| tendência 3 h | 0.667 | 0.429 | 0.444 | 0.462 | 0.684 | 0.231 | 13 |
| ridge | 0.500 | 0.000 | 0.500 | 0.308 | 0.333 | 0.267 | 13 |
| GRU | 0.722 ± 0.079 | 0.189 ± 0.016 | 0.619 ± 0.067 | 0.718 ± 0.036 | 0.000 ± 0.000 | 0.718 ± 0.036 | 13 |

**Cruzamento da cota de 6 m** (só horas com o rio abaixo de 6 m em t; t+3h e t+6h)

| modelo | POD t+3h | FAR t+3h | CSI t+3h | POD t+6h | FAR t+6h | CSI t+6h | horas com cruzamento real (acertos+perdas) t+6h |
|---|---|---|---|---|---|---|---|
| persistência | 0.000 | — | 0.000 | 0.000 | — | 0.000 | 12 |
| tendência 3 h | 0.667 | 0.636 | 0.308 | 0.500 | 0.769 | 0.188 | 12 |
| ridge | 0.333 | 0.714 | 0.182 | 0.333 | 0.600 | 0.222 | 12 |
| GRU | 1.000 ± 0.000 | 0.111 ± 0.157 | 0.889 ± 0.157 | 0.667 ± 0.000 | 0.276 ± 0.119 | 0.529 ± 0.062 | 12 |

**Erro no pico de eventos ≥ 4 m** (previsão para o instante do pico observado − pico observado, m; média sobre eventos, t+6h)

| modelo | eventos | erro médio | erro médio absoluto |
|---|---|---|---|
| persistência | 2 | -0.399 | 0.399 |
| tendência 3 h | 2 | +0.751 | 0.751 |
| ridge | 2 | -0.013 | 0.188 |
| GRU | 2 | +0.119 | 0.119 |

## Experimento B-montante (4 estação(ões))

Treino 2013–2015, validação 2016–2016, teste 2017–2018. Amostras: {'treino': 23715, 'validacao': 8031, 'teste': 7485}. Horas ≥ 4 m no teste: 379; ≥ 6 m: 104.

**RMSE (m)**

| modelo | t+1h | t+2h | t+3h | t+4h | t+5h | t+6h |
|---|---|---|---|---|---|---|
| persistência | 0.099 | 0.187 | 0.258 | 0.311 | 0.347 | 0.368 |
| tendência 3 h | 0.102 | 0.227 | 0.359 | 0.490 | 0.615 | 0.730 |
| ridge | 0.055 | 0.103 | 0.137 | 0.157 | 0.170 | 0.183 |
| GRU | 0.051 ± 0.001 | 0.089 ± 0.002 | 0.116 ± 0.002 | 0.131 ± 0.002 | 0.143 ± 0.002 | 0.152 ± 0.003 |

**MAE (m)**

| modelo | t+1h | t+2h | t+3h | t+4h | t+5h | t+6h |
|---|---|---|---|---|---|---|
| persistência | 0.074 | 0.140 | 0.195 | 0.237 | 0.265 | 0.281 |
| tendência 3 h | 0.073 | 0.165 | 0.266 | 0.366 | 0.461 | 0.548 |
| ridge | 0.040 | 0.075 | 0.099 | 0.112 | 0.121 | 0.129 |
| GRU | 0.037 ± 0.001 | 0.066 ± 0.002 | 0.085 ± 0.002 | 0.096 ± 0.002 | 0.102 ± 0.001 | 0.107 ± 0.003 |

**NSE do nível**

| modelo | t+1h | t+2h | t+3h | t+4h | t+5h | t+6h |
|---|---|---|---|---|---|---|
| persistência | 0.993 | 0.974 | 0.951 | 0.929 | 0.911 | 0.900 |
| tendência 3 h | 0.992 | 0.962 | 0.905 | 0.823 | 0.722 | 0.609 |
| ridge | 0.998 | 0.992 | 0.986 | 0.982 | 0.979 | 0.975 |
| GRU | 0.998 ± 0.000 | 0.994 ± 0.000 | 0.990 ± 0.000 | 0.987 ± 0.000 | 0.985 ± 0.000 | 0.983 ± 0.001 |

**Skill vs. persistência (1 − MSE/MSE_pers)**

| modelo | t+1h | t+2h | t+3h | t+4h | t+5h | t+6h |
|---|---|---|---|---|---|---|
| persistência | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| tendência 3 h | -0.056 | -0.468 | -0.936 | -1.481 | -2.135 | -2.928 |
| ridge | 0.694 | 0.694 | 0.720 | 0.747 | 0.760 | 0.753 |
| GRU | 0.739 ± 0.010 | 0.771 ± 0.008 | 0.798 ± 0.007 | 0.822 ± 0.005 | 0.831 ± 0.004 | 0.829 ± 0.007 |

**Cruzamento da cota de 4 m** (só horas com o rio abaixo de 4 m em t; t+3h e t+6h)

| modelo | POD t+3h | FAR t+3h | CSI t+3h | POD t+6h | FAR t+6h | CSI t+6h | horas com cruzamento real (acertos+perdas) t+6h |
|---|---|---|---|---|---|---|---|
| persistência | 0.000 | — | 0.000 | 0.000 | — | 0.000 | 13 |
| tendência 3 h | 0.667 | 0.429 | 0.444 | 0.462 | 0.684 | 0.231 | 13 |
| ridge | 0.667 | 0.000 | 0.667 | 0.692 | 0.000 | 0.692 | 13 |
| GRU | 0.889 ± 0.079 | 0.274 ± 0.017 | 0.667 ± 0.059 | 0.769 ± 0.000 | 0.000 ± 0.000 | 0.769 ± 0.000 | 13 |

**Cruzamento da cota de 6 m** (só horas com o rio abaixo de 6 m em t; t+3h e t+6h)

| modelo | POD t+3h | FAR t+3h | CSI t+3h | POD t+6h | FAR t+6h | CSI t+6h | horas com cruzamento real (acertos+perdas) t+6h |
|---|---|---|---|---|---|---|---|
| persistência | 0.000 | — | 0.000 | 0.000 | — | 0.000 | 12 |
| tendência 3 h | 0.667 | 0.636 | 0.308 | 0.500 | 0.769 | 0.188 | 12 |
| ridge | 0.167 | 0.000 | 0.167 | 0.250 | 0.000 | 0.250 | 12 |
| GRU | 0.667 ± 0.000 | 0.000 ± 0.000 | 0.667 ± 0.000 | 0.611 ± 0.039 | 0.000 ± 0.000 | 0.611 ± 0.039 | 12 |

**Erro no pico de eventos ≥ 4 m** (previsão para o instante do pico observado − pico observado, m; média sobre eventos, t+6h)

| modelo | eventos | erro médio | erro médio absoluto |
|---|---|---|---|
| persistência | 2 | -0.399 | 0.399 |
| tendência 3 h | 2 | +0.751 | 0.751 |
| ridge | 2 | -0.252 | 0.252 |
| GRU | 2 | -0.149 | 0.157 |

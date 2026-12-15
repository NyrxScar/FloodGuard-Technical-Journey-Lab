# Materiais educacionais

Uma trilha para quem quer aprender, com exemplos **reais** do acervo, o caminho
que vai do satélite ao alerta: sensoriamento remoto, geoprocessamento,
suscetibilidade, IA, comunicação e alertas.

> Todo este conteúdo foi escrito em **2026-12**, na organização do portfólio,
> **depois** das atividades. Ele não substitui as entregas originais nas
> pastas `fases/`. Quando um tutorial usa um resultado do acervo, ele indica a
> origem.

## Os quatro níveis

| Nível | Onde | Para quê |
|---|---|---|
| 1. **Fundamentos** | Primeira parte de cada tutorial | Conceitos, sem código |
| 2. **Prática guiada** | Segunda parte de cada tutorial | Passo a passo com o código ou os dados do acervo |
| 3. **Exercícios** | [exercicios.md](exercicios.md) | Variações curtas, com resposta verificável |
| 4. **Desafios** | [desafios.md](desafios.md) | Problemas abertos que estendem o projeto |

Definições de termos estão no [glossário](../docs/glossario.md).

## Trilha sugerida

| # | Tutorial | Fase de origem | Pré-requisito | Executável? |
|---|---|---|---|---|
| 0 | [Fundamentos de observação da Terra](tutoriais/00-fundamentos-observacao-da-terra.md) | 01 | — | Não |
| 1 | [Sensoriamento remoto com Sentinel-2](tutoriais/01-sensoriamento-remoto-sentinel-2.md) | 02 | 0 | Requer conta GEE |
| 2 | [NDVI e leitura de histogramas](tutoriais/02-ndvi-e-histogramas.md) | 05 | 1 | **Sim**, offline ([`exemplos/ndvi_sintetico.py`](exemplos/ndvi_sintetico.py), testado) |
| 3 | [HAND passo a passo (e o erro do NoData)](tutoriais/03-hand-passo-a-passo.md) | 06 | 1 | Sim, com DEM local |
| 4 | [LoRa, Meshtastic e redes mesh](tutoriais/04-lora-meshtastic-e-mesh.md) | 03 | — | Não (conceitual) |
| 5 | [Payload JSON e motor de risco](tutoriais/05-payload-json-e-motor-de-risco.md) | 08 / PoC | 3, 4 | **Sim**, offline (PoC) |
| 6 | [U-RNN em CPU](tutoriais/06-u-rnn-em-cpu.md) | 07 | 2 | Sim, com dataset e pesos baixados |
| 7 | [Do problema à arquitetura](tutoriais/07-do-problema-a-arquitetura.md) | 04 | todos | Não |
| 8 | [U-RNN do zero: memória, treino, inferência e métricas](tutoriais/08-u-rnn-do-zero.md) | 07 | 6 | **Sim**: parte didática offline ([`convgru_didatico.py`](exemplos/convgru_didatico.py), torch CPU); treino real com o dataset |

Por tema:
- **Sensoriamento:** 0 → 1 → 2.
- **Geoprocessamento e risco:** 3 → 5.
- **IA:** 6 → 8.
- **Comunicação:** 4 (com o laboratório de failover) → 5 (com o de sensibilidade).
- **Sistemas:** 7.

## Método: a trilha de 10 passos

O feedback da Fase 7 propôs uma trilha que serve para **qualquer** tema técnico
novo. Ela é a espinha deste material:

1. Explique o conceito com suas palavras (entradas, saídas, diferença em relação a temas próximos).
2. Separe dificuldade de programação de dificuldade de infraestrutura.
3. Mantenha uma versão mínima executável, mesmo pequena.
4. Estude o pipeline em blocos: dados → modelo → execução → métricas → figuras.
5. Comente cada bloco: o que entra, o que acontece, o que sai.
6. Faça pequenas alterações próprias (trocar evento, parâmetro, salvar CSV).
7. Construa uma versão didática mínima com dados sintéticos.
8. Mantenha um README simples: execução, dependências, limitações, evidências.
9. Quando algo quebrar, registre o erro, a hipótese e a solução tentada.
10. Conecte cada avanço ao problema: como isto ajuda monitoramento, alerta, decisão ou resposta?

*(Adaptado do feedback dos orientadores à Fase 7.)*

## Como verificar os exemplos executáveis

```bash
cd materiais-educacionais/exemplos
pip install numpy pytest          # matplotlib só para --figura
python ndvi_sintetico.py
python -m pytest -q               # sem torch, os testes do ConvGRU são pulados
pip install torch --index-url https://download.pytorch.org/whl/cpu   # opcional
```

| Exemplo | O que mostra | Testes |
|---|---|---|
| [`ndvi_sintetico.py`](exemplos/ndvi_sintetico.py) | NDVI e histogramas | 4 |
| [`failover_comunicacao.py`](exemplos/failover_comunicacao.py) | Failover com debounce, histerese, fila, deduplicação e CRC (simulado) | 8 |
| [`sensibilidade_motor_risco.py`](exemplos/sensibilidade_motor_risco.py) | Sensibilidade dos pesos do motor do MVP (importa o código real; requer a pasta `continuidade-do-projeto/`) | 3 |
| [`convgru_didatico.py`](exemplos/convgru_didatico.py) | Por que a memória importa (ConvGRU × CNN, 5 sementes) | 3 (requer torch) |

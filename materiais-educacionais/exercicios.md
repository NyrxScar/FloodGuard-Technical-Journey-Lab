# Exercícios

Variações curtas, com resposta verificável. Cada seção indica o tutorial de apoio.
As respostas ficam ao final de cada bloco, recolhidas em `<details>`.

## Fase 1: Fundamentos
*Apoio: [tutorial 0](tutoriais/00-fundamentos-observacao-da-terra.md)*

1. Cite duas situações em que o Sentinel-1 é preferível ao Sentinel-2.
2. Qual é o tamanho do pixel das bandas B02, B03, B04 e B08 do Sentinel-2?
3. Por que uma U-Net é adequada para gerar mapas, e não só rótulos?

<details><summary>Respostas</summary>

1. Céu nublado (comum durante enchentes) e aquisição noturna.
2. 10 m.
3. Porque o decodificador devolve uma saída com a mesma resolução espacial da entrada (um valor por pixel).
</details>

## Fase 2: Sensoriamento remoto
*Apoio: [tutorial 1](tutoriais/01-sensoriamento-remoto-sentinel-2.md)*

1. Refaça a comparação antes/depois para **Canoas/RS**, usando as mesmas datas.
2. Calcule o NDWI da cena "depois" e estime a área com NDWI > 0 (em km²) dentro da AOI.
3. Liste os 6 elementos cartográficos obrigatórios e confira se o PDF da Fase 2 tem todos.

<details><summary>Respostas</summary>

2. Área = número de pixels com NDWI > 0 × 100 m² (pixel de 10 m). No GEE: `ndwi.gt(0).multiply(ee.Image.pixelArea()).reduceRegion(...)`.
3. Título, legenda, escala, norte, fonte e data. Na Fase 2, o título do primeiro mapa aparece cortado.
</details>

## Fase 3: LoRa e mesh
*Apoio: [tutorial 4](tutoriais/04-lora-meshtastic-e-mesh.md)*

1. Classifique cada um como camada física, protocolo de rede ou aplicação: LoRa, LoRaWAN, Meshtastic, MQTT.
2. Por que aumentar o *spreading factor* reduz a quantidade de dados por mensagem?
3. Em uma malha com 4 nós em linha (A–B–C–D), quantos saltos uma mensagem de A precisa para chegar a D?
4. No [`failover_comunicacao.py`](exemplos/failover_comunicacao.py), com `falhas_para_trocar=3`, o primário falha nos ticks 5, 6, 8 e 9 e confirma no 7. Houve troca para o secundário?
5. Por que o controlador exige 3 sondagens boas para **voltar** ao primário, em vez de voltar na primeira?

<details><summary>Respostas</summary>

1. LoRa: física. LoRaWAN: rede (MAC). Meshtastic: rede mesh e aplicação. MQTT: aplicação (mensageria).
2. Cada símbolo fica mais longo, o que diminui a taxa de bits e aumenta o tempo no ar.
3. 3 saltos.
4. Não. O ACK do tick 7 zera o contador de falhas, então os ticks 8 e 9 contam só 2 falhas seguidas. O estado oscila entre `debouncing` e `connected`.
5. É a histerese: sem ela, um enlace instável alternaria a cada tick (*flapping*), o que gera duplicatas e logs ruidosos.
</details>

## Fase 4: Arquitetura
*Apoio: [tutorial 7](tutoriais/07-do-problema-a-arquitetura.md)*

1. Reescreva a arquitetura da Fase 4 em **uma** página, com um diagrama de até 10 caixas.
2. Marque cada caixa com o nível de maturidade atual, consultando a [arquitetura geral](../docs/arquitetura-geral.md).

## Fase 5: NDVI
*Apoio: [tutorial 2](tutoriais/02-ndvi-e-histogramas.md) · Executável: [`exemplos/ndvi_sintetico.py`](exemplos/ndvi_sintetico.py)*

1. Calcule à mão o NDVI de um pixel com NIR = 0,40 e RED = 0,08.
2. Num histograma com `density=True` e barras de largura 0,05, uma barra tem altura 2,0. Que fração dos pixels ela representa?
3. Rode `ndvi_sintetico.py` e mude a semente para 7. A área sob o histograma muda? Por quê?
4. Altere `COBERTURAS` para simular um município 80 % urbano. Qual classe passa a dominar?

<details><summary>Respostas</summary>

1. (0,40 − 0,08) / (0,40 + 0,08) = 0,32 / 0,48 ≈ **0,667**.
2. 2,0 × 0,05 = **0,10**, ou seja, 10 % dos pixels.
3. Não. Por definição de densidade, a área é sempre 1.
4. "solo_urbano_rala (0-0.2)".
</details>

## Fase 6: HAND
*Apoio: [tutorial 3](tutoriais/03-hand-passo-a-passo.md)*

1. Um ponto está a 512 m de altitude e o canal para onde drena está a 509 m. Qual é o HAND e a classe?
2. O que acontece com a área da classe ALTA se o limiar de drenagem cair de 2.000 para 500 células? Por quê?
3. Rode o "como detectar" do tutorial em um raster seu. O mínimo dos pixels válidos é plausível?
4. Explique, em até 3 linhas, por que HAND **não** é risco.

<details><summary>Respostas</summary>

1. HAND = 3 m, classe **ALTA** (≤ 3 m).
2. Aumenta: surgem mais canais, então mais pixels ficam perto de um canal e o HAND cai.
4. HAND descreve apenas o terreno (suscetibilidade). Risco exige perigo (chuva, nível), exposição (pessoas, bens) e vulnerabilidade.
</details>

## Fase 7: U-RNN
*Apoio: [tutorial 6](tutoriais/06-u-rnn-em-cpu.md)*

1. Converta os passos 0, 11, 23 e 35 em minutos (passo de 10 min).
2. Um modelo prevê "seco" em todos os pixels e acerta 95 % deles. O CSI dele é alto ou baixo? E o R²?
3. Altere `test.py` para salvar as métricas por evento em CSV (passo 6 da trilha).
4. Com `historical_nums = 3`, quantos canais de entrada o U-RNN Lite recebe por passo? Quais são?
5. No [experimento didático](exemplos/convgru_didatico.py), por que a CNN sem memória vence na condição A e perde na B?
6. Na linha de base "evento análogo", o U-RNN pré-treinado empata (R² 0,9890 × 0,9897). O que isso diz sobre o dataset Lite?
*Apoio extra: [tutorial 8](tutoriais/08-u-rnn-do-zero.md)*

<details><summary>Respostas</summary>

1. Aproximadamente 10, 120, 240 e 360 min. O README original dizia 1, 12, 24 e 36 min ([R3](../docs/revisao-tecnica.md#r3-passos-temporais-do-urbanflood24-lite)).
2. CSI = 0, porque não acerta nenhum pixel molhado. O R² também será baixo ou negativo, pois não explica a variância onde há água. A **acurácia** de 95 % engana.
4. 9 = 3 de chuva recente + 3 de chuva acumulada + DEM + impermeabilização + bueiros (`historical_nums·2 + 3`).
5. Em A, a chuva acumulada já resume o passado e a rede sem memória é mais fácil de otimizar. Em B, só o estado da ConvGRU guarda quanta água já caiu.
6. Os eventos são muito parecidos entre si (e um se repete entre treino e teste). Um R² alto não prova generalização; é preciso comparar com linhas de base.
</details>

## Fase 8 e PoC: JSON e motor de risco
*Apoio: [tutorial 5](tutoriais/05-payload-json-e-motor-de-risco.md) · Executável: PoC*

1. Adicione o campo `readings.flow_m3s` ao contrato, com limite de 0 a 50.000, e escreva o teste correspondente.
2. Pela tabela de regras, qual é a classe para nível de 1,3 m com HAND de 12 m? E sem matriz HAND?
3. Calcule a economia de bytes se `station_id` também for encurtado para um inteiro de 1 byte.
4. Rode [`sensibilidade_motor_risco.py`](exemplos/sensibilidade_motor_risco.py). Por que um ponto de HAND ALTA, sem chuva, já sai em `atencao`? Isso é desejável?

<details><summary>Respostas</summary>

2. Com HAND de 12 m (BAIXA, peso 0,25 < 0,60): **ATENÇÃO**. Sem HAND (contingência, 1,3 m ≥ 0,8): **ATENÇÃO**.
4. Porque a soma é **compensatória**: 0,45 × 1 (HAND ALTA) + 0,05 × 0,5 (tendência estável) = 0,475, dentro da faixa de `atencao` (0,25 a 0,50). A suscetibilidade sozinha gera aviso mesmo sem perigo presente. Isso é discutível e deveria ser uma decisão explícita (veja [modelagem-de-risco.md](../docs/modelagem-de-risco.md)).
</details>

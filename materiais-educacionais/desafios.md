# Desafios

Problemas abertos que estendem o projeto. Não têm resposta única. Documente as
hipóteses, o método e as limitações seguindo a [trilha de 10 passos](README.md#método-a-trilha-de-10-passos).

## Fase 2: Mapa de diferença NDWI
Gere o mapa NDWI(depois) − NDWI(antes) de Porto Alegre e estime a área
**recém-inundada** em km². Compare com números oficiais publicados sobre o
evento de maio de 2024 e discuta a diferença (nuvens, resolução, áreas urbanas).

## Fase 3: Topologia UniMesh para Blumenau
Proponha a posição de 5 a 10 nós Meshtastic que cubram as áreas de classe HAND
ALTA de Blumenau. Use o relevo (linha de visada) e um alcance conservador de
2–5 km em área urbana. Justifique onde ficaria um gateway LoRaWAN complementar.

## Fase 4: Setup para outro desastre
Adapte a arquitetura para **deslizamentos**. Que dados mudam (declividade,
chuva acumulada de 72 h, geologia)? O HAND continua útil?

## Fase 5: Zonas de atenção (sugestão do feedback)
Combine NDVI < 0,2 com declividade > 30 % para mapear "zonas de atenção". Escreva
a regra como *trigger*: "se zona de atenção e chuva prevista > 50 mm, então
alerta". Discuta falsos positivos.

## Fase 6: HAND de Joinville e validação
1. Rode o pipeline para Joinville, a outra cidade sugerida no enunciado, já com
   o NoData corrigido.
2. Valide o HAND de Blumenau contra a mancha de alguma cheia histórica e calcule
   o CSI das classes ALTA + MÉDIA.

## Fase 7: Mini U-RNN didática
O passo 7 da trilha: construa uma rede **ConvGRU pequena** (por exemplo, 2
camadas e 16 canais) que receba uma sequência de mapas de chuva sintéticos sobre
um DEM sintético (uma rampa com um vale) e preveja a lâmina. O objetivo não é
competir com o artigo, e sim entender sequência temporal, entrada espacial e
saída em mapa. Compare com um *baseline* trivial ("a lâmina de agora = a anterior").

## Fase 8 e PoC: Do perigo ao risco
Reescreva o motor da PoC como **risco = f(perigo, exposição, vulnerabilidade)**:
- perigo: nível d'água e classe HAND (já existem);
- exposição: população por setor censitário (IBGE);
- vulnerabilidade: por exemplo, renda ou idade, ou a distância até um abrigo.

Faça uma **análise de sensibilidade** dos pesos e mostre quais classificações
mudam. Isso responde diretamente à principal crítica da banca.

## PoC: Failover real
Implemente o que hoje é só rótulo: medir a qualidade do enlace (RSSI/SNR
simulados), aplicar *debounce* temporal (por exemplo, 3 leituras ruins seguidas)
e trocar a rota de LoRaWAN para Meshtastic. Escreva testes para oscilação de sinal.

## MVP: Fluxo crítico
Reduza o MVP ao fluxo ingestão → perigo → validação pela Defesa Civil → alerta
→ abrigo, com autenticação mínima para o operador. O que sai do escopo da
primeira versão?

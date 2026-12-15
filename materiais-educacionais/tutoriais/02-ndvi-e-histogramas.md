# 2. NDVI e leitura correta de histogramas

*Nível: iniciante/intermediário · Fase de origem: [05](../../fases/05-ndvi/README.md) · Escrito em 2026-12*

## Fundamentos

### O índice
**NDVI = (NIR − RED) / (NIR + RED)**, em B08 e B04 do Sentinel-2.

A vegetação saudável **absorve o vermelho** (fotossíntese) e **reflete muito o NIR**
(estrutura interna da folha). Por isso o NDVI dela é alto.

| NDVI | Cobertura típica |
|---|---|
| < 0 | Água, nuvem, neve (a água costuma ficar levemente negativa, não perto de −1) |
| 0 a 0,2 | Solo exposto, área urbana, vegetação muito rala |
| 0,2 a 0,5 | Vegetação moderada, gramados, cultivos jovens |
| > 0,5 | Vegetação densa e vigorosa |

### Por que NDVI se relaciona com inundação
Menos vegetação significa menos interceptação e infiltração, mais escoamento
superficial e picos de vazão maiores. O NDVI é um **indicador indireto**: ele
descreve a superfície, não a chuva nem o rio. No modelo de risco ele entra
melhor como fator de **suscetibilidade/vulnerabilidade** do que como perigo
(ver [glossário](../../docs/glossario.md#risco-e-componentes)).

### Histograma: contagem × densidade
Este é o ponto em que o relatório da Fase 5 escorregou ([R12](../../docs/revisao-tecnica.md#r12-relatório-ndvi-fase-5)):

| | `density=False` (padrão) | `density=True` |
|---|---|---|
| Eixo vertical | Número de pixels por barra | Densidade de probabilidade |
| Soma | Soma das alturas = número de pixels | **Área** (altura × largura) = 1 |
| Pode passar de 1? | Sim (são contagens) | Sim. Com barras de largura 0,05, uma altura de 2,0 quer dizer 10 % dos pixels naquela faixa |

Um eixo rotulado "Densidade" com valores 0–2,4 **não** significa "milhares de pixels".
A fração de pixels em uma barra é **altura × largura da barra**.

## Prática guiada (offline, testada)

O notebook original da Fase 5 (GEE/geemap) não está no acervo. O script
[`exemplos/ndvi_sintetico.py`](../exemplos/ndvi_sintetico.py) reproduz o
**método** com uma cena sintética de quatro coberturas:

```bash
cd materiais-educacionais/exemplos
python ndvi_sintetico.py
```

Saída esperada (semente fixa):
```
Pixels: 40000 | NDVI min=-0.979 max=0.980
Maior barra (densidade): 2.37  <- NÃO é contagem de pixels
Maior barra (contagem):  4733 pixels
Área sob o histograma de densidade: 1.000 (sempre 1)
  agua_ou_sem_vegetacao (<0)      23.6%
  solo_urbano_rala (0-0.2)        25.6%
  vegetacao_moderada (0.2-0.5)    23.7%
  vegetacao_densa (>=0.5)         27.1%
```

Confira: 2,37 × 0,05 (largura) ≈ 0,118, ou seja, cerca de 11,8 % dos 40.000
pixels. Isso dá cerca de 4.733, a contagem da mesma barra.

Os testes (`python -m pytest -q`) verificam a fórmula, o tratamento de divisão
por zero (NoData), o intervalo [−1, 1] e que a área do histograma de densidade é 1.

### Com dados reais (GEE + Python)
```python
import ee, geemap
ee.Initialize()
aoi = ee.Geometry.Rectangle([-46.83, -23.80, -46.36, -23.36])  # São Paulo (aprox.)
img = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
       .filterBounds(aoi).filterDate('2024-09-01', '2024-09-30')
       .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)).median().clip(aoi))
ndvi = img.normalizedDifference(['B8', 'B4']).rename('NDVI')
```
*(Requer conta no Earth Engine. Este trecho não foi executado nesta organização.)*

## Do índice ao alerta
O feedback da Fase 5 sugeriu converter limiares em *triggers*: "se NDVI < 0,2 e
chuva prevista > 50 mm → alerta". A PoC aplica a mesma lógica com nível d'água e
HAND ([tutorial 5](05-payload-json-e-motor-de-risco.md)).

Próximo passo: [exercícios da Fase 5](../exercicios.md#fase-5-ndvi).

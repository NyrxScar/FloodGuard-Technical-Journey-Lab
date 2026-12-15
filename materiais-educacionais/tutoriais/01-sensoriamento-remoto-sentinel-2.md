# 1. Sensoriamento remoto com Sentinel-2: antes e depois de uma enchente

*Nível: iniciante · Fase de origem: [02](../../fases/02-sensoriamento-remoto/README.md) · Escrito em 2026-12*

## Fundamentos

### Bandas do Sentinel-2 usadas no projeto
| Banda | Faixa | Resolução | Uso |
|---|---|---|---|
| B02 | Azul | 10 m | Cor verdadeira |
| B03 | Verde | 10 m | Cor verdadeira, NDWI |
| B04 | Vermelho | 10 m | Cor verdadeira, NDVI |
| B08 | Infravermelho próximo (NIR) | 10 m | NDVI, NDWI |

**Cor verdadeira** = R:B04, G:B03, B:B02, a imagem "como o olho vê".

### Elementos obrigatórios de um mapa
Título, legenda, escala gráfica, indicação do norte, fonte da imagem e data.
Na Fase 2 o título do primeiro mapa saiu cortado. Confira o layout **exportado**,
e não só a tela.

### Análise visual × quantitativa
Comparar duas imagens a olho mostra **que** houve inundação, mas não **quanto**.
Um índice como o NDWI = (B03 − B08) / (B03 + B08) permite limiarizar a água
(NDWI > 0) e medir a área.

## Prática guiada (Google Earth Engine, JavaScript)

O script original da Fase 2 **não está no acervo**. O código abaixo é uma
reconstrução didática do procedimento pedido no enunciado, e não o original.

```javascript
// Área de interesse: desenhe um polígono sobre Porto Alegre e chame-o de "aoi".
var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterBounds(aoi)
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 30));

var antes  = s2.filterDate('2024-04-01', '2024-04-05').median().clip(aoi);
var depois = s2.filterDate('2024-05-06', '2024-05-09').median().clip(aoi);

var rgb = {bands: ['B4', 'B3', 'B2'], min: 0, max: 3000};
Map.centerObject(aoi, 11);
Map.addLayer(antes, rgb, 'Antes (abr/2024)');
Map.addLayer(depois, rgb, 'Depois (mai/2024)');

// Opcional: NDWI e máscara de água
var ndwi = depois.normalizedDifference(['B3', 'B8']).rename('NDWI');
Map.addLayer(ndwi.gt(0).selfMask(), {palette: ['0000ff']}, 'Água (NDWI>0)');

// Exportar para o Drive e montar o layout no QGIS
Export.image.toDrive({image: depois.select(['B4','B3','B2']), description: 'poa_depois',
                      region: aoi, scale: 10, maxPixels: 1e9});
```

**No QGIS:** carregue os GeoTIFFs exportados → *Projeto → Novo layout de
impressão* → adicione mapa, título, legenda, barra de escala, norte e um texto
com a fonte e a data → exporte em PDF.

## Erros comuns
- Usar a coleção L1C sem correção atmosférica para calcular índices (prefira `S2_SR_HARMONIZED`).
- Escolher datas com nuvens: verifique `CLOUDY_PIXEL_PERCENTAGE`, e lembre que no evento talvez só o SAR sirva.
- Esquecer o recorte (`clip`) e exportar uma cena inteira.

Próximo passo: [exercícios da Fase 2](../exercicios.md#fase-2-sensoriamento-remoto).

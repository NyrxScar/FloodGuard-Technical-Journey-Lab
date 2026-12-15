# 3. HAND passo a passo e o erro do NoData

*Nível: intermediário · Fase de origem: [06](../../fases/06-suscetibilidade-hand/README.md) · Escrito em 2026-12*

## Fundamentos

### A ideia em uma frase
**HAND (Height Above Nearest Drainage)** é quantos metros um ponto está **acima
do curso d'água para onde ele drena** (Nobre et al., 2011). Um HAND baixo indica
que a água do rio alcança aquele ponto com pouca subida.

### Altitude × HAND
Uma casa a 500 m de altitude pode ter HAND de 1 m, se estiver na beira de um
rio de planalto. Outra, a 20 m de altitude, pode ter HAND de 15 m, se estiver em
um morro à beira-mar. **A altitude absoluta não diz quem alaga; o HAND diz.**

### O pipeline
```mermaid
flowchart LR
    A[DEM] --> B[Preencher depressões<br/>fill_depressions_wang_and_liu]
    B --> C[Direção de fluxo D8<br/>d8_pointer]
    B --> D[Acumulação de fluxo<br/>d8_flow_accumulation]
    D --> E[Rede de drenagem<br/>extract_streams, limiar]
    B --> F[HAND<br/>elevation_above_stream]
    E --> F
    F --> G[Classes<br/>≤3 · 3–10 · 10–25 · >25 m]
```

| Passo | Por quê |
|---|---|
| Preencher depressões | Buracos espúrios no DEM "prendem" a água e quebram o fluxo |
| D8 | Cada pixel aponta para o vizinho mais baixo, entre 8 possíveis |
| Acumulação | Quantos pixels drenam por cada pixel |
| Limiar (2.000 células na Fase 6) | A partir de quanta área contribuinte um pixel é considerado "rio". Limiar menor gera mais canais e HAND menor no geral |
| HAND | Diferença de altitude até o canal ao longo do caminho de fluxo |

### Suscetibilidade não é risco
HAND é **suscetibilidade**: uma propriedade estática do terreno. Não diz se vai
chover, quem mora ali ou se há abrigo. Ver [glossário](../../docs/glossario.md#risco-e-componentes).

## Prática guiada

O caminho mais curto é usar o notebook da Fase 6, com o DEM recortado
disponível localmente (ver [reprodutibilidade](../../docs/reprodutibilidade.md#2-fase-6-hand-fases06-suscetibilidade-handhand)).
O núcleo é este (extraído e resumido da célula "Parte 7" do notebook RAPIDO):

```python
import whitebox
wbt = whitebox.WhiteboxTools()

wbt.fill_depressions_wang_and_liu(dem="dem.tif", output="dem_filled.tif")
wbt.d8_pointer(dem="dem_filled.tif", output="flow_dir.tif")
wbt.d8_flow_accumulation(i="dem_filled.tif", output="flow_acc.tif", out_type="cells")  # parâmetro é i=, não dem=
wbt.extract_streams(flow_accum="flow_acc.tif", output="streams.tif", threshold=2000)
wbt.elevation_above_stream(dem="dem_filled.tif", streams="streams.tif", output="hand.tif")
```

## O erro comum: NoData não declarado

A reexecução da Fase 6 em 2026-12 encontrou este problema ([R9](../../docs/revisao-tecnica.md#r9-artefato-hand-valor-9999-não-tratado-como-nodata-fase-6)).

**O que o notebook fazia** (célula "Parte 6"):
```python
out_img, out_transform = mask(src, geoms, crop=True)   # preenche o exterior com o NoData da fonte (−9999)
nodata_val = -32768
out_img[out_img == 0] = nodata_val                     # converte só os zeros
# ... grava declarando nodata = −32768
```
O raster gravado tem **−9999 fora da bacia**, mas declara −32768 como NoData.
Para o Whitebox, −9999 é **terreno real, 10 km abaixo do mar**. Consequências
medidas:

- 34,6 % dos pixels "válidos" eram −9999;
- 26.664 pixels receberam **HAND ≈ 0** (falsa classe ALTA), **todos fora** do polígono da bacia;
- 3.710 pixels de borda, dentro da bacia, receberam HAND ≈ 10.000 m.

**Quanto isso muda o mapa?** Depende de recortar ou não. O mapa final da Fase 6
recorta pelo polígono e por isso descarta os falsos HAND ≈ 0: a classe ALTA vai
de 10,63 % para 10,61 % após a correção. Já quem usa a grade **sem recorte**
(como o exportador de pontos da PoC) herda os 26.664 pixels falsos, e a classe
ALTA salta para 11,6 %. O experimento completo, com figura, está em
[fases/06-.../experimentos](../../fases/06-suscetibilidade-hand/experimentos/README.md).
Lição extra: medir o impacto de um erro **no mesmo recorte** em que o resultado é
usado. A primeira revisão deste portfólio errou exatamente nisso e foi retificada.

**Correção** (é o que o script da PoC faz, em `gis/calculoHandInteiro.py`):
```python
imagem, transformacao = mask(src, geometrias, crop=True, nodata=src.nodata)
metadata = src.meta.copy()   # herda nodata = src.nodata: o valor declarado é o MESMO que está nos pixels
metadata.update({"height": imagem.shape[1], "width": imagem.shape[2], "transform": transformacao})
```

**Como detectar** (vale para qualquer raster):
```python
import rasterio, numpy as np
with rasterio.open("dem_contrib_clipped.tif") as r:
    a = r.read(1); nd = r.nodata
valid = a[a != nd]
print("NoData declarado:", nd, "| mínimo entre os 'válidos':", valid.min())
print("valores suspeitos:", np.unique(valid[valid < -100])[:5])
```
Se o mínimo entre os "válidos" for −9999 ou −32768, há um NoData mal declarado.

## Lições
1. **Valide a saída, não só a execução.** O notebook rodou sem erro e ainda assim produziu artefatos.
2. Olhe as **bordas** do mapa. Artefatos de recorte quase sempre aparecem ali.
   E não atribua ao artefato o que persiste depois da correção: as manchas a
   nordeste e a leste de Blumenau continuam no HAND corrigido.
3. Documente a correção sem apagar o resultado original. É assim que este portfólio trata o erro.

Próximo passo: [exercícios da Fase 6](../exercicios.md#fase-6-hand).

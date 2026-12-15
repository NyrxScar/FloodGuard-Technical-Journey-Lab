# 0. Fundamentos de observação da Terra

*Nível: iniciante · Fase de origem: [01](../../fases/01-fundamentacao/README.md) · Escrito em 2026-12*

## Fundamentos

### Por que satélites ajudam em desastres
Um satélite revisita a mesma área em intervalos regulares, com o mesmo sensor.
Isso permite comparar "antes" e "depois" sem precisar ir a campo, o que é
decisivo quando estradas estão alagadas.

### Sensores passivos (ópticos) × ativos (radar)
| | Óptico (ex.: Sentinel-2) | Radar SAR (ex.: Sentinel-1) |
|---|---|---|
| Fonte de energia | Luz do Sol refletida | Pulso de micro-ondas emitido pelo satélite |
| Nuvens | **Bloqueiam** a visão | **Atravessa** |
| Noite | Não funciona | Funciona |
| Água | Escura no visível e no NIR | Superfície lisa e escura (reflexão especular) |
| Uso típico | Índices (NDVI, NDWI), cor verdadeira | Mancha de inundação sob chuva |

Em enchentes costuma haver nuvens. Por isso a [Fase 4](../../fases/04-setup-tecnico/README.md)
propôs combinar Sentinel-1 e Sentinel-2.

### As quatro resoluções
- **Espacial:** tamanho do pixel (Sentinel-2: 10 m no visível e no NIR).
- **Espectral:** quais faixas de onda (bandas) o sensor mede.
- **Temporal:** de quanto em quanto tempo revisita (Sentinel-2: cerca de 5 dias com dois satélites).
- **Radiométrica:** quantos níveis de intensidade distingue.

### Modelos de elevação (DEM)
Um raster em que cada pixel guarda uma altitude. É a base do HAND ([tutorial 3](03-hand-passo-a-passo.md)).
Exemplos: SRTM, Copernicus GLO-30, ANADEM.

### Deep learning para mapas
- **CNNs** aprendem padrões espaciais.
- **U-Net** é uma CNN em "U" que devolve um mapa do mesmo tamanho da entrada.
- **ConvGRU** acrescenta memória temporal. É a base do U-RNN ([tutorial 6](06-u-rnn-em-cpu.md)).

### LoRa e mesh
Rádio de longo alcance e baixa taxa de dados, usado para comunicação quando a
rede celular cai ([tutorial 4](04-lora-meshtastic-e-mesh.md)).

## Prática guiada (sem código)
1. Abra o [Copernicus Browser](https://browser.dataspace.copernicus.eu/) e localize Porto Alegre.
2. Compare uma cena Sentinel-2 de abril de 2024 com uma de maio de 2024. Note as nuvens.
3. Na mesma data, procure uma cena Sentinel-1 e observe a mancha escura da água.
4. Anote: qual sensor permitiria emitir um alerta **durante** a chuva?

## Para conferir
Resposta do item 4: o SAR (Sentinel-1), porque não depende de céu limpo.
Ver também os [exercícios da Fase 1](../exercicios.md#fase-1-fundamentos).

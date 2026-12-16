# Fase 6 · Experimento: correção do NoData no HAND (2026-12)

Este experimento **não altera a entrega**. Ele reprocessa o HAND numa pasta de
trabalho fora do repositório, com o NoData corrigido, e compara o resultado com o
`hand.tif` entregue. Assim, original e corrigido ficam lado a lado.

## Pergunta

O valor −9999 que sobra do recorte do DEM (revisão técnica
[R9](../../../docs/revisao-tecnica.md#r9-artefato-hand-valor-9999-não-tratado-como-nodata-fase-6))
muda o mapa de suscetibilidade? Quanto?

## Como foi feito

| Passo | Detalhe |
|---|---|
| 1. Diagnóstico | O `dem_contrib_clipped.tif` declara `nodata = −32768`, mas **nenhum** pixel tem esse valor. Os 1.168.527 pixels fora da bacia valem −9999 e aparecem como "terreno válido" |
| 2. Correção | `−9999 → −32768` no DEM recortado. Equivale a declarar o NoData da fonte no recorte, como já fazem o script da PoC e o notebook do MVP |
| 3. HAND | Mesma sequência e mesmos parâmetros da célula 28 do notebook (Wang & Liu, D8, acumulação em células, limiar de 2.000 células, `elevation_above_stream`) |
| 4. Controle | O mesmo código, aplicado ao DEM **original**, gera um `hand.tif` **idêntico pixel a pixel** ao entregue. O pipeline é fiel |
| 5. Classificação | Igual à célula 29: reprojeção para EPSG:3857, recorte pela união das ottobacias, limiares de 3, 10 e 25 m |

Script: [`hand_correcao_nodata.py`](hand_correcao_nodata.py). Saídas:
[`comparacao-hand-original-x-corrigido.json`](resultados-hand/comparacao-hand-original-x-corrigido.json)
e [figura](resultados-hand/comparacao-hand-original-x-corrigido.png).

```bash
# Requer os dados locais da Fase 6 (não versionados) e o requirements.txt de ../hand
python hand_correcao_nodata.py --hand-dir ../hand --work /tmp/hand-fix --out resultados-hand
python figura_comparacao_hand.py --work /tmp/hand-fix   # regenera o PNG (byte a byte idêntico ao versionado)
```

## Resultados (dentro da área de contribuição, como no mapa final)

| Classe | Entregue (px) | Entregue (%) | Corrigido (px) | Corrigido (%) |
|---|---:|---:|---:|---:|
| ALTA (≤ 3 m) | 214.006 | 10,63 | 214.336 | 10,61 |
| MÉDIA (3–10 m) | 130.202 | 6,47 | 130.463 | 6,46 |
| BAIXA (10–25 m) | 214.755 | 10,66 | 215.344 | 10,66 |
| MUITO BAIXA (> 25 m) | 1.454.857 | 72,24 | 1.459.394 | 72,26 |
| HAND máximo | 10.648 m | | 849 m | |

- Mudaram de classe **1.723 pixels (0,086 %)**, todos junto à borda. O caso mais
  comum (876 px) passa de MUITO BAIXA para BAIXA: são pixels de borda que tinham
  HAND ≈ 10.000 m e recuperam um valor físico.
- **3.710 pixels** (na grade original) tinham HAND > 1.000 m dentro da bacia.
  Esse é o efeito real do artefato no mapa.
- Os **26.664 pixels com HAND ≈ 0** sobre o −9999 estão **todos fora** do
  polígono. O recorte da célula 29 os remove do mapa final.

![Comparação original × corrigido](resultados-hand/comparacao-hand-original-x-corrigido.png)

## Retificação da revisão anterior

A revisão de 2026-12-15 (commit `a23d1cb`) afirmava que o artefato elevava a
classe ALTA de 10,6 % para 11,6 % e que aparecia "como manchas de classe ALTA nas
bordas nordeste e leste" do mapa final. A verificação mostrou que:

1. os 11,6 % foram medidos na **grade inteira, sem o recorte** pela bacia. No
   mapa final recortado, a diferença é de 0,02 ponto percentual;
2. as manchas a nordeste e a leste **continuam no HAND corrigido**, logo não são
   efeito do NoData. Uma checagem por janelas aproximadas sugere relevo baixo e
   plano: a leste, elevação média de 17 m na saída do Itajaí-Açu, com 66 % dos
   pixels ALTA elevados mais de 0,5 m pelo preenchimento de depressões; a
   nordeste, um vale a cerca de 55 m, com 19 % preenchidos.

Onde o artefato **importa** é para quem usa o `hand.tif` **sem recorte**. É o caso
do `export_hand_json.py` da PoC, que amostra a grade inteira e geraria cerca de
1.100 pontos ALTA falsos se recebesse o `hand.tif` da Fase 6. A PoC não usa esse
arquivo: o `calculoHandInteiro.py` dela já preserva o NoData da fonte. O mesmo
vale para o notebook do MVP (célula 18).

## Limitações

- A correção parte do DEM já recortado, porque o `dem_source.tif` não está no
  acervo. O resultado equivale a recortar a fonte declarando o NoData, mas não foi
  conferido contra um novo download.
- A origem do DEM (ANADEM ou Copernicus GLO-30) continua **não confirmada**
  ([R14](../../../docs/revisao-tecnica.md#r14-origem-do-dem-usado-na-fase-6-e-na-poc)).
- As janelas das manchas são aproximadas (recortes retangulares da grade). Servem
  como indício, não como delimitação.
- **Nada disto valida o mapa.** A validação com cheias históricas está planejada
  em [validacao-com-cheias-historicas.md](validacao-com-cheias-historicas.md).

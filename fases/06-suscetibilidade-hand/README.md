# Fase 6: Suscetibilidade a inundações com HAND (Blumenau/SC)

| | |
|---|---|
| **Período** | 26/05–09/06/2026 |
| **Status** | **Implementado** e **reexecutado** em 2026-12-15 (o `hand.tif` regenerado é idêntico ao entregue). Feedback da fase não está no acervo |
| **Autoria** | Adaptação, notebooks e relatórios: Nyrx. Código-base de Porto Alegre: Prof. Alex Salazar (orientador) |
| **Entregas** | [`hand/HAND_MAPA_BLUMENAU_Nyrx_RAPIDO.ipynb`](hand/HAND_MAPA_BLUMENAU_Nyrx_RAPIDO.ipynb) · [documentação técnica (PDF)](relatorios/periodo-6-documentacao-tecnica.pdf) · [entendimento dos dados (PDF)](relatorios/periodo-6-entendimento-dos-dados.pdf) · [mapa interativo de ottobacias](hand/mapa_ottobacias_blumenau.html) |

## Contexto e problema
Blumenau, no Vale do Itajaí, sofre inundações recorrentes do rio Itajaí-Açu. O
enunciado pedia que se adaptasse a outro município um código-base que gera um
mapa de suscetibilidade a inundações para Porto Alegre, e que se refletisse
sobre a diferença entre **suscetibilidade** e **risco**.

## Objetivos
1. Estudar e executar o código-base (POA).
2. Adaptá-lo para Blumenau.
3. Gerar o mapa de suscetibilidade.
4. Interpretar o resultado.
5. Conectar a análise ao Americas TechGuard.

## Conceitos e tecnologias
DEM; preenchimento de depressões (Wang & Liu); direção de fluxo D8; acumulação;
extração de drenagem (limiar de 2.000 células); **HAND** (Nobre et al., 2011);
ottobacias ANA/SNIRH; malha municipal IBGE 2023; WhiteboxTools, GeoPandas,
rasterio/rioxarray, contextily e Folium.
Ver [tutorial HAND passo a passo](../../materiais-educacionais/tutoriais/03-hand-passo-a-passo.md).

## O que foi realizado (adaptações da Nyrx, documentadas no próprio notebook)
- Troca completa da área de estudo de POA para Blumenau: filtros, código de UF e saídas.
- *Fallback* da malha IBGE (do arquivo nacional para o de SC).
- Redundância na aquisição do relevo: **ANADEM** como fonte principal e
  **Copernicus DEM** como alternativa automática.
- Tratamento de falha na inicialização do WhiteboxTools e correção do parâmetro
  (`dem=` → `i=`) em `d8_flow_accumulation`.
- Visualização estática (contextily), mapa interativo (Folium) e 3D (Plotly).
- Classificação do HAND em ALTA (≤ 3 m, leito e baixios), MÉDIA (3–10 m,
  várzeas), BAIXA (10–25 m, terraços) e muito baixa (> 25 m), com recorte pela
  área de contribuição.
- Dois relatórios: um sobre bibliotecas, dados e fluxo, comparando POA e
  Blumenau; outro de estudo conceitual dos dados.

## Metodologia e procedimentos
IBGE e ANA → área de contribuição (união das ottobacias) → DEM recortado →
`fill_depressions` → `d8_pointer` → `d8_flow_accumulation` → `extract_streams`
→ `elevation_above_stream` (HAND) → classes → mapa.

## Código, dados e reprodução
| Item | Versionado? |
|---|---|
| Notebooks, `requirements.txt`, gpkg de limites e ottobacias, figuras, mapa HTML | Sim |
| `outputs_dem/dem_contrib_clipped.tif`, `outputs_hand/hand.tif`, malha IBGE completa (cerca de 450 MB) | **Não** (ver [dados-e-licencas.md](../../docs/dados-e-licencas.md#preparação-local-para-reproduzir-a-fase-6)) |

Procedimento: [reprodutibilidade.md](../../docs/reprodutibilidade.md#2-fase-6-hand-fases06-suscetibilidade-handhand).

## Resultados e evidências
| Evidência | Origem |
|---|---|
| [`fig01_ottobacias_blumenau.png`](hand/outputs_dem/fig01_ottobacias_blumenau.png), [`fig02_dem_blumenau.png`](hand/outputs_dem/fig02_dem_blumenau.png) | Entrega original |
| [Mapa de suscetibilidade, **reprodução** 2026-12-15](evidencias/mapa-suscetibilidade-blumenau-reproducao-2026-12-15.png) | Gerado a partir do `hand.tif` original. O mapa final entregue não estava no acervo |
| [HAND corrigido × entregue (2026-12)](experimentos/README.md) | Reprocessamento com NoData corrigido; tabela de classes e figura comparativa |
| [Notebook de reprodução executado](evidencias/reproducao-celulas-selecionadas-2026-12-15.ipynb) | Células 8, 11, 14, 17, 28 e 29; `hand.tif` idêntico pixel a pixel (2809 × 1202, EPSG:4326) |

## Interpretação
- As classes ALTA e MÉDIA se concentram ao longo do Itajaí-Açu e dos afluentes,
  como se espera em um relevo de vales encaixados (rede **dendrítica**). Em POA,
  a planície é lacustre e a influência do Guaíba é ampla.
- **HAND mede suscetibilidade**, uma propensão estática dada pelo relevo. Ele não
  considera chuva, nível do rio, exposição ou vulnerabilidade. Por isso entra
  como **um** fator no motor da PoC.

## Revisão técnica: artefato de NoData (erro comum)
O DEM recortado declara NoData = −32768, mas os 1.168.527 pixels fora da bacia
valem **−9999** (o NoData da fonte). O WhiteboxTools os trata como terreno muito
baixo.

Em 2026-12 o HAND foi **reprocessado com o NoData corrigido**, e o pipeline foi
conferido: com o DEM original, ele reproduz o `hand.tif` entregue pixel a pixel.
Ver o [experimento](experimentos/README.md). Dentro da área de contribuição
(recorte do mapa final):

| | Entregue | Corrigido |
|---|---|---|
| Classe ALTA (≤ 3 m) | 10,63 % | 10,61 % |
| Pixels que mudam de classe | — | 1.723 (0,086 %), todos na borda |
| HAND máximo | 10.648 m (3.710 px > 1.000 m) | 849 m |

> **Retificação (2026-12):** a versão anterior desta seção afirmava que o
> artefato elevava a classe ALTA de 10,6 % para 11,6 % e criava manchas nas
> bordas nordeste e leste do mapa final. Os 11,6 % foram medidos **sem o recorte
> pela bacia**. Os 26.664 pixels falsos de HAND ≈ 0 ficam **todos fora** do
> polígono, e as manchas a nordeste e a leste **persistem** no HAND corrigido.
> Elas indicam relevo baixo e plano, em parte ampliado pelo preenchimento de
> depressões. O artefato importa para quem usa o `hand.tif` **sem recorte** (como
> o `export_hand_json.py` da PoC). O resultado original continua preservado.

A correção (declarar o NoData da fonte no recorte) já aparece no script da PoC e
no notebook do MVP. Ver
[R9](../../docs/revisao-tecnica.md#r9-artefato-hand-valor-9999-não-tratado-como-nodata-fase-6).

## Dificuldades, limitações e soluções
| Dificuldade ou limitação | Solução ou situação |
|---|---|
| `TypeError` no Whitebox (`dem=`) | Parâmetro corrigido para `i=` |
| Indisponibilidade de serviços (IBGE, ANADEM) | *Fallbacks* automáticos |
| Notebook de teste interrompido (FillDepressions 8 %) | Substituído pela versão RAPIDO |
| Origem exata do DEM (ANADEM ou Copernicus) | **Pendente** ([R14](../../docs/revisao-tecnica.md#r14-origem-do-dem-usado-na-fase-6-e-na-poc)) |
| Limiares 3/10/25 m sem calibração local | Limitação. Plano de validação com cheias históricas em [experimentos/validacao-com-cheias-historicas.md](experimentos/validacao-com-cheias-historicas.md) (não executado: sem dados no acervo) |
| O relatório não tem a "Etapa 2" nem conclusão | Registrado |
| O notebook contém links para documentos pessoais no Google Docs | Mantidos como estavam. Revisão de acesso pendente ([dados-e-licencas](../../docs/dados-e-licencas.md#4-revisão-de-privacidade-2026-12-15)) |

## Aprendizados
- Ler e adaptar código de terceiros.
- Lidar com APIs públicas instáveis.
- Perceber que um "pequeno" detalhe de NoData muda o resultado. Validar a saída
  é parte do método.

## Relação com outras fases
É o **insumo central da PoC**: `hand.tif` → `export_hand_json.py` →
`hand_metrics.json` → motor de risco. Também é a base conceitual da camada HAND do MVP.

## Material dos orientadores (local, não versionado)
`material-orientadores/`: e-mail e enunciado, e o código-base de POA com versões
anteriores e dados (cerca de 1,2 GB).

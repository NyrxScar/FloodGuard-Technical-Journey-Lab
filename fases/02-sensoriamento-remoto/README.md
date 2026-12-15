# Fase 2: Sensoriamento remoto aplicado às enchentes do RS

| | |
|---|---|
| **Período** | até 28/11/2025 |
| **Status** | **Executado**: dois mapas e comentário técnico entregues; o script GEE e o projeto QGIS não estão no acervo |
| **Autoria** | Entrega: Nyrx. Enunciado e shapefile da área: orientadores |
| **Entrega** | [`entrega/fase-2-mapas-porto-alegre-sentinel-2.pdf`](entrega/fase-2-mapas-porto-alegre-sentinel-2.pdf) |

## Contexto e problema
Em maio de 2024, Porto Alegre teve a maior enchente de sua história. Imagens de
satélite feitas antes e depois do evento permitem ver a extensão da inundação
sem depender de levantamentos em campo, o que importa quando o acesso ao local
é difícil.

## Objetivos
- Instalar e aprender o básico do QGIS e do Google Earth Engine (GEE).
- Baixar duas cenas Sentinel-2 da mesma área (01/04/2024 e 06–08/05/2024) em RGB (B04, B03, B02).
- Produzir dois mapas com título, legenda, escala, norte, fonte e data.
- Escrever um comentário técnico de 5 a 10 linhas.
- Opcional: calcular o NDWI com B03 e B08.

## Conceitos e tecnologias
Resolução espacial, espectral e temporal; bandas do Sentinel-2; composição de
cor verdadeira; elementos cartográficos; QGIS e GEE.
Ver [tutorial de sensoriamento remoto](../../materiais-educacionais/tutoriais/01-sensoriamento-remoto-sentinel-2.md).

## O que foi realizado
- Dois mapas de Porto Alegre, de 01/04/2024 e 06–08/05/2024, em composição RGB.
- Comentário técnico apontando a expansão das áreas alagadas na orla, nas ilhas
  do Delta do Jacuí e perto do Centro Histórico. A água aparece com reflectância
  mais escura, e as áreas urbanas mudam de padrão por causa da água com sedimentos.

## Metodologia e procedimentos
Busca e recorte das cenas no GEE, conforme o enunciado, e composição dos mapas no QGIS.
O script de recorte e exportação **não foi preservado no acervo**.

## Resultados, evidências e interpretação
- **Evidência:** o PDF com os dois mapas.
- **Interpretação:** a comparação visual RGB mostra a cheia, mas é **qualitativa**.
  Ela não mede a área inundada. Um índice de água, como o NDWI, permitiria
  quantificar e limiarizar.

## Dificuldades, limitações e soluções
| Limitação | Situação |
|---|---|
| O script GEE e o projeto QGIS não estão no acervo | Lacuna permanente. Não é possível reproduzir os mapas exatamente iguais |
| O título do primeiro mapa aparece cortado no PDF | Registrado; o original não foi editado |
| NDWI opcional não realizado | Proposto como exercício ([exercícios](../../materiais-educacionais/exercicios.md#fase-2-sensoriamento-remoto)) |
| A composição RGB é sensível a nuvens | O Sentinel-1 (SAR) supera esse limite e foi proposto na Fase 4 |

## Aprendizados
Fluxo completo de busca, recorte, composição e layout cartográfico. Primeira
percepção do limite da análise visual, que levou à abordagem quantitativa da Fase 5.

## Relação com outras fases
- Antecede a **Fase 5** (índices espectrais) e a **Fase 4** (Sentinel-1/2 na arquitetura).
- Porto Alegre volta como **região-base** do código HAND da **Fase 6**.

## Material dos orientadores (local, não versionado)
`material-orientadores/fase-2-enunciado.txt`: enunciado, critérios de avaliação e
lista de vídeos e cursos. As referências públicas estão em [referências](../../docs/referencias.md#documentação-técnica-oficial).

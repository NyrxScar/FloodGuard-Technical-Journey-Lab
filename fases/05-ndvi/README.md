# Fase 5: NDVI e relação com risco de inundação

| | |
|---|---|
| **Período** | 19/02–01/03/2026 |
| **Status** | **Executado**: análise GEE/geemap relatada; o notebook e o mapa NDVI não estão no acervo |
| **Avaliação** | "Concluída acima do esperado, com notório artefato" (2 pts) |
| **Autoria** | Nyrx, sobre o script-base fornecido |
| **Entrega** | [`entrega/relatorio-ndvi-semana-5.pdf`](entrega/relatorio-ndvi-semana-5.pdf) (8 páginas) |

## Contexto e problema
A cobertura vegetal afeta a infiltração e o escoamento. O NDVI é uma forma
barata e repetível de medir essa cobertura por satélite.

## Objetivos
1. Analisar o script-base de NDVI.
2. Replicá-lo em uma nova região, São Paulo em setembro de 2024.
3. Relacionar o NDVI ao risco de inundação.

## Conceitos e tecnologias
NDVI = (NIR − RED) / (NIR + RED); bandas B08 e B04 do Sentinel-2; histograma;
Google Earth Engine e geemap.
Ver [tutorial NDVI e histogramas](../../materiais-educacionais/tutoriais/02-ndvi-e-histogramas.md).

## O que foi realizado
- **Etapa 1:** explicação física do índice e do significado de −1, 0 e +1, com
  base em Rouse, Jensen e Ponzoni.
- **Etapa 2:** histograma de São Paulo, descrito como multimodal (picos em
  0–0,25 e 0,62–0,75), e comparação com a região do script-base.
- **Etapa 3:** relação entre vegetação, infiltração e inundação, com proposta de
  integrar o NDVI a um índice composto de risco.

## Resultados, evidências e interpretação
- **Feedback técnico:** destacou a clareza didática, o uso de geemap e o nexo
  entre vegetação e infiltração. Sugeriu (a) um mapa de "Zonas de Atenção" com
  NDVI e declividade e (b) **converter limiares em *triggers*** (por exemplo:
  NDVI < 0,2 e chuva prevista > 50 mm → alerta).
- **Revisão técnica (2026-12)**, ver [R12](../../docs/revisao-tecnica.md#r12-relatório-ndvi-fase-5):
  - O eixo vertical do histograma, rotulado "Densidade", é uma **densidade de
    probabilidade** (histograma normalizado, como `density=True` no matplotlib),
    não "milhares de pixels". O próprio rótulo indica isso, e uma escala
    de 0 a 2 não serve como contagem para um município inteiro. Os valores 2,0, 0,7 e 0,25 são densidades, e a área
    sob a curva vale 1.
  - A "primeira região" do script-base não foi identificada no relatório.
  - O mapa NDVI de São Paulo não está anexado.
  - Essas observações **não alteram** a conclusão qualitativa: a distribuição de
    São Paulo é mais heterogênea.

### Impacto da leitura "densidade = milhares de pixels" (aprofundamento 2026-12)

| Afirmação do relatório | Continua válida? | Por quê |
|---|---|---|
| "A maior concentração está entre 0,0 e 0,25" | **Sim** | Com barras de mesma largura, a altura da densidade é proporcional à contagem. A **ordem** entre as barras não muda |
| "Predomínio de vegetação rala" | **Sim, com ressalva** | A forma da distribuição está certa. Mas "predomínio" deveria vir com a fração, que é **altura × largura da barra**: 2,0 × 0,05 ≈ 10 % por barra, se a largura for 0,05. A largura não aparece no PDF, então a fração exata não pode ser recuperada |
| "Frequência em escala de milhares de pixels" | **Não** | É densidade de probabilidade. Um município com milhões de pixels de 10 m não caberia numa escala de 0 a 2 mil |
| "Valores negativos têm contagem < 0,25" | **Não, como contagem** | 0,25 é densidade. Com largura de 0,05, isso equivale a cerca de 1,25 % dos pixels **por barra**. Somadas, as barras negativas podem representar uma área relevante (rios e represas) |
| Comparar o histograma de São Paulo com o da primeira região | **Sim, e só com densidade** | A densidade normaliza pelo número de pixels, então regiões de tamanhos diferentes ficam comparáveis. Com contagens brutas, a região maior pareceria "ter mais vegetação" só por ser maior |

**Consequência prática:** o erro não muda o diagnóstico qualitativo, mas
impediria transformar o histograma em números para um *trigger* (por exemplo,
"se mais de 30 % da área tiver NDVI < 0,2..."). Para isso, a fração precisa ser
calculada **diretamente** (`np.mean(ndvi < 0.2)`), e não lida da altura do
gráfico. O [exemplo executável](../../materiais-educacionais/exemplos/ndvi_sintetico.py)
mostra os dois cálculos e confere que coincidem.

## Dificuldades, limitações e soluções
| Limitação | Situação |
|---|---|
| O notebook GEE/geemap não está no acervo | Lacuna permanente. O tutorial reproduz o **método** com dados sintéticos, com execução testada ([`ndvi_sintetico.py`](../../materiais-educacionais/exemplos/ndvi_sintetico.py)) |
| Leitura do eixo de densidade | Explicada no tutorial, com um exemplo numérico |
| O NDVI é um indicador indireto de risco | Registrado; ele entra como fator de exposição/vulnerabilidade, não como perigo |

## Aprendizados
Do mapa à estatística. A sugestão de *trigger* do feedback se tornou o raciocínio
das regras explicáveis do motor de risco da PoC.

## Relação com outras fases
Fase 2 (bandas) → **Fase 5** → Fase 6 (suscetibilidade pelo relevo) e PoC (limiar → alerta).

## Material dos orientadores (local, não versionado)
`material-orientadores/semana-5-enunciado-ndvi.docx` e `material-orientadores/email-entrega-e-feedback-semana-5.txt`.

## Referências
[Rouse 1973; Tucker 1979; Jensen; Ponzoni; Tucci; ANA](../../docs/referencias.md#livros-e-referências-nacionais-citados-nas-entregas).

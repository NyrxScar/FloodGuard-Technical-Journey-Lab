# Fase 4: Setup técnico integrado

| | |
|---|---|
| **Período** | 05–15/02/2026 |
| **Status** | **Proposto**: arquitetura documentada em formato de artigo; nada implementado nesta fase |
| **Avaliação** | "Concluída acima do esperado com notório artefato" (2 pts) |
| **Autoria** | Nyrx |
| **Entrega** | [`entrega/anexo-1-setup-tecnico-integrado-sbc.pdf`](entrega/anexo-1-setup-tecnico-integrado-sbc.pdf) (11 páginas, modelo SBC) |

## Contexto e problema
O enunciado pedia que se estruturasse um sistema tecnológico para o Americas
TechGuard, cobrindo problema, objetivo, setup técnico, arquitetura,
justificativas, evolução e escalabilidade, em 2 a 4 páginas.

## Objetivos
Propor um setup integrado para monitorar enchentes e deslizamentos no Sul do
Brasil e apoiar decisões sobre eles.

## Conceitos e tecnologias propostos
Sentinel-1 (SAR) e Sentinel-2; SRTM; QGIS (declividade, uso do solo,
suscetibilidade); sensores locais via LoRa/Meshtastic; PostgreSQL/PostGIS;
dashboards; mitigação com **ecovasos biodegradáveis** de bioplástico para
reflorestamento (ligação com o [projeto FEBRACE](../../complementares/febrace-bioplastico/README.md),
enviado como Anexo 2).

## O que foi realizado
Artigo com introdução, referencial, objetivos, metodologia, arquitetura,
resultados esperados e referências. Ele funciona como a **planta conceitual** de
tudo o que vem depois.

## Resultados, evidências e interpretação
- **Pontos positivos do feedback:** aprofundamento técnico elevado, abordagem
  sistêmica e estrutura de artigo.
- **Oportunidades apontadas:** extrapolou a extensão pedida; tem repetição e
  linguagem excessivamente formal; **faltou um esquema visual do fluxo**; cita o
  ChatGPT nas fontes sem necessidade.
- **Do proposto ao feito:** PostGIS e dashboards foram implementados depois, no
  **MVP coletivo**. Sensores LoRa reais e ecovasos **não foram implementados**.

## Dificuldades, limitações e soluções
| Crítica ou limitação | Resposta no portfólio |
|---|---|
| Sem diagrama | Diagramas criados em [arquitetura-geral.md](../../docs/arquitetura-geral.md), com data posterior |
| Extensão excessiva | Registrado como aprendizado de comunicação executiva |
| ChatGPT como fonte | Mantido no original por transparência ([nota](../../docs/referencias.md#nota-sobre-ferramentas-de-ia)) |

## Aprendizados
Pensamento sistêmico, do dado ao alerta. Também a importância de sintetizar e
visualizar a arquitetura para leitores técnicos.

## Relação com outras fases
Sintetiza as Fases 2 e 3 e antecipa a 6 (suscetibilidade), a 8 (comunicação) e o MVP (PostGIS, painéis).

## Material educacional
[Do problema à arquitetura](../../materiais-educacionais/tutoriais/07-do-problema-a-arquitetura.md).

## Material dos orientadores (local, não versionado)
`material-orientadores/semana-4-como-estruturar-um-sistema-tecnologico.docx` e
`material-orientadores/email-entrega-e-feedback-semana-4.txt`, de onde vêm os trechos de feedback citados acima.

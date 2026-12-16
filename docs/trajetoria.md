# Trajetória: da fundamentação à incubação

Este documento reconstrói a sequência de aprendizagem e desenvolvimento **a partir
das evidências do acervo**. As datas vêm dos enunciados. Quando uma data é
inferida, isso está indicado.

## 1. Linha do tempo

```mermaid
timeline
    title Americas TechGuard / FloodGuard
    section Bolsa 100K (UniSENAI · ISI-SE · Florida Tech)
        nov 2025 : Fase 1 · escolha de eixo (QGIS, SAR)
                 : Fase 2 · Sentinel-2 em Porto Alegre (QGIS/GEE)
        dez 2025–jan 2026 (inferido) : Fase 3 · Meshtastic, LoRa, mesh (UniMesh)
        fev 2026 : Fase 4 · setup técnico integrado (artigo SBC)
                 : Fase 5 · NDVI e relação com inundação
        mai–jun 2026 : Fase 6 · HAND, suscetibilidade em Blumenau
        jun–jul 2026 : Fase 7 · U-RNN, nowcasting (inferência em CPU)
        jul 2026 : Fase 8 · LoRa/Meshtastic, JSON e alertas
        jul–ago 2026 : Entrega final · PoC individual + apresentação
    section Continuidade
        após ago 2026 : MVP FloodGuard (equipe liderada por Nyrx)
                      : Programa de incubação Inova SENAI (etapa final)
```

| Unidade | Período (enunciado) | Avaliação registrada |
|---|---|---|
| Fase 1 | até 21/11/2025 | — |
| Fase 2 | até 28/11/2025 | — |
| Fase 3 | sem data no acervo (dez/2025–jan/2026, inferido pela ordem) | — |
| Fase 4 | 05–15/02/2026 | "Concluída acima do esperado com notório artefato" (2 pts) |
| Fase 5 | 19/02–01/03/2026 | "Concluída acima do esperado com notório artefato" (2 pts) |
| Fase 6 | 26/05–09/06/2026 | Feedback não está no acervo |
| Fase 7 | 20/06–04/07/2026 | "Concluída dentro do esperado" (1 pt), com trilha de aprendizagem em 10 passos |
| Fase 8 | 08–18/07/2026 | Artefato e feedback específicos não estão no acervo |
| PoC individual | 20/07–06/08/2026 | Feedback da apresentação individual ("Nelumbo HydroGuard") |
| Continuidade | posterior | MVP coletivo; incubação Inova SENAI até a etapa final (informado pela responsável) |

O plano de trabalho previa término em 01/05/2026. As atividades seguiram até agosto
de 2026 (ver [revisão R13](revisao-tecnica.md#r13-período-da-bolsa--datas-das-atividades)).

## 2. Como as atividades se conectam

```mermaid
flowchart LR
    F1["01 Fundamentação<br/>eixo: QGIS e SAR"] --> F2["02 Sentinel-2<br/>antes/depois POA"]
    F2 --> F5["05 NDVI<br/>índice + histograma"]
    F5 --> F6["06 HAND<br/>suscetibilidade Blumenau"]
    F3["03 UniMesh<br/>LoRa, mesh, Meshtastic"] --> F4["04 Setup técnico<br/>arquitetura integrada"]
    F2 --> F4
    F4 -. "planta da solução" .-> POC
    F6 -- "hand.tif → hand_metrics.json" --> POC["PoC individual<br/>telemetria JSON + HAND + motor de risco"]
    F3 --> F8["08 LoRa / JSON"]
    F8 --> POC
    F5 -. "feedback: limiar → alerta" .-> POC
    F7["07 U-RNN<br/>nowcasting"] -. "roadmap (não integrado)" .-> POC
    POC --> MVP["MVP FloodGuard<br/>coletivo"]
    MVP --> INC["Incubação<br/>Inova SENAI"]
```

Linha contínua: dependência comprovada por arquivos. Linha tracejada: influência
conceitual registrada em texto (enunciado, feedback ou roadmap).

## 3. Evolução do conhecimento

1. **Do visual ao quantitativo.** Comparação visual RGB (Fase 2), depois índice
   espectral com estatística (Fase 5), depois modelo hidrológico derivado do relevo
   (Fase 6).
2. **Da ferramenta gráfica ao pipeline em código.** QGIS e GEE (Fase 2), depois
   GEE/geemap em Python (Fase 5), depois um pipeline Python completo com
   WhiteboxTools, GeoPandas e APIs públicas (Fase 6), depois um script de produção
   com logs e fallbacks (`gis/calculoHandInteiro.py`, PoC).
3. **Do conceito de rede à estrutura de mensagem.** Perguntas conceituais sobre
   LoRa e mesh (Fase 3), depois uma rede mesh proposta na arquitetura (Fase 4),
   depois um contrato JSON validado, estados de rede e compactação de payload (PoC).
4. **Do mapa ao alerta.** O feedback da Fase 5 sugeriu transformar limiares em
   *triggers* ("se NDVI < 0,2 e chuva > 50 mm, emitir alerta"). Esse raciocínio
   aparece na PoC como regras explicáveis que combinam nível d'água e classe HAND.
5. **Correção técnica ao longo do caminho.** O notebook da Fase 6 tinha um artefato
   de NoData. O script da PoC recorta o DEM preservando o NoData da fonte, e os
   números são consistentes com o artefato corrigido ([R9](revisao-tecnica.md#r9-artefato-hand-valor-9999-não-tratado-como-nodata-fase-6)).
6. **Da reprodução à crítica.** Na Fase 7 a reprodução do U-RNN foi fiel, mas pouco
   autoral (observação do orientador). A PoC seguinte é integralmente autoral.

## 4. Status de cada unidade

Escala: Proposto → Estudado → Iniciado → Executado → Implementado → Testado →
Validado. Os critérios estão no [README raiz](../README.md#legenda-de-status).

| Unidade | Status mais alto comprovado | Evidência |
|---|---|---|
| 01 | **Estudado** (parcial) | Texto de 1 página com escolha de eixo; não há fundamentação técnica escrita |
| 02 | **Executado** | 2 mapas no PDF; o script GEE não está no acervo |
| 03 | **Estudado** | Respostas às 7 perguntas; nenhum hardware ou código |
| 04 | **Proposto** (arquitetura documentada) | Artigo SBC; nada implementado nesta fase |
| 05 | **Executado** | Histograma de São Paulo no relatório; o notebook e o mapa não estão no acervo |
| 06 | **Implementado e reexecutado** | Notebook adaptado; `hand.tif` regenerado idêntico em 2026-12-15 |
| 07 | **Executado** (reprodução de inferência) | Métricas reproduzidas exatamente em 2026-12-15 |
| 08 | **Proposto** (enunciado) | Os requisitos foram atendidos depois, na PoC |
| PoC | **Implementado e testado** | 61 testes automatizados (63 após a etapa 2026-12); execução ponta a ponta |
| MVP | **Implementado e testado** (coletivo) | 106 testes de backend (85 até 2026-12-15; motor v2 em 2026-12-16) + 50 de frontend + build + smoke test da API |
| Qualquer unidade | **Não validado** | Nenhum teste de campo, com hardware ou com a Defesa Civil |

## 5. Lacunas que permanecem

- Fase 2: script do Google Earth Engine e projeto QGIS.
- Fase 5: notebook NDVI e mapa NDVI.
- Fase 6: feedback dos orientadores.
- Fase 8: artefato específico.
- Origem exata do DEM.

A responsável informou que **todo o material disponível já está no acervo**. Essas
lacunas são permanentes e estão registradas como tal; nenhuma foi reconstruída
como se fosse original.

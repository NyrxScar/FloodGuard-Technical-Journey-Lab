# Diagnóstico inicial do acervo (2026-12-15)

Este é o registro do diagnóstico feito **antes** da reorganização. Na época, os
arquivos estavam na raiz, em pastas como `Fase 1/`, `fASE 3/`, `F6/`,
`...PoC--Min_Poc/` e `MVP/FloodGuard-main/`. A correspondência entre os caminhos
antigos e os atuais está em [historico-de-organizacao.md](historico-de-organizacao.md).
A seção 7 traz as correções e respostas recebidas depois.

## 1. Visão geral

| Item | Valor |
|---|---|
| Arquivos | 405, dos quais 90 são do dataset UrbanFlood24 Lite |
| Tamanho | 1,9 GB; cerca de 1,6 GB estão em 5 arquivos geoespaciais |
| Período | 03/11/2025 (plano de bolsa) até ago/2026 (PoC). O MVP é posterior |
| Contexto | Bolsa UniSENAI (Edital 36/2025), programa *100K Strong in the Americas*, com ISI-SE e Florida Tech |
| Unidades | 8 fases, 1 PoC individual, 1 MVP coletivo e material complementar |

## 2. Inventário por grupo

| Grupo | Natureza | Situação no diagnóstico |
|---|---|---|
| Enunciados das fases 1–8 (`.txt`, `.docx`, `.pdf`, `.eml`) | Material dos orientadores | Terceiros: não publicar sem autorização |
| Plano de trabalho da bolsa | Material institucional | **Contém CPF e e-mail**: manter fora do repositório |
| Fase 1: entrega de 1 página | Escolha de eixo | Não há fundamentação técnica escrita |
| Fase 2: PDF com 2 mapas | Entrega | Faltam script GEE e projeto QGIS; título cortado; NDWI não feito |
| Fase 3: respostas (`.md`/`.pdf`) e apostila UniMESH | Entrega e material de apoio | Fase identificada a partir do conteúdo; datas não constam |
| Fase 4: artigo SBC (11 p.) | Entrega | 2 pts; críticas: texto longo, sem diagrama, cita o ChatGPT como fonte |
| Fase 5: relatório NDVI (8 p.) | Entrega | Notebook e mapa ausentes; eixo "Densidade" lido como contagem |
| Fase 6: notebooks, gpkg, `hand.tif`, 2 relatórios PDF | Entrega + código-base do orientador | O notebook final está sem saídas; um caminho local de terceiro aparece no notebook de teste; arquivos acima de 100 MB |
| Fase 7: README autoral + repositório U-RNN (MIT) + dataset + checkpoint | Reprodução | As métricas do `.xlsx` conferem com o README |
| Fase 8: enunciado e um "feedback" | Enunciado | O "feedback" é da **apresentação final** ("Nelumbo HydroGuard"), não do artefato da Fase 8 |
| PoC (`IOT/`, `gis/`, `data/`) | Entrega final individual | Executada com sucesso; não tinha testes automatizados |
| MVP (monorepo FastAPI/React/PostGIS) | Continuidade coletiva | 85 + 50 testes passando; documentação desatualizada |
| Cultura (semanas 4 e 5), FEBRACE 2024 | Complementares | FEBRACE em coautoria |

## 3. Contradições encontradas

| # | Onde | Problema | Tratamento |
|---|---|---|---|
| 1 | README do U-RNN × `ConvRNN.py` | O README diz `.cuda()` → `.cpu()`, mas a linha 136 mantém `.cuda()` | [R2](revisao-tecnica.md#r2-readme--código-cuda--cpu-u-rnn) |
| 2 | README do U-RNN | "R² = 98,9 % de precisão" | [R1](revisao-tecnica.md#r1-r²-interpretado-como-precisão-u-rnn) |
| 3 | README do U-RNN | Passos interpretados como minutos | [R3](revisao-tecnica.md#r3-passos-temporais-do-urbanflood24-lite) |
| 4 | README da PoC | "Failover automático" × rótulos determinísticos | [R4](revisao-tecnica.md#r4-failover-automático-lorawan--meshtastic-com-debounce-poc) |
| 5 | README da PoC | O diferencial do HAND não aparece na demonstração | [R5](revisao-tecnica.md#r5-regras-do-motor-de-risco-da-poc-e-demonstração) |
| 6 | `docs/autoria-licenca.md` do MVP | Diz que o repositório da Nyrx "não tem código" | [autoria](autoria-e-creditos.md#3-continuidade-do-projeto-mvp-floodguard-coletivo) |
| 7 | Documentação do MVP | Diz 67 testes e 8 telas; o código tem 85 + 50 testes e 11 rotas | [R8](revisao-tecnica.md#r8-documentação-desatualizada-do-mvp) |
| 8 | Plano × acervo | O plano termina em 01/05/2026; as atividades vão até ago/2026 | [R13](revisao-tecnica.md#r13-período-da-bolsa--datas-das-atividades) |
| 9 | Feedback da apresentação × MVP | O feedback cita Node/Express; o MVP usa FastAPI | O feedback se refere à **PoC e à sua arquitetura-alvo**, não ao MVP |
| 10 | Relatório da Fase 5 | Região-base não identificada; leitura da densidade | [R12](revisao-tecnica.md#r12-relatório-ndvi-fase-5) |

## 4. Lacunas priorizadas (como diagnosticadas)

| Prioridade | Lacuna | Situação após a organização |
|---|---|---|
| P0 | Autoria da Nyrx no MVP | Liderança informada pela responsável; o detalhamento por arquivo fica pendente com a equipe ([autoria](autoria-e-creditos.md)) |
| P0 | Dados pessoais | O plano com CPF foi para `_privado-local/` (não versionado). O caminho de terceiro foi redigido. Ainda pendente: o e-mail pessoal nos PDFs ([dados-e-licencas](dados-e-licencas.md#4-revisão-de-privacidade-2026-12-15)) |
| P0 | Arquivos acima de 100 MB | Ficam fora do versionamento via `.gitignore`, com o procedimento de obtenção documentado |
| P0 | Licenças de terceiros | Inventariadas; os enunciados ficam fora do versionamento |
| P1 | Fundamentação da Fase 1 | Fundamentos escritos agora, **identificados como posteriores** ([materiais-educacionais](../materiais-educacionais/README.md)) |
| P1 | Script GEE (Fase 2) e notebook NDVI (Fase 5) | **Lacunas permanentes** (a responsável informou que não há outros materiais) |
| P1 | Artefato da Fase 8 | Lacuna permanente; os requisitos foram atendidos depois, pela PoC |
| P1 | Mapa final da Fase 6 | **Regenerado** do `hand.tif` original, sem alterá-lo, e identificado como reprodução |
| P1 | README por unidade | Criados |
| P2 | Testes na PoC | 61 testes criados |
| P2 | Erratas do U-RNN | Nota adicionada no topo do README entregue; o texto original foi mantido |
| P2 | Perigo × exposição × vulnerabilidade | Documentado como limitação e próximo passo ([R11](revisao-tecnica.md#r11-suscetibilidade--perigo--exposição--vulnerabilidade--risco)) |
| P2 | Diagrama de arquitetura | [arquitetura-geral.md](arquitetura-geral.md) |
| P3 | Glossário, referências, trilha didática | Criados |

## 5. Dimensão técnica (avaliação no diagnóstico)

| Unidade | Profundidade | Reprodutível | Autoria |
|---|---|---|---|
| Fase 2 | Básica (cartografia) | Não (sem script) | Nyrx |
| Fase 4 | Alta (conceitual) | Não se aplica | Nyrx |
| Fase 5 | Média | Não (sem notebook) | Nyrx, sobre script-base |
| Fase 6 | Alta: pipeline hidrológico com fallbacks | Parcial: **reproduzido** em 2026-12-15 | Nyrx, sobre código-base do orientador |
| Fase 7 | Média: reprodução de inferência | Sim: **reproduzido** em 2026-12-15 | Upstream, com adaptações da Nyrx |
| PoC | Boa: contrato, KDTree, contingência | Sim, com testes | Nyrx |
| MVP | Alta | Sim, exceto o banco | Coletivo |

## 6. Dimensão profissional

| Competência | Evidência |
|---|---|
| Aprendizagem autônoma | U-RNN adaptado para CPU sem GPU, com guia próprio (Fase 7) |
| Resolução de problemas | Fase 6: correção do parâmetro do Whitebox (`dem=` → `i=`) e fallbacks IBGE BR→SC e ANADEM→Copernicus |
| Raciocínio analítico | Fase 6: POA (lacustre) × Blumenau (dendrítico); suscetibilidade × risco |
| Pensamento sistêmico | Arquitetura da Fase 4 e cadeia sensor → HAND → risco → alerta na PoC |
| Desenvolvimento | `TelemetryValidator`, `PayloadCompactor`, `RiskEngine` com KDTree em UTM |
| Liderança e comunicação | Mobilização da equipe do MVP; incubação Inova SENAI; feedback da banca sobre clareza e tradução técnica |

## 7. Adendo: respostas recebidas e correções do diagnóstico

1. **Fase 3** é o estudo de Meshtastic/LoRa/Mesh para a rede UniMesh. A apostila
   UniMESH **pode ser publicada**. As datas continuam sem registro (inferidas
   como dez/2025–jan/2026).
2. **A entrega oficial da bolsa foi a PoC individual.** O MVP é continuidade
   posterior e coletiva, liderada por Nyrx, com Pedro Zanette, Pedro Silva e João
   Benvenutti, e levada ao programa de incubação Inova SENAI até a etapa final.
3. **FEBRACE** pode entrar no portfólio, com autorização da coautora.
4. **Todo o material disponível já está no acervo.** As ausências são lacunas
   permanentes.
5. **Dados geoespaciais grandes não são versionados.**
6. **Correção.** As pastas `gis/outputs_*` citadas no README da PoC **não são uma
   falha**: o `.gitignore` original da PoC as ignora de propósito (ver
   [R7](revisao-tecnica.md#r7-referências-a-arquivos-inexistentes-poc)).
7. **Correção.** O "feedback" da pasta da Fase 8 é o feedback da apresentação
   individual final. Ele foi movido para `entrega-final/` (não versionado, por ser
   material dos orientadores).
8. **Correção.** O diagnóstico dizia "não executado" para o notebook HAND e o
   U-RNN. Os dois foram **reexecutados depois**, e a reexecução revelou o
   artefato de NoData ([R9](revisao-tecnica.md#r9-artefato-hand-valor-9999-não-tratado-como-nodata-fase-6)).

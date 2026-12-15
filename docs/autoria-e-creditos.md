# Autoria, participação e créditos

Este documento separa com precisão o que foi produzido por Nyrx, o que foi
fornecido pelos orientadores, o que é código ou dado de terceiros e o que é
trabalho coletivo. A regra é simples: **nenhuma entrega coletiva é atribuída
exclusivamente a Nyrx** e **nenhum material fornecido é apresentado como autoral**.

## 1. Legenda

| Categoria | Significado |
|---|---|
| **Individual** | Produzido por Nyrx Oliveira de Aquino Farias |
| **Adaptação** | Nyrx modificou material de outra pessoa; o original é creditado |
| **Orientadores** | Enunciados, código-base, apostilas e feedbacks dos orientadores |
| **Terceiros** | Software, artigos, dados públicos de outras instituições ou autores |
| **Coletivo** | Desenvolvido em equipe; a autoria é compartilhada |
| **Portfólio** | Documentação, testes e reexecuções criados na organização do portfólio (2026-12) |

## 2. Matriz por unidade

| Unidade | Individual (Nyrx) | Adaptação (Nyrx sobre base de terceiros) | Orientadores | Terceiros |
|---|---|---|---|---|
| **01 Fundamentação** | Texto de escolha de eixo (1 p.) | — | Enunciado | — |
| **02 Sensoriamento remoto** | 2 mapas Sentinel-2 e comentário técnico | — | Enunciado e área de interesse | Imagens Sentinel-2 (Copernicus/ESA) |
| **03 UniMesh** | Respostas às 7 perguntas | — | Enunciado; **apostila UniMESH** (Prof. Lucas Moreira de Lacerda) | Docs Meshtastic, LoRa Alliance etc. (citados) |
| **04 Setup técnico** | Artigo no modelo SBC (proposta de arquitetura) | — | Enunciado e feedback | Referências bibliográficas |
| **05 NDVI** | Relatório técnico (São Paulo, set/2024) | Execução do script-base de NDVI (o notebook não está no acervo) | Enunciado, script-base e feedback | Sentinel-2, Google Earth Engine |
| **06 HAND** | Relatórios "Documentação Técnica" e "Entendimento dos dados"; figuras e mapa de Blumenau | Notebooks `Teste_HAND_MAPA_Nyrx` e `HAND_MAPA_BLUMENAU_Nyrx_RAPIDO` (adaptação para Blumenau, fallbacks, visualizações, comentários por bloco) | **Código-base HAND de Porto Alegre** (Prof. Alex Salazar), enunciado | WhiteboxTools, IBGE, ANA/SNIRH, Copernicus DEM |
| **07 U-RNN** | README de estudo, relatório de adaptações e guia CPU/Windows; leitura dos resultados | `configs/lite.yaml` (`use_checkpoint`, `num_workers`) e uma linha de `ConvRNN.py` (a portabilidade completa foi feita depois, no portfólio; ver seção 4) | Enunciado e feedback | **Repositório U-RNN** (Cao et al., MIT), UrbanFlood24 Lite, pesos pré-treinados |
| **08 LoRa/JSON** | — (artefato específico não está no acervo; ver [README da fase](../fases/08-integracao-lora-json/README.md)) | — | Enunciado | Artigos de referência |
| **Entrega final: PoC** | **Integralmente individual**: simulador IoT, validador, compactador, motor de risco, pipeline HAND em script, exportação JSON, README e arquitetura-alvo | O pipeline HAND deriva da metodologia do código-base da Fase 6 | Feedback da apresentação | Bibliotecas Python; dados IBGE/ANA/Copernicus |

## 3. Continuidade do projeto: MVP FloodGuard (coletivo)

O MVP FloodGuard é uma iniciativa **posterior à bolsa** e é **trabalho de equipe**.

| Pessoa | Participação |
|---|---|
| **Nyrx Oliveira de Aquino Farias** | **Idealização e liderança da iniciativa**: mobilização das pessoas, articulação da equipe e condução da proposta ao programa de incubação do **Inova SENAI**, que chegou à etapa final. Concepção "Nelumbo" apresentada à banca. As implementações do MVP são **coletivas** e não são atribuídas a ela individualmente |
| **Pedro Zanette** | Consolidação do monorepo; pipeline HAND (repositório `PedroZanette/Hand`); classificação em 4 níveis e payload UniMesh simulado (`americas-techguard-final-poc`) |
| **João Benvenutti** | Origem do padrão de motor de risco explicável, API e frontend (`techguard-sentinela`), reaproveitado sob acordo de equipe |
| **Pedro Silva** | Membro da equipe da continuidade do projeto |

**Fontes e divergências registradas:**

- A distribuição acima de liderança e participação foi **informada pela responsável pelo portfólio (2026-12)**.
- Quatro documentos da equipe (`autoria-licenca.md`, `resumo-executivo`, `relatorio-geral` e `plano-desenvolvimento-senai`) **não mencionam Pedro Silva**; o plano SENAI descreve a participação de Nyrx só como "participação no acordo de consolidação". As divergências estão na [nota de atualização](../continuidade-do-projeto/mvp-floodguard/docs/NOTA-DE-ATUALIZACAO-2026-12.md).
- [`mvp-floodguard/docs/autoria-licenca.md`](../continuidade-do-projeto/mvp-floodguard/docs/autoria-licenca.md) afirma que o repositório da PoC de Nyrx "não tem código". Isso vale apenas para a branch principal daquele repositório; o código está na branch `Min_Poc`, hoje em [`entrega-final/poc-individual/`](../entrega-final/poc-individual/).
- O documento da equipe foi preservado como está. A atualização cabe à equipe.
- A divisão de commits por pessoa **não pode ser verificada** neste acervo, porque o MVP chegou como cópia sem histórico Git.

## 4. Material criado na organização do portfólio (2026-12)

Os seguintes itens foram produzidos na organização e revisão do portfólio, com
apoio de assistente de IA (Claude Code) sob direção da responsável:

- READMEs das fases, da entrega final, da continuidade e dos complementares.
- Todos os documentos em `docs/` e todos os materiais em `materiais-educacionais/`.
- Testes automatizados da PoC: `entrega-final/poc-individual/tests/`.
- Evidências de reexecução em `*/evidencias/`.
- `scripts/verificar_portfolio.py` e o workflow de CI.

Nenhum resultado original foi alterado. As evidências de reexecução são marcadas
com a data `2026-12-15`.

### Etapa de aprimoramento (2026-12, segunda rodada)

Também com apoio de assistente de IA (Claude Code), sob direção da responsável:

- **Correções no código U-RNN entregue** (portabilidade CPU/GPU e `import git`
  opcional). São alterações **do portfólio**, não da entrega original; cada
  linha está marcada com `[2026-12]` no próprio código, e o original segue no
  histórico Git (commit `a23d1cb`).
- Harness de treinamento, baselines e experimentos da Fase 7
  (`fases/07-.../experimentos/`).
- Reprocessamento do HAND com NoData corrigido (`fases/06-.../experimentos/`).
- Demonstração do diferencial HAND (`entrega-final/demonstracoes/`) e 2 testes.
- Protótipo de failover, análise de sensibilidade do motor de risco do MVP e
  ConvGRU didático (`materiais-educacionais/exemplos/`).
- Documentos `docs/modelagem-de-risco.md`, `docs/comunicacao-failover.md` e
  `docs/relatorio-de-links.md`, além do tutorial U-RNN.

A análise de sensibilidade **lê** o código do MVP, que é coletivo, mas não o modifica.

## 5. Agradecimentos

**Orientadores:** Valério Piana, Lucas Lacerda, Alex Salazar, Milena e Fernando,
pela orientação técnica, pelos enunciados, pelos materiais de apoio e pelos
feedbacks detalhados que conduziram a trajetória.

**Colaboradores da continuidade do projeto:** Pedro Zanette, Pedro Silva e João
Benvenutti, pela construção coletiva do MVP FloodGuard e pela participação na
iniciativa de incubação do Inova SENAI.

**Instituições:** UniSENAI/SC, Instituto SENAI de Inovação em Sistemas Embarcados
(ISI-SE), Florida Institute of Technology e Programa *100K Strong in the Americas*.

**Coautoria do projeto FEBRACE:** Nicoly Silva de Castro. Orientação: Profa. Josiane
Aparecida de Liz Jones. Coorientação: João Paulo Broering.

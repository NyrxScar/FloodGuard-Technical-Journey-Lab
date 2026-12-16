# Histórico de organização do repositório

Este documento registra **toda** movimentação, renomeação, criação e alteração
feita ao transformar o acervo original em portfólio. Ele garante a
rastreabilidade entre cada arquivo original e seu local atual.

## 1. Proteção dos originais

| Item | Valor |
|---|---|
| Data da reorganização | 2026-12-15 |
| Commit de base | `daadcbd` (*Initial commit*: `LICENSE` e `README.md`) |
| Branch | `main` (nenhum commit, push ou publicação foi feito durante a reorganização) |
| Backup integral (fora do repositório) | `../backups/FloodGuard-Technical-Journey-Lab_backup_20261215-170217.tar.zst` (inclui `.git`) |
| Integridade do backup | SHA-256 do arquivo compactado + manifesto SHA-256 dos 405 arquivos; restauração de teste conferida (405/405 idênticos) |
| Conferência pós-movimentação | 403/403 arquivos movidos com SHA-256 idêntico ao do manifesto do backup |

Como os arquivos do acervo **não estavam versionados** (apenas `LICENSE` e
`README.md` estavam no commit inicial), a movimentação foi feita com `mv` e
registrada por script; o vínculo origem → destino é garantido por este
documento e pelo manifesto de hashes do backup.

## 2. Decisões de organização

1. **Fases → `fases/NN-tema/`** com subpastas conforme o conteúdo real de cada fase
   (`entrega/`, `relatorios/`, `hand/`, `repositorio-entregue/`, `evidencias/`).
2. **Material dos orientadores** (enunciados, e-mails, feedbacks, código-base) →
   `material-orientadores/` de cada unidade, **mantido localmente e ignorado pelo
   Git**: é texto/código de terceiros sem autorização explícita de redistribuição e
   contém e-mails e nomes de colegas. Os READMEs resumem esse material.
3. **Apostila UniMESH** e **relatório FEBRACE**: versionados (autorização confirmada
   pela responsável pelo portfólio).
4. **Entrega oficial da bolsa** (PoC individual) → `entrega-final/`; **continuidade
   posterior** (MVP coletivo) → `continuidade-do-projeto/`.
5. **Atividades de Línguas e Cultura e FEBRACE** → `complementares/` (não pertencem às
   oito fases técnicas).
6. **Dados pessoais** → `_privado-local/` (ignorado pelo Git).
7. **Dados geoespaciais grandes** permanecem no disco, mas são ignorados pelo Git
   (ver [dados-e-licencas.md](dados-e-licencas.md)).

## 3. Arquivos removidos

| Arquivo | Motivo | Onde o conteúdo está preservado |
|---|---|---|
| `fASE 3/README.md` | Cópia idêntica (verificada com `diff`) do `README.md` do commit `daadcbd`, deslocada para a pasta da Fase 3 | Histórico Git (`git show daadcbd:README.md`) e backup |
| Pastas vazias `Fase 1/` … `Fase 8/`, `fASE 3/`, `MVP/`, pastas aninhadas do zip do Google Drive (`HAND-20260620T220214Z-3-001/`, `PDFs - Documentações/` etc.) | Ficaram vazias após a movimentação | Estrutura original registrada abaixo e no backup |

> **Incidente registrado:** o comando de remoção de pastas vazias também removeu três
> diretórios **vazios** internos do Git (`.git/branches`, `.git/refs/tags`,
> `.git/objects/info`), porque `find -delete` anula `-prune`. Eles foram recriados
> imediatamente e `git fsck --full` não apontou erros.

## 4. Arquivos alterados (conteúdo)

| Arquivo | Alteração | Original preservado em |
|---|---|---|
| `fases/06-suscetibilidade-hand/hand/Teste_HAND_MAPA_Nyrx.ipynb` | Caminho pessoal do Windows (nome de usuário de terceiro) nas saídas substituído por `C:\<pasta-local>` / `C:\<pasta-usuario>` (7 ocorrências). Código e resultados inalterados. | `_privado-local/originais-nao-redigidos/` |
| `entrega-final/poc-individual/README.md` | Mesmo caminho pessoal no exemplo do comando `subst` (1 ocorrência) + bloco "Nota de revisão técnica (2026-12)" no topo, sem alterar o texto original | `_privado-local/originais-nao-redigidos/` |
| `fases/07-nowcasting-u-rnn/repositorio-entregue/U-RNN/README.md` | Bloco "Nota de revisão técnica (2026-12)" no topo; texto original intacto | Backup (`.tar.zst`) |
| `README.md` (raiz) | Já aparecia como apagado no *working tree* antes da organização (cópia em `fASE 3/`). Foi reescrito como porta de entrada do portfólio | `git show daadcbd:README.md` e backup |

## 5. Arquivos criados

Ver relatório final em [relatorio-de-testes.md](relatorio-de-testes.md) e a árvore no
[README raiz](../README.md). Resumo: READMEs de todas as unidades, documentos em
`docs/`, testes automatizados da PoC (`entrega-final/poc-individual/tests/`),
evidências de reexecução (`*/evidencias/`), materiais educacionais, `scripts/`,
`.github/workflows/`, `.gitignore`, `CONTRIBUTING.md`.

## 6. Movimentações (origem → destino)

Diretórios entregues como repositórios completos (PoC, MVP, U-RNN) foram movidos
inteiros; aparecem agrupados com a contagem de arquivos.

| # | Origem (acervo original) | Destino (portfólio) | Arquivos |
|---|---|---|---|
| 1 | `Fase 1/Fase 1 - Fundamentação e Estado da Arte _ AMERICAS TECHGUARD-1.pdf` | `fases/01-fundamentacao/entrega/fase-1-fundamentacao-e-estado-da-arte.pdf` | 1 |
| 2 | `Fase 1/FASE 1 FUNDAMENTAÇÃO.txt` | `fases/01-fundamentacao/material-orientadores/fase-1-enunciado.txt` | 1 |
| 3 | `Fase 2/Fase 2 - 100k.pdf` | `fases/02-sensoriamento-remoto/entrega/fase-2-mapas-porto-alegre-sentinel-2.pdf` | 1 |
| 4 | `Fase 2/FASE 2 SENSOREAMENTO REMOTO.txt` | `fases/02-sensoriamento-remoto/material-orientadores/fase-2-enunciado.txt` | 1 |
| 5 | `fASE 3/Nyrx - Rede UniMesh no Projeto Americas TechGuard 100k.md` | `fases/03-unimesh-meshtastic-lora/entrega/rede-unimesh-respostas.md` | 1 |
| 6 | `fASE 3/Nyrx - Rede UniMesh no Projeto Americas TechGuard 100k.pdf` | `fases/03-unimesh-meshtastic-lora/entrega/rede-unimesh-respostas.pdf` | 1 |
| 7 | `fASE 3/UniMESH_Material_Apoio_Validacao_Prototipo_v1.pdf.pdf` | `fases/03-unimesh-meshtastic-lora/material-de-apoio/apostila-unimesh-validacao-prototipo-v1.pdf` | 1 |
| 8 | `fASE 3/[100k] Atividade de Estudo – Meshtastic, LoRa e Redes Mesh.eml.txt` | `fases/03-unimesh-meshtastic-lora/material-orientadores/atividade-estudo-meshtastic-lora-mesh.eml.txt` | 1 |
| 9 | `Fase 4/Anexo 1 - TechGuard_Semana_4 modelo SBC - Nyrx.pdf` | `fases/04-setup-tecnico/entrega/anexo-1-setup-tecnico-integrado-sbc.pdf` | 1 |
| 10 | `Fase 4/Seman 4 - Como estruturar um sistema tecnológico.docx` | `fases/04-setup-tecnico/material-orientadores/semana-4-como-estruturar-um-sistema-tecnologico.docx` | 1 |
| 11 | `Fase 4/Prezados.txt` | `fases/04-setup-tecnico/material-orientadores/email-entrega-e-feedback-semana-4.txt` | 1 |
| 12 | `Fase 4/Anexo 2 - Copia FEBRACE _ TechGuard.pdf` | `complementares/febrace-bioplastico/relatorio-febrace-2024-biocompositos-casca-de-pinhao.pdf` | 1 |
| 13 | `Fase 4/Anexo 3 _ Cultura Americana e Soft Power - Semana 4.pdf` | `complementares/cultura-e-desenvolvimento-profissional/semana-4-cultura-americana-e-soft-power.pdf` | 1 |
| 14 | `Fase 4/Seman 4 - Orientação Aplicada – Cultura Americana e Soft Power.docx` | `complementares/cultura-e-desenvolvimento-profissional/material-orientadores/semana-4-enunciado-soft-power.docx` | 1 |
| 15 | `Fase 5/Mapeamento de Risco de Inundação e Análise de NDVI _ Semana 5.pdf` | `fases/05-ndvi/entrega/relatorio-ndvi-semana-5.pdf` | 1 |
| 16 | `Fase 5/Semana 5 - Mapeamento de Risco de Inundação e Análise de NDVI.docx` | `fases/05-ndvi/material-orientadores/semana-5-enunciado-ndvi.docx` | 1 |
| 17 | `Fase 5/Prezados.txt` | `fases/05-ndvi/material-orientadores/email-entrega-e-feedback-semana-5.txt` | 1 |
| 18 | `Fase 5/Mercado de Trabalho Internacional e Competências Globais _ Semana 5 (1).pdf` | `complementares/cultura-e-desenvolvimento-profissional/semana-5-mercado-de-trabalho-internacional.pdf` | 1 |
| 19 | `Fase 5/Semana 5 - Mercado de Trabalho Internacional e Competências Globais.docx` | `complementares/cultura-e-desenvolvimento-profissional/material-orientadores/semana-5-enunciado-mercado-de-trabalho.docx` | 1 |
| 20 | `Fase 6/Americas TechGuard Atividade6.txt` | `fases/06-suscetibilidade-hand/material-orientadores/email-atividade-6.txt` | 1 |
| 21 | `Fase 6/Período 6 - Mapa de Suscetibilidade de Inundações.docx` | `fases/06-suscetibilidade-hand/material-orientadores/periodo-6-enunciado.docx` | 1 |
| 22 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/PDFs - Documentações/Período 6 - Documentação Técnica.pdf` | `fases/06-suscetibilidade-hand/relatorios/periodo-6-documentacao-tecnica.pdf` | 1 |
| 23 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/PDFs - Documentações/Período 6 - Entendimento dos dados.pdf` | `fases/06-suscetibilidade-hand/relatorios/periodo-6-entendimento-dos-dados.pdf` | 1 |
| 24 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/HAND_portoAlegre_whitebox_integrado_ANA_IBGE_POA copy.ipynb` | `fases/06-suscetibilidade-hand/material-orientadores/codigo-base/HAND_portoAlegre_whitebox_integrado_ANA_IBGE_POA_copia.ipynb` | 1 |
| 25 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/Olds/hand_whitebox_integrado_ANA_IBGE_POA.ipynb` | `fases/06-suscetibilidade-hand/material-orientadores/codigo-base/versoes-anteriores/hand_whitebox_integrado_ANA_IBGE_POA.ipynb` | 1 |
| 26 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/Olds/HAND_metodo_V1.ipynb` | `fases/06-suscetibilidade-hand/material-orientadores/codigo-base/versoes-anteriores/HAND_metodo_V1.ipynb` | 1 |
| 27 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/Olds/hand_whitebox.ipynb` | `fases/06-suscetibilidade-hand/material-orientadores/codigo-base/versoes-anteriores/hand_whitebox.ipynb` | 1 |
| 28 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/HAND-20260620T220214Z-3-001/HAND/Olds/HAND_whitebox_V2.ipynb` | `fases/06-suscetibilidade-hand/material-orientadores/codigo-base/versoes-anteriores/HAND_whitebox_V2.ipynb` | 1 |
| 29 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/HAND-20260620T220214Z-3-001/HAND/data/MDE_ROI.sdat` | `fases/06-suscetibilidade-hand/material-orientadores/codigo-base/dados-poa/MDE_ROI.sdat` | 1 |
| 30 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/HAND-20260620T220214Z-3-001/HAND/data/MED_ROI_Clipped.tif` | `fases/06-suscetibilidade-hand/material-orientadores/codigo-base/dados-poa/MED_ROI_Clipped.tif` | 1 |
| 31 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/HAND-20260620T220214Z-3-001/HAND/data/MDE_ROI.tif` | `fases/06-suscetibilidade-hand/material-orientadores/codigo-base/dados-poa/MDE_ROI.tif` | 1 |
| 32 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/data/03_reproyect_AOI_area_drenagem.gpkg` | `fases/06-suscetibilidade-hand/material-orientadores/codigo-base/dados-poa/03_reproyect_AOI_area_drenagem.gpkg` | 1 |
| 33 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/mapa_ottobacias_blumenau.html` | `fases/06-suscetibilidade-hand/hand/mapa_ottobacias_blumenau.html` | 1 |
| 34 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/Teste_HAND_MAPA_Nyrx.ipynb` | `fases/06-suscetibilidade-hand/hand/Teste_HAND_MAPA_Nyrx.ipynb` | 1 |
| 35 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/fig01_ottobacias_blumenau.png` | `fases/06-suscetibilidade-hand/hand/outputs_dem/fig01_ottobacias_blumenau.png` | 1 |
| 36 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/ottobacias_blumenau_union.gpkg` | `fases/06-suscetibilidade-hand/hand/outputs_dem/ottobacias_blumenau_union.gpkg` | 1 |
| 37 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/BR_Municipios_2023.zip` | `fases/06-suscetibilidade-hand/hand/outputs_dem/BR_Municipios_2023.zip` | 1 |
| 38 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/porto_alegre_boundary.gpkg` | `fases/06-suscetibilidade-hand/hand/outputs_dem/porto_alegre_boundary.gpkg` | 1 |
| 39 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/ottobacias_blumenau_raw.gpkg` | `fases/06-suscetibilidade-hand/hand/outputs_dem/ottobacias_blumenau_raw.gpkg` | 1 |
| 40 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/dem_contrib_clipped.tif` | `fases/06-suscetibilidade-hand/hand/outputs_dem/dem_contrib_clipped.tif` | 1 |
| 41 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/blumenau_boundary.gpkg` | `fases/06-suscetibilidade-hand/hand/outputs_dem/blumenau_boundary.gpkg` | 1 |
| 42 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/ibge_municipios_2023/BR_Municipios_2023.shx` | `fases/06-suscetibilidade-hand/hand/outputs_dem/ibge_municipios_2023/BR_Municipios_2023.shx` | 1 |
| 43 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/ibge_municipios_2023/BR_Municipios_2023.shp` | `fases/06-suscetibilidade-hand/hand/outputs_dem/ibge_municipios_2023/BR_Municipios_2023.shp` | 1 |
| 44 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/ibge_municipios_2023/BR_Municipios_2023.qix` | `fases/06-suscetibilidade-hand/hand/outputs_dem/ibge_municipios_2023/BR_Municipios_2023.qix` | 1 |
| 45 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/ibge_municipios_2023/BR_Municipios_2023.prj` | `fases/06-suscetibilidade-hand/hand/outputs_dem/ibge_municipios_2023/BR_Municipios_2023.prj` | 1 |
| 46 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/ibge_municipios_2023/BR_Municipios_2023.dbf` | `fases/06-suscetibilidade-hand/hand/outputs_dem/ibge_municipios_2023/BR_Municipios_2023.dbf` | 1 |
| 47 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/ibge_municipios_2023/Informações técnicas e legais para a utilização dos dados publicados_2024.pdf` | `fases/06-suscetibilidade-hand/hand/outputs_dem/ibge_municipios_2023/Informações técnicas e legais para a utilização dos dados publicados_2024.pdf` | 1 |
| 48 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_dem/fig02_dem_blumenau.png` | `fases/06-suscetibilidade-hand/hand/outputs_dem/fig02_dem_blumenau.png` | 1 |
| 49 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/requirements.txt` | `fases/06-suscetibilidade-hand/hand/requirements.txt` | 1 |
| 50 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/outputs_hand/hand.tif` | `fases/06-suscetibilidade-hand/hand/outputs_hand/hand.tif` | 1 |
| 51 | `Fase 6/Nyrx - Período 6 - Mapa de Suscetibilidade-20261215T191951Z-1-001/Nyrx - Período 6 - Mapa de Suscetibilidade/HAND-20260620T220214Z-3-002/HAND/HAND_MAPA_BLUMENAU_Nyrx_RAPIDO.ipynb` | `fases/06-suscetibilidade-hand/hand/HAND_MAPA_BLUMENAU_Nyrx_RAPIDO.ipynb` | 1 |
| 52 | `Fase 7/Feedback fase 7 0i Nyrx.txt` | `fases/07-nowcasting-u-rnn/material-orientadores/feedback-fase-7.txt` | 1 |
| 53 | `Fase 7/Orientações Prezados as.txt` | `fases/07-nowcasting-u-rnn/material-orientadores/email-orientacoes-fase-7.txt` | 1 |
| 54 | `Fase 7/Período 7 - Nowcasting de Inundações Urbanas com U-RNN.docx` | `fases/07-nowcasting-u-rnn/material-orientadores/periodo-7-enunciado.docx` | 1 |
| 55 | `Fase 7/Nyrx-techguard-periodo-7-u-rnn-nowcasting-main/**` | `fases/07-nowcasting-u-rnn/repositorio-entregue/**` | 179 |
| 56 | `Fase 8/Instruções.txt` | `fases/08-integracao-lora-json/material-orientadores/email-instrucoes-fase-8.txt` | 1 |
| 57 | `Fase 8/Período 8 - Integração LoRa-Meshtastic, JSON e Alertas Ambientais.pdf` | `fases/08-integracao-lora-json/material-orientadores/periodo-8-enunciado.pdf` | 1 |
| 58 | `Fase 8/feedback.txt` | `entrega-final/material-orientadores/feedback-apresentacao-individual.txt` | 1 |
| 59 | `Americas-TechGuard-Plataforma-para-Monitoramento-e-apoio-a-Inundacoes-PoC--Min_Poc/**` | `entrega-final/poc-individual/**` | 14 |
| 60 | `MVP/FloodGuard-main/**` | `continuidade-do-projeto/mvp-floodguard/**` | 151 |
| 61 | `MVP/Link do mvp https nelumbo.txt` | `continuidade-do-projeto/link-demo-vercel.txt` | 1 |
| 62 | `ANEXO IV PLANO DE PROJETO.txt` | `_privado-local/anexo-iv-plano-de-projeto.txt` | 1 |
| 63 | `fASE 3/README.md` | `(removido — idêntico a README.md do commit daadcbd; substituído pelo novo README.md raiz)` | — |

**Total:** 403 arquivos movidos; 1 removido (duplicata).

A lista arquivo a arquivo dos grupos `**` pode ser reconstruída comparando o manifesto do backup com `find` no destino (os caminhos relativos internos foram mantidos).

## 7. Verificação final

Executada em 2026-12-15, depois de toda a documentação.

| Verificação | Comando ou método | Resultado |
|---|---|---|
| Integridade dos arquivos movidos | SHA-256 de cada destino comparado com o manifesto do backup | **400** idênticos. **3** alterados de propósito (as três primeiras linhas da seção 4). **1** removido (`fASE 3/README.md`, seção 3) |
| Natureza das alterações | `diff` com os originais extraídos do backup | README do U-RNN: só acréscimos (0 linhas originais removidas). README da PoC: só a linha do caminho pessoal mudou, mais a nota acrescentada |
| Estrutura, links internos, âncoras, tamanho e privacidade | `python scripts/verificar_portfolio.py` | **0 erros**. Os avisos se concentram em material preservado como recebido (links quebrados nos docs da equipe do MVP e nos tutoriais `zh/` ausentes do U-RNN upstream) e estão listados na saída do comando |
| Simulação do CI em checkout limpo | Cópia apenas dos arquivos versionáveis e execução dos 5 jobs | Verificador OK; PoC 60 aprovados + 1 pulado (matriz HAND real não versionada); exemplos educacionais 4/4; API do MVP 85/85; web 50/50 + build |

## 8. Etapa de aprimoramento (2026-12, segunda rodada)

Trabalho feito na branch `feat/portfolio-organizacao-validacao`. Os commits (16, de `3447ead` a `cd41e14`) e o push
foram feitos **pela responsável** em 2026-12-15. As pastas `experimentos/` das Fases 6 e 7 e `materiais-educacionais/exemplos/resultados/`
ficaram fora desses commits, assim como os resultados finais do treino (2026-12-16).
Os originais continuam recuperáveis pelo commit `a23d1cb` (`git show a23d1cb:<caminho>`).

### 8.1 TXT convertidos e mantidos
| Arquivo | Decisão | Justificativa |
|---|---|---|
| `continuidade-do-projeto/link-demo-vercel.txt` | **Convertido** → `demo-publicada.md` (`git mv`, histórico preservado) | Era documentação (link + contexto), não dado |
| `requirements*.txt` | Mantidos | Formato exigido pelo `pip` |
| `*_train.txt` / `*_test.txt` do UrbanFlood24 e `eventos_*.txt` dos experimentos | Mantidos | São lidos pelo código como listas de eventos |
| `evidencias/*.txt` | Mantidos | Logs brutos de execução: a evidência é o texto original |
| `material-orientadores/*.txt` e `*.eml.txt` | Mantidos (locais, não versionados) | Originais de terceiros, já resumidos nos READMEs |
| `_privado-local/anexo-iv…txt` | Mantido (privado, não versionado) | Contém dados pessoais |
| `materiais-educacionais/exemplos/resultados/*.txt` | Criado como TXT | Saída bruta de experimento |

### 8.2 Código entregue alterado (marcado com `[2026-12]`)
Pedido explícito: corrigir a dependência rígida de CUDA. Os arquivos estão em `fases/07-nowcasting-u-rnn/repositorio-entregue/U-RNN/code/`:
`ConvRNN.py`, `decoder.py`, `main.py`, `test.py`, `config.py`, `torch_utils.py` e `exp_record.py`.
Regressão: as métricas de inferência ficaram idênticas. Detalhes em [experimentos da Fase 7](../fases/07-nowcasting-u-rnn/experimentos/README.md).

### 8.3 Arquivos criados
- **Fase 6:** `experimentos/` (README, `hand_correcao_nodata.py`, `figura_comparacao_hand.py`, `validacao-com-cheias-historicas.md`, `resultados-hand/*.json|png`).
- **Fase 7:** `experimentos/` (README, `treino_urnn.py`, `baseline_analogo.py`, `curvas_treino.py`, `resultados/02-…`, `04-…`, `05-…`, `pretreinado-autores/` e `baselines.json`; os checkpoints `.pth.tar` não são versionados).
- **PoC:** `entrega-final/demonstracoes/diferencial_hand.py` e `poc-individual/tests/test_demonstracao_diferencial.py`.
- **Educacional:** tutorial `08-u-rnn-do-zero.md`; exemplos `failover_comunicacao.py`, `sensibilidade_motor_risco.py` e `convgru_didatico.py`, com os testes e `resultados/convgru-didatico-AB-5sementes.txt`.
- **docs:** `comunicacao-failover.md`, `modelagem-de-risco.md` e `relatorio-de-links.md`.
- **Fora do Git** (`_privado-local/propostas-publicas-redigidas/`): versões redigidas, sem o e-mail, de 4 PDFs, para decisão da responsável.

### 8.4 Arquivos modificados (documentação)
READMEs da Fase 5, 6 e 7, de `continuidade-do-projeto/`, de `materiais-educacionais/` e da PoC (só acréscimos na nota de revisão);
tutoriais 03–06 e `exercicios.md`; `docs/` (autoria, dados e licenças, referências, relatório de testes,
reprodutibilidade e revisão técnica); a nota de atualização do MVP (criada pelo portfólio); `scripts/verificar_portfolio.py`
(teste de links externos por categoria); `.github/workflows/ci.yml` (job `educacional-torch`).

### 8.5 Arquivos removidos
Nenhum. A única saída de arquivo foi o rename por `git mv` do item 8.1.

### 8.6 Correções no MVP e licença (2026-12-16)
A pedido da responsável: licença **MIT** do MVP (`continuidade-do-projeto/mvp-floodguard/LICENSE`); mapa base trocado
(CARTO passou a exigir chave → Esri, componente `DarkBasemap.tsx`); divisão do bundle em `vite.config.ts`; seções F6 e F7
recriadas no README do MVP; caminho pessoal redigido em `docs/auditoria-demo-f6-2.md` (original em `_privado-local/`);
verificador: código entre crases deixou de ser lido como link (falsos positivos em documentos da equipe).
Detalhes em [NOTA-DE-ATUALIZACAO-2026-12.md](../continuidade-do-projeto/mvp-floodguard/docs/NOTA-DE-ATUALIZACAO-2026-12.md).


### 8.7 Motor de risco v2 do MVP (2026-12-16)
A pedido da responsável, o motor do MVP passou à **v2**: o pior entre chuva e nível dispara a classe, o HAND ajusta em no
máximo um nível (só nos extremos) e o nível do rio é normalizado pelas cotas oficiais do AlertaBlu (Defesa Civil de
Blumenau). A v1 continua no código (`legacy_weighted_score`, `legacy_water_level_factor`) e documentada como histórico.
Arquivos: `services/api/app/engine/risk_rules.py`, `risk_engine.py`, `risk_explanation.py`, `README.md` do engine,
`tests/test_risk_engine_v2.py` (novo), `docs/motor-de-risco.md`, `docs/limitacoes.md`, `apps/web/src/pages/Sobre.tsx`
(no MVP); no portfólio, `docs/modelagem-de-risco.md` (situação e §6.1), `docs/revisao-tecnica.md` (R22) e
`materiais-educacionais/exemplos/sensibilidade_motor_risco.py` (parte 4 em unidades físicas) e o teste dele.
A v2 **não foi validada** com eventos observados.

### 8.8 RNN de nível do rio em Blumenau (2026-12-16)
A pedido da responsável, criada `fases/07-nowcasting-u-rnn/experimentos/rnn-nivel-blumenau/`: uma GRU que prevê o nível do
Itajaí-Açu em Blumenau de 1 a 6 h à frente, com dados reais da telemetria da ANA (2013–2022, 4 estações), linhas de base e
divisões cronológicas fixadas antes do treino. Os dados brutos da ANA não são versionados. Também criados: o job
`rnn-nivel-blumenau` na CI e uma linha no inventário de `docs/dados-e-licencas.md`; links nos READMEs da fase 7.

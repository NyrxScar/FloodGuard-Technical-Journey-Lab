# Relatório de testes e validação (2026-12-15)

Este relatório registra **apenas o que foi executado de fato**. Os componentes que
foram apenas lidos aparecem como "Não executado" ou "Bloqueado por dependência
externa". Todas as execuções rodaram em **cópias isoladas**, fora do repositório,
para não alterar os originais. Os logs estão nas pastas `evidencias/`, com
caminhos locais substituídos por marcadores (`<poc-individual>`,
`<ambiente-isolado>`, `<copia-isolada>`).

## 1. Ambiente

| Item | Versão |
|---|---|
| Sistema | Linux x86_64 (kernel 7.0) |
| Python | 3.12.3 |
| pytest | 9.2.0 |
| numpy / scipy / pyproj / folium | instalados via `pip` sem fixar versões, como no `requirements.txt` da PoC (ver [R6](revisao-tecnica.md#r6-ausência-de-testes-automatizados-na-poc)) |
| torch | 2.15.0+cpu |
| geopandas / rasterio / fiona | 1.2.1 / 1.5.2 / 1.10.1, com `whitebox` (WhiteboxTools) |
| Node.js / vitest / vite | v26.14.0 / 4.1.11 / 8.2.1 |
| Docker | instalado, mas sem permissão de acesso ao socket (`/var/run/docker.sock`) |
| GPU | nenhuma, só CPU |

## 2. Resultados

| Componente | Teste | Resultado | Evidência | Situação |
|---|---|---|---|---|
| PoC: simulador | Execução de `IOT/simulator.py` | 9 payloads (3 estações × 3 ciclos), 9/9 válidos | [execucao-poc](../entrega-final/evidencias/execucao-poc-2026-12-15.txt) | Aprovado |
| PoC: contrato JSON | Testes do validador: campos, UUID v4, topologia, ISO 8601, rede, bateria, limites físicos e inclusivos | Todos passaram | [pytest-poc](../entrega-final/evidencias/pytest-poc-2026-12-15.txt) | Aprovado |
| PoC: compactação | Teste e execução do `PayloadCompactor` | 445 → 175 bytes (−60,67 %); reversível | execucao-poc + pytest-poc | Aprovado com ressalvas: mede só JSON minificado, não payload binário LoRa |
| PoC: estados de rede | Teste determinístico dos rótulos | Rótulos fixos por cenário; não há lógica de failover | pytest-poc ([R4](revisao-tecnica.md#r4-failover-automático-lorawan--meshtastic-com-debounce-poc)) | Aprovado com ressalvas: o failover é **simulado como rótulo** |
| PoC: busca espacial | KDTree em UTM 22S com pontos sintéticos e amostra real | Ponto mais próximo correto; distância ≈ 110,8 m conferida analiticamente | pytest-poc | Aprovado |
| PoC: regras de risco | Parametrizações de nível × peso HAND, incluindo fronteiras (2,5 m; 0,60) | Todas as regras se comportam como documentado; 1,9 m dá ALERTA na várzea e ATENÇÃO no terraço | pytest-poc | Aprovado |
| PoC: contingência | Matriz ausente, JSON corrompido, ponto além de 500 m, payload sem localização | O modo de contingência é ativado, com limiares mais conservadores | pytest-poc | Aprovado |
| PoC: integração | Simulador → motor via subprocess, com amostra (153 pontos) e com a matriz real local | 9 registros enriquecidos: 6 ALERTA e 3 CRÍTICO | pytest-poc + [amostra da saída](../entrega-final/evidencias/amostra-telemetry_processed_with_risk-2026-12-15.json) | Aprovado. O teste com a matriz real é pulado quando o arquivo não existe (ele não é versionado) |
| PoC: suíte completa | `python -m pytest -v tests` | **61 passed** em 2,49 s | pytest-poc | Aprovado |
| PoC: exportação HAND | `gis/export_hand_json.py` sobre o `hand.tif` da Fase 6 | 88.545 pontos (a matriz entregue tem 87.791) | Seção 4 | Aprovado com ressalvas: o DEM de origem difere ([R9](revisao-tecnica.md#r9-artefato-hand-valor-9999-não-tratado-como-nodata-fase-6)) |
| PoC: pipeline HAND completo | `gis/calculoHandInteiro.py` | — | — | Não executado: baixa cerca de 2 GB (IBGE + DEM via Planetary Computer) |
| PoC: hardware e rádio | Envio real por LoRa/Meshtastic | — | — | Não executado: não há hardware nem código de rádio |
| MVP: backend | `python -m pytest -v` em `services/api` | **85 passed**, 1 aviso de depreciação (httpx) | [pytest-backend](../continuidade-do-projeto/evidencias/pytest-backend-2026-12-15.txt) | Aprovado |
| MVP: rotas reais | Smoke test com `uvicorn` e 20 chamadas HTTP | `/health` e as rotas de demo/status dão 200; rotas PostGIS dão **503 explícito**; `POST /api/risk/evaluate {}` dá 422 | [smoke-test-api](../continuidade-do-projeto/evidencias/smoke-test-api-2026-12-15.txt) | Aprovado com ressalvas: sem banco |
| MVP: frontend | `npx vitest run` | **50 passed** (2 arquivos) | [vitest-e-build](../continuidade-do-projeto/evidencias/vitest-e-build-frontend-2026-12-15.txt) | Aprovado |
| MVP: build | `npm run build` (`tsc -b && vite build`) | Build concluído; bundle JS de 518 kB (aviso acima de 500 kB) | vitest-e-build | Aprovado com ressalvas: falta *code splitting*. **Resolvido em 2026-12-16** (bibliotecas separadas; maior arquivo de 217 kB, sem aviso) |
| MVP: banco | `docker compose up` + migrations 001–003 | — | — | Bloqueado por dependência externa (sem acesso ao Docker) |
| MVP: pipeline geo | Scripts de `services/geo` | — | — | Não executado: dependem do PostGIS e de dados locais |
| MVP: notebook HAND (Colab) | — | — | — | Não executado: depende do Google Colab/Drive |
| MVP: deploy | Link da Vercel | — | — | Não executado: não houve acesso à rede para validar a demo publicada |
| Fase 6: HAND | Células 8, 11, 14, 17, 28 e 29 do `HAND_MAPA_BLUMENAU_Nyrx_RAPIDO.ipynb` (nbclient) | Todas OK em 35 s; o `hand.tif` regenerado é **idêntico pixel a pixel** ao entregue | [notebook de reprodução](../fases/06-suscetibilidade-hand/evidencias/reproducao-celulas-selecionadas-2026-12-15.ipynb), [mapa](../fases/06-suscetibilidade-hand/evidencias/mapa-suscetibilidade-blumenau-reproducao-2026-12-15.png) | Aprovado com ressalvas: artefato de NoData encontrado (R9) |
| Fase 6: download do DEM | Célula 23 | — | — | Não executado: o DEM já recortado estava no acervo, e a origem exata é incerta ([R14](revisao-tecnica.md#r14-origem-do-dem-usado-na-fase-6-e-na-poc)) |
| Fase 6: mapas interativos | Células 18/20 (Folium) e 25 (Plotly) | — | — | Não executado: só visualização; o HTML entregue foi mantido |
| Fase 6: notebooks do orientador (POA) | — | — | — | Não executado: material de apoio, fora do escopo da autoria |
| Fase 7: U-RNN | `python test.py --exp_config configs/lite.yaml --timestamp 20260316_130418_443889 --device cpu` | Saída 0 em 22,5 s; métricas **idênticas** às do README entregue | [reexecucao-inferencia-cpu](../fases/07-nowcasting-u-rnn/evidencias/reexecucao-inferencia-cpu-2026-12-15.txt) | Aprovado |
| Fase 7: treino | `main.py` (treino) | — | — | *Na 1ª rodada:* não executado. **Executado na etapa 2026-12 (seção 8)**: em CPU, com harness próprio |
| Fase 7: quickstart | `quickstart.ipynb` | — | — | Não executado: duplica a inferência já reexecutada |
| Fases 2 e 5 | Scripts GEE e notebook NDVI | — | — | Não executado: **arquivos não estão no acervo** |
| Fases 3, 4 e 8 | Hardware, protótipo | — | — | Não executado: não há artefato executável |
| Portfólio | `scripts/verificar_portfolio.py` (links, estrutura, tamanho, privacidade) | 0 erros; avisos só em material preservado como recebido | Seção 5 | Aprovado com ressalvas |
| Exemplos educacionais | `python -m pytest` em `materiais-educacionais/exemplos` | **4 passed** | Saída do comando | Aprovado |
| CI (simulação local) | Os 5 jobs de `.github/workflows/ci.yml` em checkout limpo | Todos OK (PoC: 60 + 1 pulado, porque a matriz real não é versionada) | [Histórico, seção 7](historico-de-organizacao.md#7-verificação-final) | Aprovado. Não foi executado no GitHub Actions, pois não houve push |

## 3. Métricas U-RNN reproduzidas (UrbanFlood24 Lite, location1)

| Evento | R² | RMSE (m) | MAE (m) | PeakR² | CSI |
|---|---|---|---|---|---|
| r100y | 0,9808 | 0,0197 | — | — | 0,9418 |
| r300y_p0.6 | 0,9919 | 0,0143 | — | — | 0,9465 |
| r200y | 0,9921 | 0,0137 | — | — | 0,9579 |
| r300y_p0.8 | 0,9912 | 0,0146 | — | — | 0,9587 |
| **Média** | **0,9890** | **0,0156** | **0,0093** | **0,9976** | **0,9512** |

Interpretação: são métricas de **inferência de um modelo pré-treinado** no
conjunto de teste do próprio dataset, que é sintético. Elas **não** medem o
desempenho em Blumenau nem em qualquer cidade brasileira ([R1](revisao-tecnica.md#r1-r²-interpretado-como-precisão-u-rnn)).

## 4. HAND: comparação entre a Fase 6 e a PoC

| Origem | alta | media | baixa | muito_baixa | total |
|---|---|---|---|---|---|
| `hand.tif` da Fase 6 → `export_hand_json.py` (2026-12-15) | 10.268 | 5.767 | 9.308 | 63.202 | 88.545 |
| `hand_metrics.json` entregue na PoC | 9.121 | 5.763 | 9.387 | 63.520 | 87.791 |

O excesso na classe "alta" da Fase 6 é compatível com o artefato de NoData
(26.664 pixels com HAND ≈ 0 caíram onde o DEM valia −9999). Isso é **compatível**
com a correção feita no script da PoC, mas não é prova direta, porque o DEM de
origem da PoC não pôde ser reproduzido sem download.

## 5. Verificação estrutural do portfólio

Comando: `python scripts/verificar_portfolio.py`.

| Item | Resultado |
|---|---|
| Arquivos versionáveis | 332 (86,0 MB). O maior é o relatório FEBRACE (23,6 MB); nenhum passa de 25 MB |
| Estrutura mínima | Completa |
| Links e âncoras internos (documentos do portfólio) | 0 quebrados |
| Links quebrados em material preservado | Avisos: docs da equipe do MVP (README raiz ausente, rotas citadas como links) e tutoriais `zh/` do U-RNN upstream, que não vieram no acervo |
| Privacidade | 0 CPF. 1 caminho pessoal em um doc da equipe do MVP (pendência). E-mails só em metadados públicos de terceiros |
| Links externos | 64 encontrados; **não testados** (`--externos` exige rede). *Testados na etapa 2026-12: veja [relatorio-de-links.md](relatorio-de-links.md)* |

Registro da execução final: [histórico, seção 7](historico-de-organizacao.md#7-verificação-final).

## 6. Como repetir os testes

```bash
# PoC
cd entrega-final/poc-individual
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-testes.txt
python -m pytest -v tests

# MVP: backend
cd continuidade-do-projeto/mvp-floodguard/services/api
pip install -r requirements-dev.txt
python -m pytest -v

# MVP: frontend
cd continuidade-do-projeto/mvp-floodguard/apps/web
npm ci && npx vitest run && npm run build
```

Para a Fase 6 e a Fase 7, que exigem dados não versionados, veja
[reprodutibilidade.md](reprodutibilidade.md).

## 7. Limitações gerais

- Os testes cobrem **lógica de software**. Não houve validação física, de campo,
  com hardware ou com usuários da Defesa Civil.
- Os limiares de risco da PoC e os pesos do MVP são **demonstrativos**; nenhum
  deles foi calibrado com eventos observados.
- Os resultados dependem de versões de bibliotecas não fixadas no
  `requirements.txt` original da PoC.

## 8. Etapa de aprimoramento (2026-12, segunda rodada)

Os ambientes Python foram criados em venvs temporários. A compatibilidade com a CI foi checada em venvs
**limpos**, só com as dependências que a CI instala.

| Componente | Teste | Resultado | Situação |
|---|---|---|---|
| PoC: suíte completa | `python -m pytest tests` (venv limpo com `requirements-testes.txt`) | **63 passed** em 6,4 s (61 + 2 da demonstração do diferencial HAND) | Aprovado. Na CI, o teste da matriz real é pulado (62 + 1 pulado) |
| PoC: demonstração | `python entrega-final/demonstracoes/diferencial_hand.py` | 1,9 m: ALTA/MÉDIA dão ALERTA e BAIXA/MUITO_BAIXA dão ATENÇÃO; 2,6 m: tudo CRÍTICO | Aprovado |
| Exemplos educacionais | `python -m pytest` (venv limpo: numpy + pytest) | **15 passed, 1 skipped** (ConvGRU sem torch) | Aprovado |
| ConvGRU didático | `pytest test_convgru_didatico.py` com torch 2.15.0+cpu | **3 passed** em 8,9 s | Aprovado |
| ConvGRU didático: experimento | `python convgru_didatico.py` (2 condições × 5 sementes) | A: a CNN vence em 5/5; B: a ConvGRU vence em RMSE em 5/5, com CSI 0 ([saída](../materiais-educacionais/exemplos/resultados/convgru-didatico-AB-5sementes.txt)) | Executado. A hipótese inicial foi refutada em A, e isso está documentado |
| Fase 7: portabilidade | `test.py` com `--device` automático (cpu) depois das correções `[2026-12]` | Métricas idênticas (R² 0,9890, RMSE 0,0156, CSI 0,9512), 19 s, pico de RSS de 442 MB | Aprovado (regressão) |
| Fase 7: treino (modo original) | `treino_urnn.py --modo original`, 20 épocas | Perda constante a partir da época 3; interrompido na 13 por SIGTERM (motivo registrado) | Reprovado: defeito do upstream ([R15](revisao-tecnica.md#r15-treino-original-do-u-rnn-não-aprende-cabeça-cls-sem-gradiente)) |
| Fase 7: treino reduzido | `treino_urnn.py` (duas-cabeças), 20 épocas | Concluído em 15,7 min; validação na época 20: R² 0,850, RMSE 0,060 m, CSI 0,692 | Aprovado (só validação) |
| Fase 7: treino completo | `treino_urnn.py`, 200 épocas (retomado com `--resume` depois de uma suspensão do computador) | 130,9 min de treino; melhor checkpoint de validação na época 180 (RMSE 0,0103 m). **Teste** (uma vez): R² 0,9931, RMSE 0,0113 m, CSI 0,963; sem a duplicata, RMSE 0,0087 m ([experimentos, § 4](../fases/07-nowcasting-u-rnn/experimentos/README.md#4-treino-completo-run-05)) | Aprovado, com ressalvas: 3 eventos independentes, uma localidade, uma semente |
| Fase 7: teste do run 04 | `--final-test` | R² 0,8599, RMSE 0,0572 m, CSI 0,700 | Executado |
| Fase 7: pesos dos autores no mesmo harness | `--evaluate` | Teste: R² 0,9890, RMSE 0,0156 m, CSI 0,9512 (idêntico ao `test.py`) | Aprovado (consistência entre o harness e o `test.py`) |
| Fase 7: GPU | — | — | Não executado: não há GPU compatível no equipamento |
| Fase 7: linhas de base | `baseline_analogo.py` | Análogo: R² 0,9897; tudo seco: −0,0849 (teste) | Aprovado |
| Fase 6: HAND corrigido | `hand_correcao_nodata.py` (−9999 → NoData, Whitebox) | Dentro do polígono, ALTA passa de 10,63 % para 10,61 %; 0,086 % dos pixels mudam de classe | Aprovado |
| Motor de risco: sensibilidade | `sensibilidade_motor_risco.py` (588 cenários) | OAT ±20 %: 0,5–8 % mudam de classe; Monte Carlo: 5,8–35 % | Executado (análise, não calibração) |
| Failover (protótipo) | `test_failover_comunicacao.py` | 8 passed | Aprovado: **lógica simulada**, sem rádio |
| Links externos | `verificar_portfolio.py --externos` | Ver [relatorio-de-links.md](relatorio-de-links.md) | Executado |
| CI | `.github/workflows/ci.yml` (+ job `educacional-torch`) | Jobs simulados localmente em venvs limpos | **Não validada no GitHub Actions**: não houve push (exige autorização) |
| MVP: correções de 2026-12-16 | `vitest` + `build` + captura do `/mapa` em Chrome headless (`vite preview` + API) | 50 passed; build sem aviso; o mapa base Esri, os nomes das cidades e as camadas HAND aparecem | Aprovado |

# Revisão técnica: inconsistências, verificação e correções

Cada item segue o mesmo roteiro: **onde está**, **o problema técnico**, **como foi
verificado**, **o que foi feito** e **situação**. Resultados e métricas
originais **não foram alterados**. As correções aparecem como notas ou como
documentação nova, e o texto histórico foi preservado.

Situações possíveis:

- **Corrigido:** houve evidência suficiente e a documentação foi ajustada.
- **Documentado:** é uma limitação real, que ficou registrada.
- **Pendente:** depende de informação ou decisão externa.

---

## R1. R² interpretado como "precisão" (U-RNN)

- **Onde:** `fases/07-.../repositorio-entregue/U-RNN/README.md`, seções "Relatório de Adaptações" e "Resultados".
- **Problema:** o texto diz que "R² 0,9890 indica aproximadamente 98,9% de precisão". O R² (coeficiente de determinação) mede a fração da **variância** da referência explicada pela predição, `1 − SSE/SST`. Não é uma taxa de acerto. Com uma referência dominada por células secas, um R² alto pode coexistir com erros relevantes na frente de inundação.
- **Verificação:** reexecução independente em 2026-12-15 com o mesmo resultado (R² médio 0,9890, desvio 0,0047). O CSI médio de 0,951 é a métrica que mais se aproxima de "acerto" de área inundada.
- **Ação:** nota de revisão no topo do README entregue; interpretação correta no [README da Fase 7](../fases/07-nowcasting-u-rnn/README.md).
- **Situação:** Corrigido.

## R2. README × código: `.cuda()` → `.cpu()` (U-RNN)

- **Onde:** `U-RNN/code/src/lib/model/networks/ConvRNN.py`.
- **Problema:** o README afirma que a chamada `.cuda()` foi substituída por `.cpu()`. Na verdade a linha 146 tem `.cpu()` e a **linha 136 ainda tem `.cuda()`**.
- **Verificação:** a inferência em uma máquina **sem CUDA** (torch 2.15.0+cpu) terminou sem erro. Isso mostra que o ramo da linha 136 (`hidden_state is None`) não é executado por `test.py`.
- **Ação:** registrado na nota de revisão. **O código não foi alterado**, para preservar a entrega e porque a correção não muda nenhum resultado. Fica como exercício guiado nos materiais educacionais.
- **Situação:** Documentado.

## R3. Passos temporais do UrbanFlood24 Lite

- **Onde:** README do U-RNN, seção "Resultados e Evidências".
- **Problema:** os instantes t = 0, 11, 23, 35 foram descritos como "1, 12, 24 e 36 minutos". O tutorial oficial (`tutorials/en/02-datasets.md`) define o Lite com **8 m / 10 min, 36 passos = 6 h**. Portanto os instantes equivalem a cerca de 10, 120, 240 e 360 min. Os eventos `d3h` são chuvas de 3 h dentro de uma simulação de 6 h.
- **Ação:** nota de revisão e explicação no README da fase.
- **Situação:** Corrigido.

## R4. "Failover automático LoRaWAN → Meshtastic com debounce" (PoC)

- **Onde:** README da PoC, seção "Diferenciais Técnicos".
- **Problema:** `IoTSimulator.gerar_telemetria_ciclo` atribui `network_status` de forma **determinística por cenário**. No cenário `DEGRADACAO_LORA`, alterna entre `debouncing` e `fallback_active` por `(ciclo + índice) % 2`. Não há medição de enlace, temporizador de *debounce* nem troca de rota.
- **Verificação:** teste `test_estado_de_rede_e_rotulo_deterministico_nao_failover`.
- **Ação:** nota de revisão no README entregue; o [README da entrega final](../entrega-final/README.md) classifica o failover como **planejado**.
- **Situação:** Corrigido.

## R5. Regras do motor de risco da PoC e demonstração

- **Problema 1:** com os dados determinísticos da demonstração, nenhuma estação tem HAND acima de 10 m. Assim, a demonstração nunca mostra o diferencial anunciado ("mesmo nível, terreno diferente, classe diferente").
  - **Ação:** o diferencial foi **comprovado por teste** (`test_mesmo_nivel_terreno_diferente_classes_diferentes`).
- **Problema 2:** o limiar CRÍTICO (≥ 2,5 m) ignora o HAND. Além disso, o `water_level_m` é uma leitura de régua relativa ao zero local de cada estação, e por isso não é comparável entre estações sem cota de referência.
  - **Ação:** registrado como limitação e como desafio educacional.
- **Problema 3:** a contingência (sem HAND) é **mais conservadora** que a regra com HAND em terreno alto. Por exemplo, 2,2 m resulta em CRÍTICO sem HAND e em ATENÇÃO com HAND de terraço. É uma escolha coerente (errar para o lado da cautela), agora documentada por teste.
- **Situação:** Documentado.

## R6. Ausência de testes automatizados na PoC

- **Ação:** criados 61 testes em `entrega-final/poc-individual/tests/`:
  - unitários: validador, compactador, simulador, KDTree, regras e contingência;
  - integração ponta a ponta: execução real dos dois scripts numa cópia temporária.
  - A fixture é uma **amostra real** da matriz HAND.
- **Situação:** Corrigido (61/61 aprovados).

## R7. Referências a arquivos inexistentes (PoC)

- **Problema:** o README cita `gis/outputs_dem/`, `gis/outputs_hand/`, `gis/output_maps/*.html` e `data/processed/hand_metrics.json`.
- **Verificação:** o `.gitignore` **da própria PoC** exclui essas pastas, porque são geradas pela execução. A citação não era uma falha. Uma divergência real é que `export_hand_json.py` grava em `data/hand_metrics.json`, e não em `data/processed/`; o `risk_engine.py` procura nos dois locais.
- **Ação:** nota de revisão.
- **Situação:** Corrigido.

## R8. Documentação desatualizada do MVP

- **Onde:** `continuidade-do-projeto/mvp-floodguard/docs/` (resumo executivo, relatório geral).
- **Problema:** os documentos falam em "67 testes" e "8 telas". A execução real deu **85 testes de backend + 50 de frontend**, e o roteador tem **11 rotas + página 404**. As telas `/sos`, `/operacao` e `/acesso` (fase "F11") não aparecem em nenhum documento. Além disso, `autoria-licenca.md` aponta para um `README.md` raiz que não está no acervo.
- **Ação:**
  - os documentos da equipe **não foram reescritos**, para não descaracterizar o trabalho coletivo;
  - foi criado [`mvp-floodguard/README.md`](../continuidade-do-projeto/mvp-floodguard/README.md) com os números verificados;
  - foi adicionada a nota `docs/NOTA-DE-ATUALIZACAO-2026-12.md`.
- **Situação:** Corrigido (por complemento).

## R9. Artefato HAND: valor −9999 não tratado como NoData (Fase 6)

- **Onde:** notebook `HAND_MAPA_BLUMENAU_Nyrx_RAPIDO.ipynb`, célula "Parte 6" (recorte do DEM).
- **Problema:** o recorte (`rasterio.mask`) preenche a área fora da bacia com o NoData da fonte (−9999). A célula declara `nodata = −32768` e converte só os zeros. Assim, os −9999 passam a valer como elevação, e o WhiteboxTools os trata como terreno muito baixo.
- **Verificação** (reexecução de 2026-12-15, `hand.tif` idêntico ao entregue):
  - 34,6% dos pixels "válidos" do DEM recortado valem −9999;
  - 26.664 pixels fora da bacia receberam HAND ≈ 0, ou seja, falsa classe ALTA;
  - 3.710 pixels de borda receberam HAND ≈ 10.000 m;
  - excluídos esses pixels, a classe ALTA cai de 11,6% para 10,6%;
  - no mapa final, o artefato aparece como manchas de classe ALTA nas bordas nordeste e leste.
- **Evolução observada:** o script da PoC (`gis/calculoHandInteiro.py`) recorta com `nodata=src.nodata`, o que evita o problema. A matriz da PoC tem 1.147 pontos ALTA a menos que a derivada do `hand.tif` da Fase 6. Isso é **consistente** com a correção (cerca de 26,7 mil pixels ÷ 25 pixels por ponto amostrado ≈ 1.067), mas não é prova direta.
- **Ação:**
  - resultado original preservado;
  - problema e correção documentados no README da Fase 6 e no tutorial HAND, como "erro comum".
- **Situação:** Documentado.

## R10. Notebooks sem evidência de execução

- **Onde:** `HAND_MAPA_BLUMENAU_Nyrx_RAPIDO.ipynb` (saídas limpas) e `Teste_HAND_MAPA_Nyrx.ipynb` (interrompido em FillDepressions 8%).
- **Ação:** reexecução em ambiente isolado das células reprodutíveis. A evidência foi salva em `fases/06-.../evidencias/` (notebook executado, mapa e comparação raster).
- **Situação:** Corrigido (por evidência nova).

## R11. Suscetibilidade × perigo × exposição × vulnerabilidade × risco

- **Problema:** em vários textos (PoC, MVP, relatório da Fase 5, campos `risk_*`), "risco" é usado para o que é **perigo** ou **suscetibilidade**. A banca final pediu explicitamente essa separação.
- **Ação:** definições no [glossário](glossario.md#risco-e-componentes) e na [arquitetura geral](arquitetura-geral.md). Os nomes de campos do código foram mantidos e explicados.
- **Situação:** Documentado.

## R12. Relatório NDVI (Fase 5)

- **Problemas:**
  - o eixo "Densidade" do histograma de `matplotlib` (`density=True`) foi lido como "milhares de pixels";
  - a "primeira região" não é identificada;
  - o mapa NDVI não aparece no PDF, apenas o histograma;
  - "valores próximos de −1 indicam água" é uma simplificação, porque a água costuma ficar levemente negativa.
- **Ação:** explicação correta no README da fase e exercício específico. O PDF original não foi alterado.
- **Situação:** Documentado.

## R13. Período da bolsa × datas das atividades

- **Problema:** o plano de trabalho (Anexo IV) prevê execução de 03/11/2025 a 01/05/2026, mas as Fases 6 a 8 e a PoC vão de maio a agosto de 2026.
- **Ação:** linha do tempo registra as datas reais dos enunciados. O motivo da extensão não consta no acervo.
- **Situação:** Pendente (confirmação).

## R14. Origem do DEM usado na Fase 6 e na PoC

- **Problema:** o código tenta primeiro o ANADEM e depois usa o Copernicus GLO-30 como alternativa. O arquivo de origem não está no acervo, e o README da PoC afirma "Copernicus GLO-30" sem evidência de qual ramo foi executado.
- **Situação:** Pendente.

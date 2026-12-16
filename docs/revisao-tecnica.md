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
- **Atualização (2026-12, etapa 2):** o treino exige o ramo da linha 136, e a linha 146 (`.cpu()`) quebraria em GPU. Os dois passaram a usar o dispositivo da entrada (`device=inputs.device`). O mesmo foi feito em `decoder.py:132` e no estado do otimizador em `main.py`, e o `--device` ganhou o padrão `auto`. As alterações estão marcadas com `[2026-12]`. **Regressão:** a inferência com os pesos dos autores deu métricas idênticas (R² 0,9890, RMSE 0,0156, CSI 0,9512). Detalhes em [experimentos da Fase 7](../fases/07-nowcasting-u-rnn/experimentos/README.md#portabilidade-cpugpu-corrigida-no-código-entregue-marcada-com-2026-12).
- **Situação:** Corrigido.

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
- **Atualização (2026-12, etapa 2):** foram criados o desenho da máquina de estados ([comunicacao-failover.md](comunicacao-failover.md)) e um **protótipo didático em software** ([`failover_comunicacao.py`](../materiais-educacionais/exemplos/failover_comunicacao.py), com 8 testes): debounce, histerese, fila, deduplicação e CRC-32. Ele **não** está integrado à PoC nem ao MVP e não foi testado com rádios. O failover continua **não implementado** no sistema.
- **Situação:** Corrigido (classificação); implementação real pendente.

## R5. Regras do motor de risco da PoC e demonstração

- **Problema 1:** com os dados determinísticos da demonstração, nenhuma estação tem HAND acima de 10 m. Assim, a demonstração nunca mostra o diferencial anunciado ("mesmo nível, terreno diferente, classe diferente").
  - **Ação:** o diferencial foi **comprovado por teste** (`test_mesmo_nivel_terreno_diferente_classes_diferentes`).
  - **Atualização (2026-12, etapa 2):** [`entrega-final/demonstracoes/diferencial_hand.py`](../entrega-final/demonstracoes/diferencial_hand.py) mostra o diferencial com o motor **original** da PoC e a amostra real: com 1,9 m, as classes ALTA/MÉDIA dão ALERTA e BAIXA/MUITO_BAIXA dão ATENÇÃO; com 2,6 m, tudo é CRÍTICO. Foram acrescentados 2 testes (`test_demonstracao_diferencial.py`).
- **Problema 2:** o limiar CRÍTICO (≥ 2,5 m) ignora o HAND. Além disso, o `water_level_m` é uma leitura de régua relativa ao zero local de cada estação, e por isso não é comparável entre estações sem cota de referência.
  - **Ação:** registrado como limitação e como desafio educacional.
- **Problema 3:** a contingência (sem HAND) é **mais conservadora** que a regra com HAND em terreno alto. Por exemplo, 2,2 m resulta em CRÍTICO sem HAND e em ATENÇÃO com HAND de terraço. É uma escolha coerente (errar para o lado da cautela), agora documentada por teste.
- **Situação:** Documentado.

## R6. Ausência de testes automatizados na PoC

- **Ação:** criados 61 testes em `entrega-final/poc-individual/tests/`:
  - unitários: validador, compactador, simulador, KDTree, regras e contingência;
  - integração ponta a ponta: execução real dos dois scripts numa cópia temporária.
  - A fixture é uma **amostra real** da matriz HAND.
- **Situação:** Corrigido (61/61 aprovados; 63/63 depois da etapa 2026-12, com os 2 testes da demonstração).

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
- **Atualização (2026-12, etapa 2) — retificação.** O HAND foi reprocessado com o
  NoData corrigido ([experimento](../fases/06-suscetibilidade-hand/experimentos/README.md)),
  e o pipeline foi conferido (com o DEM original, ele reproduz o `hand.tif` pixel a
  pixel). Os números acima precisam de duas correções:
  - os 26.664 pixels de HAND ≈ 0 estão **todos fora** do polígono da bacia. A
    célula 29 recorta o raster pelo polígono, então eles **não aparecem** no mapa
    final;
  - "11,6 % → 10,6 %" compara a grade inteira, **sem recorte**. Dentro da bacia, a
    classe ALTA vai de **10,63 % (entregue) para 10,61 % (corrigido)**. Mudam de
    classe 1.723 pixels (0,086 %), na borda. Os 3.710 pixels com HAND > 1.000 m são
    o efeito real dentro da bacia.

  As manchas ALTA a nordeste e a leste **persistem** após a correção, portanto
  **não** são efeito do artefato. A frase "no mapa final, o artefato aparece como
  manchas..." estava errada. A diferença de 1.147 pontos ALTA na PoC continua
  compatível com o artefato, porque o `export_hand_json.py` amostra a grade
  **sem recorte**. A correção está aplicada de forma consistente na PoC
  (`calculoHandInteiro.py`) e no MVP (notebook, célula 18). Só o notebook da
  Fase 6 tem o defeito, e ele foi preservado como entregue.
  **Situação:** Corrigido (reprocessado e quantificado; original preservado).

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
- **Atualização (2026-12, etapa 2):** o README da fase ganhou a tabela "Impacto da leitura densidade = milhares de pixels", que separa as conclusões afetadas (contagens, proporções) das que se mantêm (forma da distribuição, posição dos picos).
- **Situação:** Documentado.

## R13. Período da bolsa × datas das atividades

- **Problema:** o plano de trabalho (Anexo IV) prevê execução de 03/11/2025 a 01/05/2026, mas as Fases 6 a 8 e a PoC vão de maio a agosto de 2026.
- **Ação:** linha do tempo registra as datas reais dos enunciados. O motivo da extensão não consta no acervo.
- **Situação:** Pendente (confirmação).

## R14. Origem do DEM usado na Fase 6 e na PoC

- **Problema:** o código tenta primeiro o ANADEM e depois usa o Copernicus GLO-30 como alternativa. O arquivo de origem não está no acervo, e o README da PoC afirma "Copernicus GLO-30" sem evidência de qual ramo foi executado.
- **Situação:** Pendente.

---

## Achados da etapa de aprimoramento (2026-12, segunda rodada)

## R15. Treino original do U-RNN não aprende (cabeça `cls` sem gradiente)
- **Onde:** `U-RNN/code/main.py` (`accumulate_predictions`), `ED.forward` e `correction_depth`.
- **Problema:** `ED.forward` descarta o canal `cls`. O "cls" usado na perda é o `reg` limiarizado (não diferenciável), e a máscara rígida zera a saída. A perda fica constante (1,137433722615242) a partir da época 3.
- **Verificação:** o run `02-reduzido-20ep`, no modo original, ficou constante da época 3 à 13 ([history.csv](../fases/07-nowcasting-u-rnn/experimentos/resultados/02-reduzido-20ep/history.csv)).
- **Ação:** o modo `duas-cabecas` do harness treina `reg` e `cls`, sem alterar o código entregue. Não se sabe se os autores treinaram com outra versão.
- **Situação:** Documentado (contornado no harness).

## R16. Duplicata treino/teste no UrbanFlood24 Lite
- **Problema:** em `location1`, o `flood.npy` do teste `r100y_p0.5_d3h` é idêntico (SHA-256) ao do treino `r100y_p0.6_d3h`, embora as séries de chuva sejam diferentes.
- **Ação:** registrado em [experimentos](../fases/07-nowcasting-u-rnn/experimentos/README.md#linhas-de-base-e-duplicata-no-dataset) e em [dados-e-licencas](dados-e-licencas.md). As métricas foram recalculadas sem o evento. Não foi reportado aos autores (decisão da responsável).
- **Situação:** Documentado.

## R17. Seleção de modelo e avaliação no teste (upstream U-RNN)
- **Problema:** o `main.py` avalia no **teste** a cada 50 épocas e escolhe o "melhor" modelo pela perda de treino da última amostra. Não existe conjunto de validação.
- **Ação:** o harness separa 2 eventos para validação e só usa o teste com `--final-test`.
- **Situação:** Corrigido (no harness).

## R18. Detalhes do upstream U-RNN
- O `GitPython` é importado no topo de `exp_record.py`, mas não está declarado nos requirements. Corrigido com um import preguiçoso (`[2026-12]`).
- O `WarmUpCosineAnneal` usa lr = 0 na época 1, que, portanto, não altera os pesos. Documentado.
- A docstring da perda descreve um currículo (peso 10× para `cls` antes da época 500) que o código não aplica. Documentado.
- **Situação:** Corrigido / Documentado.

## R19. Linha de base ausente nas métricas do U-RNN
- **Problema:** o R² de 0,989 era apresentado sem comparação. O "evento análogo" (copiar o evento de treino com a chuva mais parecida) atinge 0,9897.
- **Ação:** [`baseline_analogo.py`](../fases/07-nowcasting-u-rnn/experimentos/baseline_analogo.py) e a tabela nos experimentos.
- **Situação:** Corrigido (por documentação nova).

## R20. Verificador de links contava 403/405/429 como OK
- **Onde:** `scripts/verificar_portfolio.py`.
- **Problema:** respostas de bloqueio ou de login eram contadas como links válidos.
- **Ação:** `_testar_url` passou a fazer HEAD e, quando recusado, GET, separando as categorias ok, redirecionado, exige_login, bloqueado_para_robos, nao_encontrado, erro_http e falha_de_rede. Relatório em [relatorio-de-links.md](relatorio-de-links.md).
- **Situação:** Corrigido.

## R21. DOI incorreto citado na PoC
- **Problema:** o README da PoC cita 10.1029/2011WR011275 para o artigo do HAND. O DOI correto é 10.1016/j.jhydrol.2011.03.051.
- **Ação:** nota no bloco de revisão da PoC (texto original preservado) e correção em [referencias.md](referencias.md).
- **Situação:** Corrigido (por nota).

## R22. Pesos do motor de risco do MVP sem fundamentação
- **Problema:** os pesos 0,45/0,30/0,20/0,05 não têm calibração documentada. A soma compensatória gera `atencao` só por suscetibilidade (HAND ALTA, sem chuva).
- **Ação:** análise de sensibilidade (OAT e Monte Carlo) e proposta metodológica em [modelagem-de-risco.md](modelagem-de-risco.md). Em 2026-12-16, a pedido da autora, o MVP ganhou o **motor v2**: o pior entre chuva e nível dispara a classe, o HAND ajusta no máximo um nível e o nível usa as cotas oficiais do AlertaBlu. A v1 continua disponível (`legacy_weighted_score`) para comparação.
- **Situação:** Parcialmente resolvido. O efeito compensatório foi eliminado; a referência de chuva e os limiares seguem sem calibração com eventos reais.

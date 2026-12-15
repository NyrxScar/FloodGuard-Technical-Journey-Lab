# Entrega final da bolsa: PoC individual

> **Esta é a entrega oficial da bolsa.** O [MVP FloodGuard](../continuidade-do-projeto/README.md)
> é uma continuidade **posterior e coletiva** e não faz parte desta entrega.

| | |
|---|---|
| **Período** | 20/07–06/08/2026 |
| **Autoria** | Nyrx (individual) |
| **Código** | [`poc-individual/`](poc-individual/) ([README original](poc-individual/README.md), com nota de revisão no topo) |
| **Status** | **Implementado e testado** (software). **Não validado** em campo |
| **Apresentação** | "Nelumbo HydroGuard": plataforma integrada para Defesa Civil, cidadãos, abrigos e resposta |

## O que a PoC demonstra

Uma cadeia **sensor → contrato JSON → contexto de suscetibilidade (HAND) →
classificação explicável**, com contingência quando faltam dados:

1. **Simulação de telemetria** (`IOT/simulator.py`): 3 estações em Blumenau × 3
   cenários de rede (normal, degradação LoRa, indisponibilidade dupla).
2. **Contrato de dados** (`TelemetryValidator`): campos, tipos, UUID v4, ISO 8601
   e limites físicos.
3. **Compactação** (`PayloadCompactor`): chaves curtas para enlaces LPWAN.
4. **Contexto HAND**: `gis/` gera o `hand_metrics.json` a partir do HAND de
   Blumenau, continuando a [Fase 6](../fases/06-suscetibilidade-hand/README.md).
5. **Motor de classificação** (`IOT/risk_engine.py`): busca espacial com KDTree
   em UTM 22S (raio de 500 m), regras que combinam nível d'água e classe HAND,
   justificativa textual e modo de contingência.

Diagrama: [arquitetura-geral.md, seção 3](../docs/arquitetura-geral.md#3-implementação-da-poc-individual-entrega-final-da-bolsa).

## Situação por componente

| Componente | Situação | Evidência |
|---|---|---|
| Simulador, contrato, compactação | **Testado** | [pytest (61 testes)](evidencias/pytest-poc-2026-12-15.txt) |
| Motor de risco e contingência | **Testado** | Idem |
| Execução ponta a ponta | **Executado** | [log](evidencias/execucao-poc-2026-12-15.txt) · [amostra da saída](evidencias/amostra-telemetry_processed_with_risk-2026-12-15.json) |
| Diferencial do HAND (mesmo nível, classes diferentes) | **Testado** por teste dedicado (1,9 m: ALERTA na várzea, ATENÇÃO no terraço). A demonstração padrão mostra 6 ALERTA e 3 CRÍTICO. *2026-12:* demonstração dedicada com o motor original e a amostra real | `test_mesmo_nivel_terreno_diferente_classes_diferentes`; [`demonstracoes/diferencial_hand.py`](demonstracoes/diferencial_hand.py) (+2 testes) |
| Pipeline HAND em script | Implementado, **não reexecutado** | Exige cerca de 2 GB de download |
| Failover LoRaWAN → Meshtastic | **Planejado**: o simulador só rotula estados. *2026-12:* desenho e protótipo **simulado** fora da PoC ([comunicacao-failover](../docs/comunicacao-failover.md)); não integrado | [R4](../docs/revisao-tecnica.md#r4-failover-automático-lorawan--meshtastic-com-debounce-poc) |
| Hardware, API Node, app, push, PostGIS | **Planejado** (README da PoC, parte 2) | — |

### Como executar

```bash
cd entrega-final/poc-individual
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-testes.txt
python IOT/simulator.py && python IOT/risk_engine.py   # sem matriz HAND, roda em contingência
python -m pytest -v tests
```

`data/processed/hand_metrics.json` (19,5 MB) não é versionado. Para gerá-lo, rode
`gis/export_hand_json.py` sobre um `hand.tif` (ver [reprodutibilidade](../docs/reprodutibilidade.md#1-poc-individual-entrega-finalpoc-individual)).
Os testes usam uma **amostra real** de 153 pontos, que fica versionada em `tests/fixtures/`.

## Feedback da banca (resumo)

**Pontos positivos:**
- Forte orientação ao usuário e à operação (abrigos, SOS, confirmação de alertas).
- Arquitetura de plataforma coerente com PostGIS.
- **Escopo futuro separado explicitamente da PoC** possível no prazo.
- Motor multicritério.
- Empatia, clareza visual, tradução técnica para leigos e fechamento orientado a negócio.

**Oportunidades de melhoria, e como cada uma foi tratada no portfólio:**

| Oportunidade | Tratamento |
|---|---|
| Reduzir o MVP ao fluxo crítico: ingestão → risco → validação pela Defesa Civil → alerta → abrigo | Recomendado em [arquitetura-geral, seção 6](../docs/arquitetura-geral.md#6-próximo-passo-conceitual-recomendado) |
| Separar perigo, exposição e vulnerabilidade | [Glossário](../docs/glossario.md#risco-e-componentes) e [R11](../docs/revisao-tecnica.md#r11-suscetibilidade--perigo--exposição--vulnerabilidade--risco). O motor da PoC estima **perigo contextualizado pela suscetibilidade**, não risco |
| LoRaWAN (estrela de estrelas) ≠ Meshtastic (mesh sobre LoRa) | [Arquitetura, seção 2](../docs/arquitetura-geral.md#2-arquitetura-conceitual-fim-a-fim) e [tutorial](../materiais-educacionais/tutoriais/04-lora-meshtastic-e-mesh.md) |
| Privacidade, autenticação e prioridade de SOS | Pendente (não implementado na PoC nem no MVP) |
| Validar com a Defesa Civil e em campo | Pendente: **nenhuma validação de campo foi feita** |

O texto completo do feedback é material dos orientadores e fica guardado
localmente, sem versionamento: `material-orientadores/feedback-apresentacao-individual.txt`.

## Limitações

- Os limiares (nível 2,5 / 1,2 / 0,8 m e chuva 30 mm; na contingência, 2,2 / 1,5 / 0,8 m e 20 mm) e o peso HAND 0,60 são **demonstrativos**, sem calibração com eventos observados.
- As leituras são simuladas e determinísticas.
- A compactação mede bytes de JSON minificado, não um payload binário LoRa real.
- A origem do DEM da matriz HAND está documentada só pelo código ([R14](../docs/revisao-tecnica.md#r14-origem-do-dem-usado-na-fase-6-e-na-poc)).

## Relação com as fases

| Fase | Contribuição para a PoC |
|---|---|
| [03](../fases/03-unimesh-meshtastic-lora/README.md) | Restrição de banda do LoRa leva à compactação e aos estados de rede |
| [04](../fases/04-setup-tecnico/README.md) | Planta conceitual da arquitetura |
| [05](../fases/05-ndvi/README.md) | Ideia de limiar → *trigger* |
| [06](../fases/06-suscetibilidade-hand/README.md) | HAND de Blumenau (insumo direto) |
| [08](../fases/08-integracao-lora-json/README.md) | Requisitos de JSON e alertas |
| [07](../fases/07-nowcasting-u-rnn/README.md) | Só no roadmap (não integrado) |

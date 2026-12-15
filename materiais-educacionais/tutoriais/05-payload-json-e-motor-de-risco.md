# 5. Payload JSON e motor de risco (PoC)

*Nível: intermediário · Fase de origem: [08](../../fases/08-integracao-lora-json/README.md) e [entrega final](../../entrega-final/README.md) · Escrito em 2026-12*

## Fundamentos

### Contrato de dados
Antes de transmitir, combine **o que** é uma mensagem válida. O
`TelemetryValidator` da PoC exige:

| Campo | Regra |
|---|---|
| `message_id` | UUID **v4** (deduplicação na malha) |
| `station_id` | Pertence à topologia cadastrada |
| `timestamp` | ISO 8601 |
| `network_status` | `connected`, `debouncing`, `fallback_active` ou `unavailable` |
| `battery.level_percent` | 0–100 |
| `readings.water_level_m` | 0–20 m (limite físico) |
| `readings.rainfall_accumulated_mm` | 0–500 mm |
| `simulated_mqtt_topic`, `simulation_processing_time_ms` | Obrigatórios |

Um payload fora do contrato é **rejeitado antes** de chegar ao motor. Um sensor
com defeito que manda 80 m de nível não pode disparar um alerta.

### Compactação
`PayloadCompactor` troca chaves longas por curtas (`message_id` → `mid`,
`water_level_m` → `wl`...). Na demonstração: **445 → 175 bytes (−60,67 %)**.
É uma estimativa com JSON: um enlace LoRa real usaria codificação binária
(CBOR, Protobuf ou bytes fixos).

### Do ponto ao terreno: KDTree em UTM
A estação tem lat/lon. A matriz HAND também. Para achar o ponto HAND mais
próximo **em metros**, a PoC projeta tudo para UTM 22S (EPSG:31982) e monta uma
`scipy.spatial.KDTree`. Se o ponto mais próximo estiver a mais de **500 m**, o
motor não confia no contexto e entra em **contingência**.

### Regras explicáveis
| Condição (com HAND) | Classe |
|---|---|
| nível ≥ 2,5 m | **CRÍTICO** (independe do HAND) |
| nível ≥ 1,2 m e peso HAND ≥ 0,60 (classes ALTA ou MÉDIA) | **ALERTA** |
| nível ≥ 1,2 m e peso < 0,60 (BAIXA ou MUITO_BAIXA) | **ATENÇÃO** |
| chuva > 30 mm ou nível > 0,8 m | **ATENÇÃO** |
| caso contrário | SEGURO |

Pesos por classe HAND: ALTA (≤ 3 m) 1,00 · MÉDIA (3–10 m) 0,60 · BAIXA (10–25 m)
0,25 · MUITO_BAIXA (> 25 m) 0,05.

**Contingência** (sem HAND): ≥ 2,2 m CRÍTICO · ≥ 1,5 m ALERTA · ≥ 0,8 m ou
chuva > 20 mm ATENÇÃO. É **mais conservadora**: sem conhecer o terreno, erra
para o lado da cautela.

Cada classificação vem com uma **justificativa em texto**, por exemplo: "Nível de
água moderado (1.9m) em zona de elevada vulnerabilidade topográfica (HAND 1.79m
- Classe ALTA)".

### Atenção ao vocabulário
O motor combina **perigo** (nível d'água) e **suscetibilidade** (HAND). Ele não
considera exposição nem vulnerabilidade, então, rigorosamente, não estima
**risco** ([R11](../../docs/revisao-tecnica.md#r11-suscetibilidade--perigo--exposição--vulnerabilidade--risco)).

## Prática guiada (offline)

```bash
cd entrega-final/poc-individual
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-testes.txt
python IOT/simulator.py        # gera 9 payloads em data/input/ e um mapa HTML
python IOT/risk_engine.py      # sem a matriz HAND: modo contingência
python -m pytest -v tests      # 63 testes (2026-12); a fixture tem 153 pontos HAND reais
```

Leia, nesta ordem:
1. [`tests/test_simulator.py`](../../entrega-final/poc-individual/tests/test_simulator.py): o contrato, um caso por regra.
2. [`tests/test_risk_engine.py`](../../entrega-final/poc-individual/tests/test_risk_engine.py): o teste `test_mesmo_nivel_terreno_diferente_classes_diferentes` mostra o valor do HAND (1,9 m dá ALERTA na várzea e ATENÇÃO no terraço).
3. [Amostra real da saída](../../entrega-final/evidencias/amostra-telemetry_processed_with_risk-2026-12-15.json).

## Limitações para discutir
- O nível de régua (`water_level_m`) é relativo ao zero de cada estação; 2,5 m não significa o mesmo em rios diferentes.
- Os limiares não foram calibrados com eventos reais.
- Os estados de rede são rótulos; não há failover real (veja o [protótipo didático](04-lora-meshtastic-e-mesh.md#laboratório-failover-simulado-2026-12)).

### Laboratório: quanto o resultado depende dos pesos? (2026-12)
O motor do **MVP** soma HAND, chuva, nível e tendência com pesos 0,45/0,30/0,20/0,05, sem
calibração documentada. [`exemplos/sensibilidade_motor_risco.py`](../exemplos/sensibilidade_motor_risco.py)
importa o `risk_rules.py` real e mede, numa grade de 588 cenários:
- **casos-limite da soma compensatória**: um ponto de HAND ALTA, sem chuva e com rio a zero, já sai em
  `atencao` (0,475); um ponto de HAND MUITO BAIXA, com chuva e nível no máximo, não passa de `alerta` (0,573);
- **um peso por vez, ±20 %**: o HAND muda 7–8 % das classes, a chuva cerca de 6 %, o nível 4,3 % e a tendência 0,5–1,5 %;
- **Monte Carlo (Dirichlet)**: com incerteza moderada nos pesos (HAND 0,45 ± 0,08), 12,7 % dos cenários mudam
  de classe em média (p95: 25 %).

```bash
cd materiais-educacionais/exemplos && python sensibilidade_motor_risco.py
```
Discussão completa (perigo × exposição × vulnerabilidade, fontes de dados e validação):
[modelagem-de-risco.md](../../docs/modelagem-de-risco.md).

Próximo passo: [exercícios da Fase 8](../exercicios.md#fase-8-e-poc-json-e-motor-de-risco).

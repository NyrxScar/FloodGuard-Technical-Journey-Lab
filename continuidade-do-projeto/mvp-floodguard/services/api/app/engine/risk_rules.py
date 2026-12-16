"""
Constantes e regras puras do motor de risco — pesos, referências de
normalização, limiares de classificação e ações operacionais recomendadas.

Nada aqui depende de banco, rede ou I/O — só números e funções puras, para
ficar fácil de testar e auditar (mesmo espírito de transparência do motor
demonstrativo em americas_techguard_final_poc/src/risk_engine.py, de onde
vem RAINFALL_REFERENCE_MM).

IMPORTANTE: pesos, referências e limiares são valores demonstrativos de PoC
— não calibrados com dados reais de campo. Ver docs/motor-de-risco.md e
docs/limitacoes.md.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Motor v2 (2026-12): gatilho de perigo + modulação qualitativa pelo HAND.
#
# Por que mudou: a v1 somava 0,45·HAND + 0,30·chuva + 0,20·nível + 0,05·tendência.
# Numa soma, um fator compensa os outros: HAND alto num dia seco, com o rio a
# zero, já saía "atencao" (0,475), e o pior caso em terreno alto nunca passava
# de "alerta". Os pesos não tinham calibração, e uma incerteza moderada neles
# mudava a classe de ~13 % dos cenários (docs/modelagem-de-risco.md do
# portfólio, seção 3).
#
# Regra v2 (não compensatória, sem pesos novos):
#   1. Perigo dinâmico = max(fator de chuva, fator de nível). Só ele DISPARA
#      classe (mesmos limiares RISK_THRESHOLDS da v1).
#   2. O HAND MODULA, no máximo um nível, e só nos extremos:
#      - suscetibilidade alta (peso >= HAND_HIGH_MIN): atencao -> alerta,
#        alerta -> critico;
#      - suscetibilidade muito baixa (peso <= HAND_VERY_LOW_MAX):
#        alerta -> atencao.
#      "seguro" nunca sobe (dia seco não gera alerta) e "critico" nunca desce
#      (evento extremo ultrapassa a proteção do terreno).
#   3. A tendência (duas leituras, ruidosa) não muda a classe: entra na
#      explicação e na posição do score dentro da faixa da classe.
# Continua sendo um motor DEMONSTRATIVO: as referências de normalização e os
# limiares não foram calibrados com eventos observados.
# ---------------------------------------------------------------------------
ENGINE_VERSION = "2.0"
RISK_LEVELS = ["seguro", "atencao", "alerta", "critico"]

# Classes HAND extremas (pesos de spatial_context.HAND_CLASSES_BY_ID:
# alta 0.9, média 0.6, baixa 0.3, muito baixa 0.1).
HAND_HIGH_MIN = 0.75
HAND_VERY_LOW_MAX = 0.15

# Peso que a tendência tem na posição DENTRO da faixa da classe (não na classe).
TREND_POSITION_SHARE = 0.25

# --- Legado (v1): pesos da soma ponderada, mantidos só para comparação e para
# a análise de sensibilidade do portfólio. NÃO são usados pelo motor v2. ---
# Pesos da fórmula de fusão — somam 1.0.
WEIGHT_HAND = 0.45
WEIGHT_RAINFALL = 0.30
WEIGHT_WATER_LEVEL = 0.20
WEIGHT_TREND = 0.05

# Chuva acumulada (mm) considerada "extrema" para normalização — mesmo valor
# de referência usado em americas_techguard_final_poc/src/risk_engine.py
# (RAINFALL_REFERENCE_MM), mantido para consistência entre as duas PoCs.
RAINFALL_REFERENCE_MM = 150.0

# Nível d'água (m) considerado crítico para normalização — v1, LEGADO.
# Valor demonstrativo; 3,0 m é só "Observação" na régua oficial de Blumenau.
WATER_LEVEL_REFERENCE_M = 3.0

# v2: cotas OFICIAIS do rio Itajaí-Açu na régua de Blumenau (Defesa Civil de
# Blumenau / AlertaBlu, "Critérios do Nível do Rio", consultado em 2026-12-16):
#   0–3 m Normalidade | 3–4 m Observação | 4–6 m Atenção | 6–8 m Alerta |
#   acima de 8 m Alerta Máximo.
# Mapeadas para as 4 classes do motor: < 3 m seguro; 3–6 m atencao
# (Observação + Atenção); 6–8 m alerta; >= 8 m critico. O fator é linear
# por partes e cruza os limiares de classe (0,25 / 0,50 / 0,75) exatamente
# nas cotas. Vale para a RÉGUA OFICIAL; outros sensores precisam das próprias
# cotas de referência.
OFFICIAL_LEVEL_QUOTAS_M = (0.0, 3.0, 6.0, 8.0, 10.0)
OFFICIAL_LEVEL_FACTORS = (0.0, 0.25, 0.50, 0.75, 1.0)

# Variação de nível d'água (m, entre duas leituras) que empurra o fator de
# tendência para o extremo (1.0 = subindo forte, 0.0 = descendo forte).
# 0.5 é o centro neutro (nível estável ou tendência desconhecida).
TREND_NEUTRAL = 0.5
TREND_REFERENCE_DELTA_M = 0.5

# Confiança da análise — demonstrativa, não estatística. Cai quando o
# contexto espacial HAND não está disponível (fallback), porque a fusão
# passa a depender só de chuva + nível d'água + tendência.
CONFIDENCE_WITH_SPATIAL_CONTEXT = 0.95
CONFIDENCE_FALLBACK = 0.55

RISK_THRESHOLDS = [
    (0.25, "seguro"),
    (0.50, "atencao"),
    (0.75, "alerta"),
    (1.01, "critico"),  # 1.01 para incluir 1.0 na faixa crítica com <
]

# AÇÃO OPERACIONAL RECOMENDADA — texto dirigido ao OPERADOR / Defesa Civil,
# nunca ao cidadão. É instrução de plantão: o que a equipe faz agora.
#
# O que a plataforma NÃO faz aqui, por decisão de projeto: determinar
# evacuação, ordenar deslocamento ou garantir segurança. O FloodGuard é um
# apoio à decisão — não tem autoridade para nenhuma dessas coisas. No nível
# crítico ele aponta o plano de contingência e devolve a decisão a quem a
# tem ("conforme validação da Defesa Civil"). O texto anterior deste nível
# dizia "considerar evacuação preventiva", o que colocava o motor decidindo
# evacuação sozinho.
#
# A orientação equivalente para o CIDADÃO é outra camada, demonstrativa e
# só no frontend — apps/web/src/lib/alertMessaging.ts::getPublicGuidance.
# Não trafega por este contrato de API nesta fase.
RECOMMENDED_ACTIONS = {
    "seguro": "Manter o acompanhamento da região e das fontes oficiais.",
    "atencao": "Acompanhar a evolução das condições e manter a equipe atenta a novas atualizações.",
    "alerta": (
        "Reforçar o monitoramento da área, verificar as informações "
        "disponíveis e preparar a comunicação preventiva à população."
    ),
    "critico": (
        "Priorizar a verificação da área e executar as medidas previstas no "
        "plano de contingência, conforme validação da Defesa Civil."
    ),
}


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def classify_risk(score: float) -> str:
    for threshold, label in RISK_THRESHOLDS:
        if score < threshold:
            return label
    return "critico"


def rainfall_factor(rainfall_mm: float) -> float:
    return clamp(rainfall_mm / RAINFALL_REFERENCE_MM)


def water_level_factor(water_level_m: float) -> float:
    """Fator 0–1 pelas cotas oficiais de Blumenau (interpolação linear por partes)."""
    q, f = OFFICIAL_LEVEL_QUOTAS_M, OFFICIAL_LEVEL_FACTORS
    if water_level_m <= q[0]:
        return 0.0
    for i in range(1, len(q)):
        if water_level_m <= q[i]:
            return f[i - 1] + (f[i] - f[i - 1]) * (water_level_m - q[i - 1]) / (q[i] - q[i - 1])
    return 1.0


def legacy_water_level_factor(water_level_m: float) -> float:
    """Fator da v1 (nível / 3,0 m). Só para comparação."""
    return clamp(water_level_m / WATER_LEVEL_REFERENCE_M)


def trend_factor(water_level_m: float, previous_water_level_m: float | None) -> float:
    """
    0.5 = estável ou tendência desconhecida (sem leitura anterior).
    > 0.5 = nível subindo; < 0.5 = nível descendo.
    """
    if previous_water_level_m is None:
        return TREND_NEUTRAL
    delta = water_level_m - previous_water_level_m
    return clamp(TREND_NEUTRAL + (delta / TREND_REFERENCE_DELTA_M) * TREND_NEUTRAL)


def recommended_action(risk_level: str) -> str:
    """Ação OPERACIONAL (Defesa Civil / operador) para o nível informado."""
    return RECOMMENDED_ACTIONS[risk_level]


def legacy_weighted_score(hand_weight: float | None, rainfall: float, water_level: float, trend: float) -> float:
    """Score da v1 (soma ponderada). Só para comparação; o motor usa combine()."""
    if hand_weight is None:
        rest = WEIGHT_RAINFALL + WEIGHT_WATER_LEVEL + WEIGHT_TREND
        return clamp((WEIGHT_RAINFALL * rainfall + WEIGHT_WATER_LEVEL * water_level + WEIGHT_TREND * trend) / rest)
    return clamp(WEIGHT_HAND * hand_weight + WEIGHT_RAINFALL * rainfall + WEIGHT_WATER_LEVEL * water_level + WEIGHT_TREND * trend)


def hazard_index(rainfall: float, water_level: float) -> float:
    """Perigo dinâmico 0–1: o PIOR entre chuva e nível (não compensatório)."""
    return clamp(max(rainfall, water_level))


def _band(index: float) -> tuple[int, float]:
    """(nível 0–3, posição 0–1 dentro da faixa) para um índice 0–1."""
    lower = 0.0
    for level, (upper, _) in enumerate(RISK_THRESHOLDS):
        top = min(upper, 1.0)
        if index < upper:
            width = top - lower
            return level, clamp((index - lower) / width) if width > 0 else 0.0
        lower = upper
    return len(RISK_LEVELS) - 1, 1.0


def hand_modulation(level: int, hand_weight: float | None) -> int:
    """Deslocamento de classe (-1, 0 ou +1) causado pelo HAND. Ver regra no topo."""
    if hand_weight is None:
        return 0
    if hand_weight >= HAND_HIGH_MIN and level in (1, 2):
        return +1
    if hand_weight <= HAND_VERY_LOW_MAX and level == 2:
        return -1
    return 0


def combine(hand_weight: float | None, rainfall: float, water_level: float, trend: float) -> tuple[float, str, int]:
    """Motor v2. Retorna (score 0–1, classe, deslocamento aplicado pelo HAND).

    O score é coerente com a classe: classify_risk(score) == classe. Dentro da
    faixa da classe, a posição combina o perigo (75 %) e a tendência (25 %).
    """
    index = hazard_index(rainfall, water_level)
    level, position = _band(index)
    shift = hand_modulation(level, hand_weight)
    final = level + shift
    position = clamp((1 - TREND_POSITION_SHARE) * position + TREND_POSITION_SHARE * trend)
    score = clamp((final + min(position, 0.999)) / len(RISK_LEVELS))
    if final == len(RISK_LEVELS) - 1 and index >= 1.0:
        score = 1.0
    return score, RISK_LEVELS[final], shift


"""Propriedades do motor de risco v2 (gatilho de perigo + modulação pelo HAND)."""

import itertools

import pytest

from app.engine import risk_engine, risk_rules
from app.schemas.risk import RiskEvaluationRequest

ALTA, MEDIA, BAIXA, MUITO_BAIXA = 0, 1, 2, 3


def _request(**overrides):
    defaults = dict(latitude=-26.9, longitude=-49.07, rainfall_mm=0, water_level_m=0)
    defaults.update(overrides)
    return RiskEvaluationRequest(**defaults)


def test_dia_seco_em_terreno_suscetivel_e_seguro():
    """A v1 dava 'atencao' (0,475) só pela suscetibilidade, sem chuva e com o rio a zero."""
    result = risk_engine.evaluate(_request(hand_class_id=ALTA))
    assert result.risk_level == "seguro"
    legacy = risk_rules.legacy_weighted_score(0.9, 0.0, 0.0, risk_rules.TREND_NEUTRAL)
    assert risk_rules.classify_risk(legacy) == "atencao"  # registro do comportamento antigo


def test_evento_extremo_e_critico_mesmo_em_terreno_alto():
    """A v1 nunca passava de 'alerta' para HAND muito baixo."""
    result = risk_engine.evaluate(
        _request(rainfall_mm=150, water_level_m=10.0, previous_water_level_m=9.5, hand_class_id=MUITO_BAIXA)
    )
    assert result.risk_level == "critico"


def test_um_unico_indicador_extremo_dispara_sem_ser_diluido():
    """Não compensatório: rio acima da cota de Alerta Máximo (8 m), sem chuva, é crítico."""
    result = risk_engine.evaluate(_request(rainfall_mm=0, water_level_m=8.5))
    assert result.risk_level == "critico"


@pytest.mark.parametrize(
    "hand_class, esperado",
    [(ALTA, "alerta"), (MEDIA, "atencao"), (BAIXA, "atencao"), (MUITO_BAIXA, "atencao")],
)
def test_hand_modula_atencao(hand_class, esperado):
    # 4,5 m: cota oficial de Atenção (4–6 m) -> faixa 'atencao'
    result = risk_engine.evaluate(_request(water_level_m=4.5, hand_class_id=hand_class))
    assert result.risk_level == esperado


@pytest.mark.parametrize(
    "hand_class, esperado",
    [(ALTA, "critico"), (MEDIA, "alerta"), (BAIXA, "alerta"), (MUITO_BAIXA, "atencao")],
)
def test_hand_modula_alerta(hand_class, esperado):
    # 7,0 m: cota oficial de Alerta (6–8 m) -> faixa 'alerta'
    result = risk_engine.evaluate(_request(water_level_m=7.0, hand_class_id=hand_class))
    assert result.risk_level == esperado


def test_explicacao_diz_quando_o_hand_mudou_a_classe():
    up = risk_engine.evaluate(_request(water_level_m=7.0, hand_class_id=ALTA))
    down = risk_engine.evaluate(_request(water_level_m=7.0, hand_class_id=MUITO_BAIXA))
    same = risk_engine.evaluate(_request(water_level_m=7.0, hand_class_id=MEDIA))
    assert "elevou a classe" in up.explanation
    assert "reduziu a classe" in down.explanation
    assert "classe em um nível" not in same.explanation


def test_tendencia_nao_muda_a_classe_mas_move_o_score():
    subindo = risk_engine.evaluate(_request(water_level_m=7.0, previous_water_level_m=6.5, hand_class_id=MEDIA))
    descendo = risk_engine.evaluate(_request(water_level_m=7.0, previous_water_level_m=7.5, hand_class_id=MEDIA))
    assert subindo.risk_level == descendo.risk_level == "alerta"
    assert subindo.risk_score > descendo.risk_score


def test_score_coerente_com_a_classe_em_toda_a_grade():
    chuvas = [0, 20, 40, 75, 100, 120, 150, 200]
    niveis = [0, 1.0, 2.9, 3.0, 4.5, 6.0, 7.0, 8.0, 9.5, 12.0]
    anteriores = [None, 0.0, 2.0]
    classes = [None, ALTA, MEDIA, BAIXA, MUITO_BAIXA]
    for chuva, nivel, anterior, hand in itertools.product(chuvas, niveis, anteriores, classes):
        r = risk_engine.evaluate(
            _request(rainfall_mm=chuva, water_level_m=nivel, previous_water_level_m=anterior, hand_class_id=hand)
        )
        assert 0.0 <= r.risk_score <= 1.0
        assert risk_rules.classify_risk(r.risk_score) == r.risk_level
        # HAND nunca move mais de um nível em relação ao perigo puro
        sem_hand = risk_engine.evaluate(
            _request(rainfall_mm=chuva, water_level_m=nivel, previous_water_level_m=anterior)
        )
        diff = risk_rules.RISK_LEVELS.index(r.risk_level) - risk_rules.RISK_LEVELS.index(sem_hand.risk_level)
        assert diff in (-1, 0, 1)
        if sem_hand.risk_level in ("seguro", "critico"):
            assert diff == 0


@pytest.mark.parametrize(
    "nivel, classe",
    [(2.9, "seguro"), (3.0, "atencao"), (5.9, "atencao"), (6.0, "alerta"), (7.9, "alerta"), (8.0, "critico")],
)
def test_nivel_segue_as_cotas_oficiais_de_blumenau(nivel, classe):
    """Cotas do AlertaBlu: 3 m Observação, 4 m Atenção, 6 m Alerta, 8 m Alerta Máximo."""
    result = risk_engine.evaluate(_request(water_level_m=nivel))
    assert result.risk_level == classe


def test_tres_metros_deixou_de_ser_critico():
    """Na v1, 3,0 m saturava o fator de nível; na régua oficial, 3 m é só Observação."""
    assert risk_rules.legacy_water_level_factor(3.0) == 1.0
    assert risk_rules.water_level_factor(3.0) == pytest.approx(0.25)

"""Testes do motor de risco (RiskEngine): KDTree, regras e contingência."""

from __future__ import annotations

import pytest

from conftest import escrever_hand
from risk_engine import MAX_HAND_DISTANCE_METERS, RiskEngine

# Ponto de referência: estação ATG_BLU_001
LAT, LON = -26.9165, -49.0715


def ponto(hand_m, classe, peso, lat=LAT, lon=LON, pid="P"):
    return {
        "id": pid,
        "latitude": lat,
        "longitude": lon,
        "hand_m": hand_m,
        "classe": classe,
        "peso_risco": peso,
    }


def leitura(water, rain=0.0, lat=LAT, lon=LON):
    return {
        "readings": {"water_level_m": water, "rainfall_accumulated_mm": rain},
        "location": {"latitude": lat, "longitude": lon},
    }


@pytest.fixture
def engine_varzea(tmp_path):
    return RiskEngine(escrever_hand(tmp_path, [ponto(1.5, "ALTA", 1.0)]))


@pytest.fixture
def engine_terraco(tmp_path):
    return RiskEngine(escrever_hand(tmp_path, [ponto(15.0, "BAIXA", 0.25)]))


# ----------------------------------------------------------------------------
# Carregamento e busca espacial
# ----------------------------------------------------------------------------


def test_amostra_real_e_indexada(hand_amostra_path):
    eng = RiskEngine(hand_amostra_path)
    assert len(eng.hand_data) == 153
    assert eng.kdtree is not None


def test_kdtree_retorna_o_ponto_mais_proximo_em_metros(tmp_path):
    # ~111 m e ~333 m ao norte da estação (1e-3 grau de latitude ≈ 110,8 m)
    pontos = [
        ponto(9.0, "MEDIA", 0.6, lat=LAT + 0.003, pid="longe"),
        ponto(2.0, "ALTA", 1.0, lat=LAT + 0.001, pid="perto"),
    ]
    eng = RiskEngine(escrever_hand(tmp_path, pontos))
    achado, dist = eng.buscar_hand_mais_proximo(LAT, LON)
    assert achado["id"] == "perto"
    assert dist == pytest.approx(110.8, abs=2.0)


def test_estacao_real_casa_com_hand_da_amostra(hand_amostra_path):
    """Reproduz a evidência do README: ATG_BLU_001 → HAND 1,79 m a 29,44 m."""
    eng = RiskEngine(hand_amostra_path)
    achado, dist = eng.buscar_hand_mais_proximo(LAT, LON)
    assert achado["hand_m"] == pytest.approx(1.79)
    assert achado["classe"] == "ALTA"
    assert dist == pytest.approx(29.44, abs=0.01)


def test_arquivo_hand_ausente_ativa_contingencia(tmp_path):
    eng = RiskEngine(tmp_path / "nao_existe.json")
    r = eng.calcular_risco_estacao(leitura(1.6))
    assert r["contingency_mode"] is True
    assert r["topographic_susceptibility"] == "INDETERMINADO"
    assert r["risk_classification"] == "ALERTA"


def test_arquivo_hand_corrompido_ativa_contingencia(tmp_path):
    caminho = tmp_path / "hand_metrics.json"
    caminho.write_text("{ isto não é json", encoding="utf-8")
    eng = RiskEngine(caminho)
    assert eng.kdtree is None
    assert eng.calcular_risco_estacao(leitura(0.1))["contingency_mode"] is True


def test_ponto_alem_do_raio_maximo_usa_contingencia(tmp_path):
    # 0,01 grau de latitude ≈ 1,1 km > 500 m
    eng = RiskEngine(escrever_hand(tmp_path, [ponto(1.0, "ALTA", 1.0, lat=LAT + 0.01)]))
    r = eng.calcular_risco_estacao(leitura(1.0))
    assert r["contingency_mode"] is True
    assert r["hand_match_distance_m"] > MAX_HAND_DISTANCE_METERS


def test_payload_sem_localizacao_usa_contingencia(engine_varzea):
    r = engine_varzea.calcular_risco_estacao({"readings": {"water_level_m": 3.0}})
    assert r["contingency_mode"] is True
    assert r["risk_classification"] == "CRITICO"


# ----------------------------------------------------------------------------
# Regras com contexto HAND
# ----------------------------------------------------------------------------


@pytest.mark.parametrize("water", [2.5, 3.0, 19.9])
def test_critico_independe_do_hand(engine_varzea, engine_terraco, water):
    """Limiar de emergência (≥ 2,5 m) não considera o terreno."""
    assert engine_varzea.calcular_risco_estacao(leitura(water))["risk_classification"] == "CRITICO"
    assert engine_terraco.calcular_risco_estacao(leitura(water))["risk_classification"] == "CRITICO"


def test_mesmo_nivel_terreno_diferente_classes_diferentes(engine_varzea, engine_terraco):
    """Diferencial declarado no README: 1,9 m em várzea = ALERTA; em terraço = ATENÇÃO."""
    assert engine_varzea.calcular_risco_estacao(leitura(1.9))["risk_classification"] == "ALERTA"
    assert engine_terraco.calcular_risco_estacao(leitura(1.9))["risk_classification"] == "ATENCAO"


def test_peso_exatamente_060_conta_como_alto(tmp_path):
    eng = RiskEngine(escrever_hand(tmp_path, [ponto(5.0, "MEDIA", 0.60)]))
    assert eng.calcular_risco_estacao(leitura(1.2))["risk_classification"] == "ALERTA"


@pytest.mark.parametrize(
    "water,rain,esperado",
    [
        (0.81, 0.0, "ATENCAO"),  # cota inicial
        (0.5, 30.1, "ATENCAO"),  # chuva acumulada
        (0.8, 30.0, "SEGURO"),  # limites são estritos (>)
        (0.0, 0.0, "SEGURO"),
    ],
)
def test_regras_abaixo_de_12m(engine_varzea, water, rain, esperado):
    assert engine_varzea.calcular_risco_estacao(leitura(water, rain))["risk_classification"] == esperado


def test_saida_e_explicavel(engine_varzea):
    r = engine_varzea.calcular_risco_estacao(leitura(1.9))
    assert set(r) == {
        "hand_value_m",
        "hand_risk_factor",
        "topographic_susceptibility",
        "hand_match_distance_m",
        "risk_classification",
        "risk_justification",
        "contingency_mode",
    }
    assert "1.9m" in r["risk_justification"] and "ALTA" in r["risk_justification"]


# ----------------------------------------------------------------------------
# Regras de contingência (sem HAND)
# ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "water,rain,esperado",
    [
        (2.2, 0, "CRITICO"),
        (1.5, 0, "ALERTA"),
        (0.8, 0, "ATENCAO"),
        (0.0, 20.1, "ATENCAO"),
        (0.79, 20.0, "SEGURO"),
    ],
)
def test_limiares_de_contingencia(tmp_path, water, rain, esperado):
    eng = RiskEngine(tmp_path / "ausente.json")
    r = eng.calcular_risco_estacao(leitura(water, rain))
    assert r["risk_classification"] == esperado
    assert r["contingency_mode"] is True


def test_contingencia_e_mais_conservadora_que_regra_com_hand_em_terraco(engine_terraco, tmp_path):
    """Sem HAND, 2,2 m já é CRÍTICO; com HAND de terraço, 2,2 m é ATENÇÃO.

    Documenta uma escolha de projeto: na ausência de contexto, o motor erra
    para o lado da cautela.
    """
    sem_hand = RiskEngine(tmp_path / "ausente.json")
    assert sem_hand.calcular_risco_estacao(leitura(2.2))["risk_classification"] == "CRITICO"
    assert engine_terraco.calcular_risco_estacao(leitura(2.2))["risk_classification"] == "ATENCAO"

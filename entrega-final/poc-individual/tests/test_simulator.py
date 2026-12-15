"""Testes do simulador IoT, do validador de contrato e do compactador."""

from __future__ import annotations

import copy
import json
import uuid

import pytest

from simulator import (
    ESTADOS_REDE_VALIDOS,
    TOPOLOGIA_CADASTRADA,
    IoTSimulator,
    PayloadCompactor,
    TelemetryValidator,
    gerar_mapa_interativo,
)

TOPOLOGIA = set(TOPOLOGIA_CADASTRADA)


# ----------------------------------------------------------------------------
# TelemetryValidator — contrato do payload
# ----------------------------------------------------------------------------


def test_payload_valido_nao_gera_erros(payload_valido):
    assert TelemetryValidator.validar_payload(payload_valido, TOPOLOGIA) == []


@pytest.mark.parametrize(
    "campo",
    [
        "message_id",
        "station_id",
        "timestamp",
        "network_status",
        "simulated_mqtt_topic",
        "simulation_processing_time_ms",
        "readings",
        "battery",
    ],
)
def test_campo_obrigatorio_ausente(payload_valido, campo):
    del payload_valido[campo]
    erros = TelemetryValidator.validar_payload(payload_valido, TOPOLOGIA)
    assert erros == [f"Campo obrigatório ausente: {campo}"]


def test_message_id_precisa_ser_uuid_v4(payload_valido):
    payload_valido["message_id"] = str(uuid.uuid1())  # UUID válido, mas versão 1
    erros = TelemetryValidator.validar_payload(payload_valido, TOPOLOGIA)
    assert any("UUID v4" in e for e in erros)


def test_message_id_texto_invalido(payload_valido):
    payload_valido["message_id"] = "nao-e-uuid"
    assert TelemetryValidator.validar_payload(payload_valido, TOPOLOGIA)


def test_estacao_fora_da_topologia(payload_valido):
    payload_valido["station_id"] = "ATG_XXX_999"
    erros = TelemetryValidator.validar_payload(payload_valido, TOPOLOGIA)
    assert any("topologia" in e for e in erros)


def test_timestamp_fora_do_iso_8601(payload_valido):
    payload_valido["timestamp"] = "15/12/2026 10:00"
    erros = TelemetryValidator.validar_payload(payload_valido, TOPOLOGIA)
    assert any("ISO 8601" in e for e in erros)


def test_status_de_rede_desconhecido(payload_valido):
    payload_valido["network_status"] = "satellite"
    erros = TelemetryValidator.validar_payload(payload_valido, TOPOLOGIA)
    assert any("network_status" in e for e in erros)


@pytest.mark.parametrize("nivel", [-1, 100.1, "90", None])
def test_bateria_invalida(payload_valido, nivel):
    payload_valido["battery"] = {"level_percent": nivel}
    erros = TelemetryValidator.validar_payload(payload_valido, TOPOLOGIA)
    assert any("bateria" in e for e in erros)


@pytest.mark.parametrize(
    "campo,valor,trecho",
    [
        ("water_level_m", -0.1, "water_level_m"),
        ("water_level_m", 20.01, "water_level_m"),
        ("rainfall_accumulated_mm", -1, "rainfall_accumulated_mm"),
        ("rainfall_accumulated_mm", 500.1, "rainfall_accumulated_mm"),
    ],
)
def test_leituras_fora_dos_limites_fisicos(payload_valido, campo, valor, trecho):
    payload_valido["readings"][campo] = valor
    erros = TelemetryValidator.validar_payload(payload_valido, TOPOLOGIA)
    assert any(trecho in e for e in erros)


def test_limites_fisicos_inclusivos(payload_valido):
    payload_valido["readings"] = {"water_level_m": 20.0, "rainfall_accumulated_mm": 0}
    payload_valido["battery"] = {"level_percent": 0}
    assert TelemetryValidator.validar_payload(payload_valido, TOPOLOGIA) == []


# ----------------------------------------------------------------------------
# PayloadCompactor
# ----------------------------------------------------------------------------


def test_compactacao_preserva_valores(payload_valido):
    c = PayloadCompactor.compactar(payload_valido)
    assert c == {
        "mid": payload_valido["message_id"],
        "sid": "ATG_BLU_001",
        "ts": payload_valido["timestamp"],
        "net": "connected",
        "bat": 99.95,
        "rd": {"wl": 1.9, "rf": 2.5},
    }


def test_compactacao_descarta_campos_nao_essenciais(payload_valido):
    """A versão compacta omite location, tópico MQTT e tempo de simulação.

    Consequência documentada: o receptor precisa conhecer a posição da
    estação pelo cadastro (topologia), não pela mensagem.
    """
    c = PayloadCompactor.compactar(payload_valido)
    assert "location" not in c and "simulated_mqtt_topic" not in c


def test_analise_de_economia_coerente(payload_valido):
    c = PayloadCompactor.compactar(payload_valido)
    a = PayloadCompactor.analisar_economia_estrutural(payload_valido, c)
    assert a["bytes_original_json"] == len(json.dumps(payload_valido).encode())
    assert a["bytes_compactado_json"] < a["bytes_original_json"]
    assert a["economia_estimada_bytes"] == a["bytes_original_json"] - a["bytes_compactado_json"]
    assert 50 < a["reducao_percentual"] < 70  # ~60 % no payload de referência
    assert "Não representa economia real de banda" in a["nota_explicativa"]


def test_economia_com_payload_vazio_nao_divide_por_zero():
    a = PayloadCompactor.analisar_economia_estrutural({}, {})
    assert a["reducao_percentual"] > -1000  # apenas não pode lançar exceção


# ----------------------------------------------------------------------------
# IoTSimulator
# ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "ciclo,cenario,esperados",
    [
        (1, "NORMAL", {"connected"}),
        (2, "DEGRADACAO_LORA", {"debouncing", "fallback_active"}),
        (3, "INDISPONIBILIDADE_DUPLA", {"unavailable"}),
    ],
)
def test_estados_de_rede_por_cenario(ciclo, cenario, esperados):
    payloads = IoTSimulator(TOPOLOGIA_CADASTRADA).gerar_telemetria_ciclo(ciclo, cenario)
    assert len(payloads) == len(TOPOLOGIA_CADASTRADA)
    assert {p["network_status"] for p in payloads} == esperados


def test_estado_de_rede_e_rotulo_deterministico_nao_failover():
    """O cenário DEGRADACAO_LORA alterna rótulos por (ciclo + índice) % 2.

    Este teste documenta que não existe lógica de failover/debounce: o
    estado é atribuído deterministicamente, sem medir enlace nem trocar rota.
    """
    sim = IoTSimulator(TOPOLOGIA_CADASTRADA)
    a = [p["network_status"] for p in sim.gerar_telemetria_ciclo(2, "DEGRADACAO_LORA")]
    b = [p["network_status"] for p in sim.gerar_telemetria_ciclo(2, "DEGRADACAO_LORA")]
    assert a == b == ["fallback_active", "debouncing", "fallback_active"]


def test_leituras_deterministicas_e_iguais_para_todas_as_estacoes():
    sim = IoTSimulator(TOPOLOGIA_CADASTRADA)
    for ciclo in (1, 2, 3):
        leituras = {
            (p["readings"]["water_level_m"], p["readings"]["rainfall_accumulated_mm"])
            for p in sim.gerar_telemetria_ciclo(ciclo)
        }
        assert leituras == {(round(1.5 + 0.4 * ciclo, 2), round(2.5 * ciclo, 1))}


def test_bateria_decai_por_ciclo_e_nao_fica_negativa():
    sim = IoTSimulator(TOPOLOGIA_CADASTRADA)
    sim.gerar_telemetria_ciclo(1)
    p = sim.gerar_telemetria_ciclo(2)
    assert all(x["battery"]["level_percent"] == pytest.approx(99.9) for x in p)
    sim.baterias = {k: 0.01 for k in sim.baterias}
    assert all(x["battery"]["level_percent"] == 0.0 for x in sim.gerar_telemetria_ciclo(3))


def test_todo_payload_gerado_respeita_o_contrato():
    sim = IoTSimulator(TOPOLOGIA_CADASTRADA)
    for ciclo, cen in ((1, "NORMAL"), (2, "DEGRADACAO_LORA"), (3, "INDISPONIBILIDADE_DUPLA")):
        for p in sim.gerar_telemetria_ciclo(ciclo, cen):
            assert p["network_status"] in ESTADOS_REDE_VALIDOS
            assert TelemetryValidator.validar_payload(p, TOPOLOGIA) == []


def test_message_ids_unicos():
    sim = IoTSimulator(TOPOLOGIA_CADASTRADA)
    ids = [p["message_id"] for c in (1, 2, 3) for p in sim.gerar_telemetria_ciclo(c)]
    assert len(ids) == len(set(ids)) == 9


def test_mapa_interativo_gera_html(tmp_path):
    sim = IoTSimulator(TOPOLOGIA_CADASTRADA)
    payloads = [p for c in (1, 2, 3) for p in sim.gerar_telemetria_ciclo(c)]
    destino = tmp_path / "mapa.html"
    gerar_mapa_interativo(copy.deepcopy(payloads), destino)
    html = destino.read_text(encoding="utf-8")
    assert "Estado Mais Recente (Consolidado)" in html
    for sid in TOPOLOGIA_CADASTRADA:
        assert sid in html

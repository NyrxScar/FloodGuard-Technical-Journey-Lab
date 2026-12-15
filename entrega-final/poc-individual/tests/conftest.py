"""Configuração compartilhada dos testes da PoC.

Os módulos da PoC vivem em ``IOT/`` e são scripts (não um pacote instalável),
por isso o diretório é inserido no ``sys.path`` aqui — sem alterar o código
original entregue.
"""

from __future__ import annotations

import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pytest

POC_ROOT = Path(__file__).resolve().parents[1]
IOT_DIR = POC_ROOT / "IOT"
FIXTURES = Path(__file__).resolve().parent / "fixtures"

sys.path.insert(0, str(IOT_DIR))


@pytest.fixture
def hand_amostra_path() -> Path:
    """Amostra real (153 pontos) da matriz HAND gerada pela PoC."""
    return FIXTURES / "hand_metrics_amostra.json"


@pytest.fixture
def payload_valido() -> dict:
    """Payload no formato exato produzido por ``IoTSimulator``."""
    return {
        "message_id": str(uuid.uuid4()),
        "station_id": "ATG_BLU_001",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "location": {"latitude": -26.9165, "longitude": -49.0715},
        "network_status": "connected",
        "simulated_mqtt_topic": "americas_techguard/simulated/ATG_BLU_001/telemetry",
        "simulation_processing_time_ms": 1.2,
        "battery": {"level_percent": 99.95},
        "readings": {"water_level_m": 1.9, "rainfall_accumulated_mm": 2.5},
    }


def escrever_hand(tmp_path: Path, pontos: list[dict]) -> Path:
    """Grava uma matriz HAND mínima no formato de ``export_hand_json.py``."""
    caminho = tmp_path / "hand_metrics.json"
    caminho.write_text(json.dumps({"metricas": pontos}), encoding="utf-8")
    return caminho

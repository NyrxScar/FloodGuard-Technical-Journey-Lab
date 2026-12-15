"""Teste de integração ponta a ponta: simulator.py → risk_engine.py.

Executa os dois scripts exatamente como o README da PoC orienta
(``python IOT/simulator.py`` e ``python IOT/risk_engine.py``), mas numa
cópia temporária do projeto, para não sobrescrever os arquivos versionados.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import FIXTURES, POC_ROOT

MATRIZ_REAL = POC_ROOT / "data" / "processed" / "hand_metrics.json"


def preparar_projeto(tmp_path: Path, hand_metrics: Path) -> Path:
    raiz = tmp_path / "poc"
    shutil.copytree(POC_ROOT / "IOT", raiz / "IOT")
    (raiz / "data" / "processed").mkdir(parents=True)
    shutil.copy(hand_metrics, raiz / "data" / "processed" / "hand_metrics.json")
    return raiz


def executar(raiz: Path, script: str) -> str:
    r = subprocess.run(
        [sys.executable, str(raiz / "IOT" / script)],
        capture_output=True,
        text=True,
        timeout=300,
        cwd=raiz,
    )
    assert r.returncode == 0, r.stderr
    return r.stdout


def checar_pipeline(raiz: Path) -> list[dict]:
    log_sim = executar(raiz, "simulator.py")
    assert "100% dos payloads estão em conformidade" in log_sim

    telemetria = json.loads((raiz / "data/processed/telemetry_output.json").read_text("utf-8"))
    assert telemetria["metadados"]["total_registros"] == 9
    assert (raiz / "data" / "mapa_estacoes.html").exists()

    executar(raiz, "risk_engine.py")
    saida = json.loads(
        (raiz / "data/processed/telemetry_processed_with_risk.json").read_text("utf-8")
    )
    registros = saida["telemetria_com_risco"]
    assert len(registros) == 9
    assert {"metadados", "telemetria_com_risco"} <= set(saida)
    return registros


def test_pipeline_com_amostra_hand(tmp_path):
    registros = checar_pipeline(preparar_projeto(tmp_path, FIXTURES / "hand_metrics_amostra.json"))
    classes = [r["risk_assessment"]["risk_classification"] for r in registros]
    # Ciclo 1 (1,9 m) e 2 (2,3 m) → ALERTA (HAND ALTA/MÉDIA); ciclo 3 (2,7 m) → CRÍTICO
    assert classes.count("ALERTA") == 6
    assert classes.count("CRITICO") == 3
    assert not any(r["risk_assessment"]["contingency_mode"] for r in registros)


@pytest.mark.skipif(not MATRIZ_REAL.exists(), reason="hand_metrics.json real não está presente (gerado pelo pipeline GIS)")
def test_pipeline_com_matriz_real(tmp_path):
    registros = checar_pipeline(preparar_projeto(tmp_path, MATRIZ_REAL))
    blu1 = [r for r in registros if r["station_id"] == "ATG_BLU_001"][0]["risk_assessment"]
    assert blu1["hand_value_m"] == pytest.approx(1.79)
    assert blu1["hand_match_distance_m"] == pytest.approx(29.44, abs=0.01)

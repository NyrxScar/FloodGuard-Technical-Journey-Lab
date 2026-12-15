"""Protege a demonstração do diferencial HAND (entrega-final/demonstracoes/)."""
import subprocess
import sys
from pathlib import Path

DEMO = Path(__file__).resolve().parents[2] / "demonstracoes" / "diferencial_hand.py"


def _rodar(*args):
    out = subprocess.run([sys.executable, str(DEMO), *args], capture_output=True,
                         text=True, check=True).stdout
    linhas = [l for l in out.splitlines() if l.startswith("HAND_")]
    return {l.split()[1]: l.split("->")[1].split()[0] for l in linhas}


def test_mesmo_nivel_classes_diferentes_com_pontos_reais():
    r = _rodar("--nivel", "1.9")
    assert r == {"ALTA": "ALERTA", "MEDIA": "ALERTA", "BAIXA": "ATENCAO", "MUITO_BAIXA": "ATENCAO"}


def test_acima_de_25m_hand_e_ignorado():
    """Limitação documentada (R5): o limiar CRÍTICO não usa o HAND."""
    assert set(_rodar("--nivel", "2.6").values()) == {"CRITICO"}

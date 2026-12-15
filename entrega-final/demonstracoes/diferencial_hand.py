#!/usr/bin/env python3
"""Demonstração reproduzível do diferencial HAND da PoC (etapa 2026-12).

Com os dados determinísticos do simulador, nenhuma estação cai em terreno de
HAND alto. Por isso, a execução padrão da PoC nunca mostra o diferencial
"mesmo nível d'água, terreno diferente, classe diferente" (revisão técnica R5).

Esta demonstração usa o MOTOR ORIGINAL (IOT/risk_engine.py, sem alterações) e a
AMOSTRA REAL da matriz HAND versionada nos testes (153 pontos de Blumenau).
Ela posiciona estações virtuais exatamente sobre pontos reais de cada classe e
envia a todas a mesma leitura de nível.

Uso (a partir de entrega-final/poc-individual):
    python ../demonstracoes/diferencial_hand.py            # nível 1,9 m
    python ../demonstracoes/diferencial_hand.py --nivel 2.6
"""
import argparse
import json
import sys
from pathlib import Path

POC = Path(__file__).resolve().parents[1] / "poc-individual"
sys.path.insert(0, str(POC / "IOT"))
from risk_engine import RiskEngine  # noqa: E402

AMOSTRA = POC / "tests" / "fixtures" / "hand_metrics_amostra.json"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--nivel", type=float, default=1.9, help="nível d'água (m) igual para todas")
    ap.add_argument("--chuva", type=float, default=0.0, help="chuva acumulada (mm)")
    a = ap.parse_args()

    dados = json.loads(AMOSTRA.read_text(encoding="utf-8"))
    engine = RiskEngine(AMOSTRA)
    # Um ponto real por classe: o de HAND mediano dentro da classe.
    escolhidos = []
    for classe in ["ALTA", "MEDIA", "BAIXA", "MUITO_BAIXA"]:
        pts = sorted((p for p in dados["metricas"] if p["classe"] == classe),
                     key=lambda p: p["hand_m"])
        escolhidos.append(pts[len(pts) // 2])

    print(f"Mesma leitura para todas: nível = {a.nivel} m, chuva = {a.chuva} mm")
    print(f"{'Ponto HAND real':<16} {'classe':<12} {'HAND (m)':>8} {'peso':>5}  -> resultado")
    for p in escolhidos:
        leitura = {"station_id": f"VIRTUAL_{p['id']}",
                   "location": {"latitude": p["latitude"], "longitude": p["longitude"]},
                   "readings": {"water_level_m": a.nivel, "rainfall_accumulated_mm": a.chuva}}
        r = engine.calcular_risco_estacao(leitura)
        print(f"{p['id']:<16} {p['classe']:<12} {p['hand_m']:>8.2f} {p['peso_risco']:>5.2f}"
              f"  -> {r['risk_classification']:<8} (distância ao ponto: "
              f"{r['hand_match_distance_m']} m)")
    print("\nLimitação: 'nível' é leitura de régua relativa ao zero de cada estação;"
          "\nna vida real, o mesmo número em estações diferentes não significa a mesma cota.")


if __name__ == "__main__":
    main()

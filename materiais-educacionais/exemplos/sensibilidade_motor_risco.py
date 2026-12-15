"""Análise de sensibilidade dos pesos do motor de risco do MVP (etapa 2026-12).

Importa as constantes e funções REAIS do MVP (risk_rules.py, sem cópia) e
pergunta: se os pesos 0,45/0,30/0,20/0,05 fossem um pouco diferentes, quantas
classificações mudariam? E o que a soma compensatória faz em casos-limite?

Não calibra nada e não sugere pesos "melhores": sem eventos observados, não há
como dizer qual conjunto de pesos acerta mais. A análise mostra só o quanto o
resultado DEPENDE de uma escolha que hoje é arbitrária.

Uso:  python sensibilidade_motor_risco.py
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

ENGINE = (Path(__file__).resolve().parents[2] / "continuidade-do-projeto" /
          "mvp-floodguard" / "services" / "api" / "app" / "engine")
sys.path.insert(0, str(ENGINE))
import risk_rules as rr  # noqa: E402

W0 = np.array([rr.WEIGHT_HAND, rr.WEIGHT_RAINFALL, rr.WEIGHT_WATER_LEVEL, rr.WEIGHT_TREND])
NIVEIS = ["seguro", "atencao", "alerta", "critico"]
# Pesos de risco das classes HAND usados no projeto (PoC/MVP): ALTA, MEDIA, BAIXA, MUITO_BAIXA
HAND_PESOS = [1.0, 0.6, 0.25, 0.05]


def grade_cenarios():
    """Grade regular de entradas plausíveis (fatores já normalizados em [0, 1])."""
    chuva = np.linspace(0, 150, 7) / rr.RAINFALL_REFERENCE_MM
    nivel = np.linspace(0, 3.0, 7) / rr.WATER_LEVEL_REFERENCE_M
    tend = [0.25, 0.5, 0.75]
    return np.array([(h, c, n, t) for h, c, n, t in
                     itertools.product(HAND_PESOS, chuva, nivel, tend)])


def classes(F, w):
    s = np.clip(F @ w, 0, 1)
    return np.array([NIVEIS.index(rr.classify_risk(x)) for x in s])


def casos_limite():
    casos = {
        "HAND ALTA, sem chuva, rio a zero, estável": (1.0, 0, 0, 0.5),
        "HAND MUITO BAIXA, chuva e nível no máximo, subindo": (0.05, 1, 1, 1),
        "HAND ALTA, chuva e nível no máximo, subindo": (1.0, 1, 1, 1),
    }
    return {k: (round(float(np.dot(v, W0)), 4), rr.classify_risk(float(np.dot(v, W0))))
            for k, v in casos.items()}


def oat(F, base, delta=0.2):
    """One-at-a-time: cada peso ±20 %, renormalizando a soma para 1."""
    out = {}
    for i, nome in enumerate(["HAND", "chuva", "nivel", "tendencia"]):
        for sinal in (-1, 1):
            w = W0.copy(); w[i] *= 1 + sinal * delta; w /= w.sum()
            out[f"{nome} {'+' if sinal > 0 else '-'}{int(delta*100)}%"] = \
                float(np.mean(classes(F, w) != base))
    return out


def monte_carlo(F, base, concentracao, n=2000, semente=42):
    """Pesos ~ Dirichlet(concentracao * W0): média = W0; maior concentração = menos variação."""
    rng = np.random.default_rng(semente)
    mudancas = np.array([np.mean(classes(F, rng.dirichlet(concentracao * W0)) != base)
                         for _ in range(n)])
    return {"media": float(mudancas.mean()), "p95": float(np.percentile(mudancas, 95))}


def main():
    F = grade_cenarios(); base = classes(F, W0)
    print(f"Pesos do MVP: HAND={W0[0]} chuva={W0[1]} nível={W0[2]} tendência={W0[3]}")
    print(f"Grade: {len(F)} cenários | distribuição base:",
          {NIVEIS[i]: int((base == i).sum()) for i in range(4)})
    print("\n1) Casos-limite (soma compensatória):")
    for k, (s, c) in casos_limite().items():
        print(f"   {k:<52} score={s:.3f} -> {c}")
    print("\n2) Um peso por vez, ±20 % (fração de cenários que mudam de classe):")
    for k, v in oat(F, base).items():
        print(f"   {k:<16} {100*v:5.1f} %")
    print("\n3) Monte Carlo de pesos (Dirichlet centrado nos pesos do MVP):")
    for c in (200, 40, 4):
        sd = np.sqrt(W0[0] * (1 - W0[0]) / (c + 1))  # desvio-padrão do peso HAND (Dirichlet)
        rotulo = f"concentração {c:>3} (peso HAND {W0[0]:.2f} ± {sd:.2f})"
        r = monte_carlo(F, base, c)
        print(f"   {rotulo:<40} muda em média {100*r['media']:5.1f} % dos cenários "
              f"(p95: {100*r['p95']:.1f} %)")


if __name__ == "__main__":
    main()

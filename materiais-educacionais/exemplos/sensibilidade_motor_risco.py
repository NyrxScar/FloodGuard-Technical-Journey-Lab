"""Análise de sensibilidade dos pesos do motor de risco do MVP (etapa 2026-12).

Importa as constantes e funções REAIS do MVP (risk_rules.py, sem cópia) e
pergunta: se os pesos 0,45/0,30/0,20/0,05 fossem um pouco diferentes, quantas
classificações mudariam? E o que a soma compensatória faz em casos-limite?

Não calibra nada e não sugere pesos "melhores": sem eventos observados, não há
como dizer qual conjunto de pesos acerta mais. A análise mostra só o quanto o
resultado DEPENDE de uma escolha que hoje é arbitrária.

Atualização 2026-12-16: o MVP passou a usar o motor v2 (gatilho de perigo +
modulação pelo HAND, sem pesos). As partes 1–3 analisam a v1 (pesos legados,
ainda expostos em risk_rules); a parte 4 compara v1 e v2 numa grade em
unidades físicas (mm e m), porque a v2 normaliza o nível pelas cotas oficiais
do AlertaBlu e a v1 por 3,0 m.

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


def grade_fisica():
    """Grade em unidades físicas para comparar v1 e v2 (parte 4): chuva em mm,
    nível em metros. Precisa ser física porque as versões normalizam o nível de
    jeitos diferentes (v1: nível/3,0 m; v2: cotas oficiais do AlertaBlu)."""
    chuva = np.linspace(0, 150, 7)
    nivel = np.linspace(0, 10.0, 11)
    tend = [0.25, 0.5, 0.75]
    return np.array([(h, c, n, t) for h, c, n, t in
                     itertools.product(HAND_PESOS, chuva, nivel, tend)])


def _fatores(c_mm, n_m, versao, escala_chuva=1.0, escala_nivel=1.0):
    """Converte mm/m em fatores. As escalas simulam mudar as referências
    (150 mm; 3,0 m na v1; as cotas na v2): fator = f(valor / escala)."""
    fc = rr.rainfall_factor(c_mm / escala_chuva)
    fn = (rr.legacy_water_level_factor if versao == 1 else rr.water_level_factor)(n_m / escala_nivel)
    return fc, fn


def classes_v2(G, escala_chuva=1.0, escala_nivel=1.0):
    """Classes do motor v2 (rr.combine) numa grade física."""
    out = []
    for h, c, n, t in G:
        fc, fn = _fatores(c, n, 2, escala_chuva, escala_nivel)
        out.append(NIVEIS.index(rr.combine(float(h), fc, fn, float(t))[1]))
    return np.array(out)


def classes_v1_fisica(G, escala_chuva=1.0, escala_nivel=1.0):
    F = np.array([(h, *_fatores(c, n, 1, escala_chuva, escala_nivel), t) for h, c, n, t in G])
    return classes(F, W0)


def casos_limite_v2():
    casos = {
        "HAND ALTA, sem chuva, rio a zero, estável": (1.0, 0, 0, 0.5),
        "HAND MUITO BAIXA, chuva e nível no máximo, subindo": (0.05, 1, 1, 1),
        "HAND ALTA, chuva e nível no máximo, subindo": (1.0, 1, 1, 1),
    }
    return {k: rr.combine(*v)[1] for k, v in casos.items()}


def sensibilidade_referencias(G, delta=0.2):
    """Fração de cenários que mudam de classe com cada referência ±20 %, nas duas versões."""
    b1, b2 = classes_v1_fisica(G), classes_v2(G)
    out = {}
    for nome, kw in (("chuva", "escala_chuva"), ("nível", "escala_nivel")):
        for sinal in (-1, 1):
            k = {kw: 1 + sinal * delta}
            out[f"referência de {nome} {'+' if sinal > 0 else '-'}{int(delta*100)}%"] = (
                float(np.mean(classes_v1_fisica(G, **k) != b1)), float(np.mean(classes_v2(G, **k) != b2)))
    return out


def main():
    F = grade_cenarios(); base = classes(F, W0)
    print(f"Pesos da v1 do MVP (legado): HAND={W0[0]} chuva={W0[1]} nível={W0[2]} tendência={W0[3]}")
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

    print("\n4) Motor v2 (atual no MVP) × v1, em unidades físicas:")
    for k, c in casos_limite_v2().items():
        print(f"   {k:<52} v1 -> {casos_limite()[k][1]:<8} v2 -> {c}")
    G = grade_fisica(); b1, b2 = classes_v1_fisica(G), classes_v2(G)
    print(f"   Grade física: {len(G)} cenários (chuva 0–150 mm, nível 0–10 m)")
    print(f"   Distribuição v1: {({NIVEIS[i]: int((b1 == i).sum()) for i in range(4)})}")
    print(f"   Distribuição v2: {({NIVEIS[i]: int((b2 == i).sum()) for i in range(4)})}")
    print(f"   Cenários com classe diferente entre v1 e v2: {100*np.mean(b2 != b1):.1f} %")
    print("   Sensibilidade às referências de normalização (v1 | v2):")
    for k, (v1, v2) in sensibilidade_referencias(G).items():
        print(f"   {k:<28} {100*v1:5.1f} % | {100*v2:5.1f} %")

if __name__ == "__main__":
    main()

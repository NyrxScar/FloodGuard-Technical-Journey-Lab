"""Curvas de treino e validação de um run do harness (Fase 7, etapa 2026-12).

Lê resultados/<run>/history.csv e salva resultados/<run>/curvas.png:
perda de TREINO por época e métricas de VALIDAÇÃO (R², RMSE, CSI) nas épocas
avaliadas. Teste não aparece aqui de propósito (só com --final-test).

Uso:  python curvas_treino.py --run 04-reduzido-duas-cabecas-20ep
Requer: matplotlib.
"""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

AZUL, TEXTO, TEXTO2, GRADE = "#257de0", "#191919", "#666666", "#e6e6e6"


def ler(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def serie(linhas, col):
    xs, ys = [], []
    for r in linhas:
        if r.get(col) not in (None, ""):
            xs.append(int(r["epoca"])); ys.append(float(r[col]))
    return xs, ys


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", required=True)
    ap.add_argument("--out-dir", default=str(Path(__file__).parent / "resultados"))
    a = ap.parse_args()
    d = Path(a.out_dir) / a.run
    linhas = ler(d / "history.csv")
    paineis = [("perda_treino", "Perda de treino (escala log)", True, False),
               ("val_R2", "Validação: R²", False, True),
               ("val_RMSE", "Validação: RMSE (m)", False, True),
               ("val_CSI", "Validação: CSI (> 0,15 m)", False, True)]
    fig, axs = plt.subplots(1, 4, figsize=(15, 3.6), sharex=True)
    for ax, (col, titulo, log, marcadores) in zip(axs, paineis):
        xs, ys = serie(linhas, col)
        ax.plot(xs, ys, color=AZUL, lw=2, marker="o" if marcadores else None, ms=6,
                markeredgecolor="white", markeredgewidth=1.5)
        if log:
            ax.set_yscale("log")
        if xs:  # rótulo só no último ponto (seletivo)
            ax.annotate(f"{ys[-1]:.3g}", (xs[-1], ys[-1]), textcoords="offset points",
                        xytext=(7, 0), ha="left", va="center", fontsize=9, color=TEXTO)
            ax.set_xlim(right=xs[-1] + max(2, 0.15 * xs[-1]))  # espaço para o rótulo
        ax.set_title(titulo, fontsize=10, color=TEXTO, loc="left")
        ax.set_xlabel("época", fontsize=9, color=TEXTO2)
        ax.grid(True, color=GRADE, lw=0.8); ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(GRADE)
        ax.tick_params(colors=TEXTO2, labelsize=8)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    fig.suptitle(f"U-RNN · run {a.run} · treino em CPU; validação = 2 eventos (não é o teste)",
                 fontsize=11, color=TEXTO, x=0.01, ha="left")
    plt.tight_layout(rect=(0, 0, 1, 0.93))
    out = d / "curvas.png"
    plt.savefig(out, dpi=110, facecolor="white")
    print(f"figura salva em {out}")


if __name__ == "__main__":
    main()

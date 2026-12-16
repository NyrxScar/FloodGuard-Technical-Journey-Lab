"""Figura da comparação HAND original × corrigido (Fase 6, etapa 2026-12).

Lê os arrays de classes gravados por hand_correcao_nodata.py na pasta de
trabalho (classes_original.npy e classes_corrigido.npy; 255 = fora do polígono
ou NoData) e salva resultados-hand/comparacao-hand-original-x-corrigido.png.

Uso:
    python figura_comparacao_hand.py --work <pasta-de-trabalho>
Requer: numpy, matplotlib.
"""
import argparse
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import colors  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

CORES = ["#00008B", "#00BFFF", "#ADD8E6", "#e8e8e8"]
ROTULOS = ["ALTA ≤3 m", "MÉDIA 3–10 m", "BAIXA 10–25 m", "MUITO BAIXA >25 m"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", default="resultados-hand/comparacao-hand-original-x-corrigido.png")
    a = ap.parse_args()
    w = Path(a.work)
    c0, c1 = np.load(w / "classes_original.npy"), np.load(w / "classes_corrigido.npy")
    cm = colors.ListedColormap(CORES)

    def show(ax, c, t):
        ax.imshow(np.ma.masked_equal(c, 255), cmap=cm, vmin=-.5, vmax=3.5, interpolation="nearest")
        ax.set_title(t, fontsize=10); ax.set_axis_off()

    fig, axs = plt.subplots(1, 3, figsize=(13, 9))
    show(axs[0], c0, "HAND entregue (NoData −9999 não tratado)")
    show(axs[1], c1, "HAND corrigido (−9999 → NoData)")
    v0, v1 = c0 != 255, c1 != 255
    diff = np.zeros(c0.shape, np.uint8)
    diff[v0 | v1] = 1
    diff[v0 & v1 & (c0 != c1)] = 2
    diff[v0 ^ v1] = 3
    n = int((v0 & v1 & (c0 != c1)).sum())
    axs[2].imshow(np.ma.masked_equal(diff, 0), cmap=colors.ListedColormap(["#f0f0f0", "#d7191c", "#2c7bb6"]),
                  vmin=.5, vmax=3.5, interpolation="nearest")
    axs[2].set_title(f"Diferença: vermelho = mudou de classe ({n:,} px)\nazul = válido só em uma das versões"
                     .replace(",", "."), fontsize=10)
    axs[2].set_axis_off()
    fig.legend(handles=[Patch(color=c, label=l) for c, l in zip(CORES, ROTULOS)],
               loc="lower center", ncol=4, frameon=False)
    fig.suptitle("Fase 6 · HAND de Blumenau: efeito da correção de NoData dentro da área de contribuição (EPSG:3857)",
                 fontsize=12, weight="bold")
    plt.tight_layout(rect=(0, 0.04, 1, 0.96))
    plt.savefig(a.out, dpi=110)
    print(f"figura salva em {a.out} ({n} pixels mudaram de classe)")


if __name__ == "__main__":
    main()

"""Hidrograma do maior evento do teste (experimento A): observado × previsões t+6h."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

R = Path(__file__).resolve().parent / "resultados"


def main(exp="A-local", h=6, janela_h=96):
    d = np.load(R / exp / "previsoes_teste.npz")
    t, obs = d["tempo"], d["obs"][:, h - 1]
    i = int(np.argmax(obs)); m = slice(max(0, i - janela_h), i + janela_h)
    alvo = t[m] + np.timedelta64(h, "h")  # instante previsto
    fig, ax = plt.subplots(figsize=(8, 4), dpi=130)
    for cota, nome in ((4, "atenção 4 m"), (6, "alerta 6 m"), (8, "alerta máximo 8 m")):
        ax.axhline(cota, color="#c8c8c8", lw=1, zorder=0)
        ax.text(alvo[-1], cota + 0.08, nome, fontsize=7, color="#6b6b6b", ha="right")
    ax.plot(alvo, obs[m], color="#1f1f1f", lw=2, label="observado (ANA 83800002)")
    ax.plot(alvo, d["persistencia"][m, h - 1], color="#8a8a8a", lw=2, ls="--", label=f"persistência (t+{h}h)")
    ax.plot(alvo, d["gru_semente_0"][m, h - 1], color="#2a6fdb", lw=2, label=f"GRU, semente 0 (t+{h}h)")
    ax.set_ylabel("nível em Blumenau (m)")
    ax.set_title(f"Maior evento do teste ({exp}): previsão {h} h à frente", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color="#eeeeee")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.autofmt_xdate(); fig.tight_layout()
    fig.savefig(R / f"evento-{exp}-t{h}h.png")
    print(R / f"evento-{exp}-t{h}h.png")


if __name__ == "__main__":
    main(*sys.argv[1:2])

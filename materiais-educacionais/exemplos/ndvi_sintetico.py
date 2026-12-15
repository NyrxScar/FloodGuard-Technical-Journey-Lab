"""NDVI com dados sintéticos: cálculo, classes e leitura correta do histograma.

Material educacional do portfólio (2026-12). Reproduz o *método* da Fase 5 sem
depender do Google Earth Engine, cujo notebook original não está no acervo.
As reflectâncias são SINTÉTICAS, mas escolhidas em faixas típicas da literatura
para água, área urbana, vegetação rala e vegetação densa.

Uso:
    python ndvi_sintetico.py              # imprime o resumo
    python ndvi_sintetico.py --figura     # também salva ndvi_histograma.png (requer matplotlib)
"""

from __future__ import annotations

import argparse

import numpy as np

# Reflectâncias típicas (0–1) por cobertura: (RED, NIR) médios.
COBERTURAS = {
    "agua": (0.06, 0.03),
    "urbano": (0.18, 0.22),
    "vegetacao_rala": (0.10, 0.25),
    "vegetacao_densa": (0.04, 0.45),
}


def calcular_ndvi(nir: np.ndarray, red: np.ndarray) -> np.ndarray:
    """NDVI = (NIR - RED) / (NIR + RED); pixels com soma 0 viram NaN (NoData)."""
    nir = np.asarray(nir, dtype="float64")
    red = np.asarray(red, dtype="float64")
    soma = nir + red
    with np.errstate(divide="ignore", invalid="ignore"):
        ndvi = np.where(soma == 0, np.nan, (nir - red) / soma)
    return ndvi


def cena_sintetica(lado: int = 200, semente: int = 42) -> tuple[np.ndarray, np.ndarray]:
    """Cena lado x lado em quatro quadrantes, um por cobertura, com ruído."""
    rng = np.random.default_rng(semente)
    red = np.empty((lado, lado))
    nir = np.empty((lado, lado))
    meio = lado // 2
    quadrantes = [
        (slice(0, meio), slice(0, meio)),
        (slice(0, meio), slice(meio, lado)),
        (slice(meio, lado), slice(0, meio)),
        (slice(meio, lado), slice(meio, lado)),
    ]
    for (r, n), (i, j) in zip(COBERTURAS.values(), quadrantes):
        forma = red[i, j].shape
        red[i, j] = np.clip(rng.normal(r, 0.01, forma), 0.001, 1)
        nir[i, j] = np.clip(rng.normal(n, 0.02, forma), 0.001, 1)
    return nir, red


def histograma(ndvi: np.ndarray, bins: int = 40, densidade: bool = True):
    """Histograma do NDVI. Com densidade=True a ÁREA sob as barras soma 1."""
    valores = ndvi[np.isfinite(ndvi)]
    return np.histogram(valores, bins=bins, range=(-1, 1), density=densidade)


def classificar(ndvi: np.ndarray) -> dict[str, float]:
    """Fração da área em classes didáticas de NDVI."""
    v = ndvi[np.isfinite(ndvi)]
    return {
        "agua_ou_sem_vegetacao (<0)": float(np.mean(v < 0)),
        "solo_urbano_rala (0-0.2)": float(np.mean((v >= 0) & (v < 0.2))),
        "vegetacao_moderada (0.2-0.5)": float(np.mean((v >= 0.2) & (v < 0.5))),
        "vegetacao_densa (>=0.5)": float(np.mean(v >= 0.5)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--figura", action="store_true", help="salvar ndvi_histograma.png")
    args = parser.parse_args()

    nir, red = cena_sintetica()
    ndvi = calcular_ndvi(nir, red)
    dens, bordas = histograma(ndvi, densidade=True)
    cont, _ = histograma(ndvi, densidade=False)
    largura = bordas[1] - bordas[0]

    print(f"Pixels: {ndvi.size} | NDVI min={np.nanmin(ndvi):.3f} max={np.nanmax(ndvi):.3f}")
    print(f"Maior barra (densidade): {dens.max():.2f}  <- NÃO é contagem de pixels")
    print(f"Maior barra (contagem):  {int(cont.max())} pixels")
    print(f"Área sob o histograma de densidade: {np.sum(dens * largura):.3f} (sempre 1)")
    for nome, frac in classificar(ndvi).items():
        print(f"  {nome:<30} {frac:6.1%}")

    if args.figura:
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(7, 4))
        ax.hist(ndvi[np.isfinite(ndvi)], bins=40, range=(-1, 1), density=True)
        ax.set_xlabel("NDVI")
        ax.set_ylabel("Densidade (área total = 1)")
        ax.set_title("Histograma de NDVI — cena sintética")
        fig.tight_layout()
        fig.savefig("ndvi_histograma.png", dpi=120)
        print("Figura salva em ndvi_histograma.png")


if __name__ == "__main__":
    main()

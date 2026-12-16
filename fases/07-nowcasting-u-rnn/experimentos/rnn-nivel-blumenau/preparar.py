"""Transforma os CSVs da ANA (15 min) numa grade horária com máscaras de falta.

Entrada:  dados/brutos/<estação>/<ano>-<mês>.csv  (gerados por baixar_ana.py)
Saída:    dados/processados/horario.npz
          - tempo: horas (datetime64[h]) de 2013-01-01 até o fim do período
          - nivel_m[estação, hora], chuva_mm[estação, hora]  (NaN = sem dado)

Limpeza (regras fixas, aplicadas antes de olhar qualquer resultado do modelo):
- nível fora de [-0,5 m, 20 m] vira falta (leituras impossíveis do sensor);
- nível que difere mais de 1,0 m da mediana móvel de 5 leituras (75 min) vira
  falta (picos isolados de sensor; uma cheia real sobe bem menos que isso em 15 min);
- chuva negativa ou acima de 100 mm em 15 min vira falta.
Agregação: nível = média das leituras válidas da hora; chuva = soma, desde que
haja pelo menos 3 das 4 leituras de 15 min (senão, falta).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
BRUTOS = AQUI / "dados" / "brutos"
SAIDA = AQUI / "dados" / "processados" / "horario.npz"
ESTACOES = ["83800002", "83300200", "83500000", "83677000"]  # alvo primeiro
NOMES = ["Blumenau", "Rio do Sul", "Apiúna", "Timbó"]


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica as regras de limpeza a um DataFrame com datahora, nivel_m, chuva_mm."""
    df = df.sort_values("datahora").drop_duplicates("datahora").copy()
    n = df["nivel_m"].where(df["nivel_m"].between(-0.5, 20.0))
    mediana = n.rolling(5, center=True, min_periods=3).median()
    # Sem vizinhos suficientes (bordas, trechos com falta), a leitura é mantida.
    df["nivel_m"] = n.where(((n - mediana).abs() <= 1.0) | mediana.isna())
    df["chuva_mm"] = df["chuva_mm"].where(df["chuva_mm"].between(0.0, 100.0))
    return df


def horario(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega 15 min -> 1 h (nível: média; chuva: soma com >= 3 leituras)."""
    g = df.set_index("datahora").resample("1h")
    nivel = g["nivel_m"].mean()
    soma, cont = g["chuva_mm"].sum(min_count=1), g["chuva_mm"].count()
    chuva = soma.where(cont >= 3)
    return pd.DataFrame({"nivel_m": nivel, "chuva_mm": chuva})


def ler_estacao(codigo: str) -> pd.DataFrame:
    partes = [pd.read_csv(f) for f in sorted((BRUTOS / codigo).glob("*.csv"))]
    partes = [p for p in partes if len(p)]
    df = pd.concat(partes, ignore_index=True)
    df["datahora"] = pd.to_datetime(df["datahora"])
    df["nivel_m"] = pd.to_numeric(df["nivel_cm"], errors="coerce") / 100.0
    df["chuva_mm"] = pd.to_numeric(df["chuva_mm"], errors="coerce")
    return horario(limpar(df[["datahora", "nivel_m", "chuva_mm"]]))


def main():
    series = {c: ler_estacao(c) for c in ESTACOES}
    inicio = min(s.index.min() for s in series.values())
    fim = max(s.index.max() for s in series.values())
    idx = pd.date_range(inicio, fim, freq="1h")
    nivel = np.stack([series[c]["nivel_m"].reindex(idx).to_numpy(float) for c in ESTACOES])
    chuva = np.stack([series[c]["chuva_mm"].reindex(idx).to_numpy(float) for c in ESTACOES])
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(SAIDA, tempo=idx.to_numpy().astype("datetime64[h]"),
                        nivel_m=nivel, chuva_mm=chuva, estacoes=np.array(ESTACOES))
    print(f"{len(idx)} horas, {idx[0]} a {idx[-1]}")
    anos = idx.year.to_numpy()
    print("Cobertura de nível por ano (%):")
    print("ano   " + " ".join(f"{n:>10}" for n in NOMES))
    for a in np.unique(anos):
        m = anos == a
        print(f"{a}  " + " ".join(f"{100*np.isfinite(nivel[i, m]).mean():10.1f}" for i in range(4)))


if __name__ == "__main__":
    main()

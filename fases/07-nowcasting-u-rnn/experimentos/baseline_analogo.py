#!/usr/bin/env python3
"""Baselines sem aprendizado para interpretar as métricas do U-RNN (2026-12).

1. "Evento análogo": para cada evento de TESTE, usa como previsão a lâmina
   simulada do evento de TREINO cuja série de chuva é mais parecida (menor
   distância euclidiana). Não há modelo: é uma consulta a uma tabela.
2. "Tudo seco": previsão zero em toda a grade e em todo o tempo.

As métricas vêm da MESMA função do test.py entregue (compute_metrics), com o
mesmo limiar de 150 mm para o CSI. Se o análogo já tiver R² alto, o R² alto do
U-RNN diz pouco sobre generalização: o teste é quase uma interpolação do treino.

Uso: python baseline_analogo.py [--out resultados/baselines.json]
"""
import argparse, hashlib, json, os, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parent / "repositorio-entregue" / "U-RNN" / "code"
DATA = CODE.parent / "data" / "urbanflood24_lite"
sys.path.insert(0, str(CODE))
os.environ.setdefault("WANDB_MODE", "disabled")
from test import compute_metrics  # noqa: E402


def eventos(lista):
    return [l.strip() for l in (CODE / "src/lib/dataset" / lista).read_text().splitlines() if l.strip()]


def carregar(split, ev):
    d = DATA / split / "flood" / "location1" / ev
    return np.load(d / "rainfall.npy"), np.load(d / "flood.npy") * 1000.0  # m -> mm


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "resultados" / "baselines.json"))
    a = ap.parse_args()
    treino = {e: carregar("train", e) for e in eventos("location1_train.txt")}
    res = {"analogo": {}, "tudo_seco": {}}
    for ev in eventos("location1_test.txt"):
        chuva, gt = carregar("test", ev)
        viz = min(treino, key=lambda e: float(np.linalg.norm(treino[e][0] - chuva)))
        m = compute_metrics(treino[viz][1], gt, flood_thres=150.0)
        m.update({"evento_treino_usado": viz,
                  "distancia_chuva_mm": round(float(np.linalg.norm(treino[viz][0] - chuva)), 3)})
        res["analogo"][ev] = m
        res["tudo_seco"][ev] = compute_metrics(np.zeros_like(gt), gt, flood_thres=150.0)
    # Duplicatas: lâmina de teste byte a byte igual à de algum evento de treino.
    sha = lambda split, e: hashlib.sha256(
        (DATA / split / "flood" / "location1" / e / "flood.npy").read_bytes()).hexdigest()
    sha_treino = {sha("train", e): e for e in treino}
    res["duplicatas_teste_treino"] = {e: sha_treino[sha("test", e)]
                                      for e in eventos("location1_test.txt")
                                      if sha("test", e) in sha_treino}
    # Métricas do U-RNN pré-treinado (log de reexecução 2026-12-15, idênticas às entregues)
    res["urnn_pretreinado"] = {
        "r100y_p0.5_d3h": {"R2": 0.9808, "RMSE": 0.0197, "CSI": 0.9418},
        "r300y_p0.6_d3h": {"R2": 0.9919, "RMSE": 0.0143, "CSI": 0.9465},
        "r200y_p0.5_d3h": {"R2": 0.9921, "RMSE": 0.0137, "CSI": 0.9579},
        "r300y_p0.8_d3h": {"R2": 0.9912, "RMSE": 0.0146, "CSI": 0.9587}}
    ks = ["R2", "RMSE", "MAE", "PeakR2", "CSI"]
    for nome in ("analogo", "tudo_seco", "urnn_pretreinado"):
        k_ = [k for k in ks if k in next(iter(res[nome].values()))]
        res[nome + "_media"] = {k: float(np.mean([v[k] for v in res[nome].values()])) for k in k_}
        sem = [v for e, v in res[nome].items() if e not in res["duplicatas_teste_treino"]]
        res[nome + "_media_sem_duplicata"] = {k: float(np.mean([v[k] for v in sem])) for k in k_}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print(f"{'evento de teste':<17}{'análogo usado':<17}{'R2':>7}{'RMSE(m)':>9}{'CSI':>7}")
    for ev, m in res["analogo"].items():
        print(f"{ev:<17}{m['evento_treino_usado']:<17}{m['R2']:7.4f}{m['RMSE']:9.4f}{m['CSI']:7.4f}")
    print("Duplicatas teste->treino (SHA-256 da lâmina):", res["duplicatas_teste_treino"])
    for suf, rot in (("_media", "4 eventos"), ("_media_sem_duplicata", "sem duplicata")):
        for nome in ("urnn_pretreinado", "analogo", "tudo_seco"):
            m = res[nome + suf]
            print(f"MÉDIA {nome:<17}({rot:<13}){m['R2']:7.4f}{m['RMSE']:9.4f}{m['CSI']:7.4f}")


if __name__ == "__main__":
    main()

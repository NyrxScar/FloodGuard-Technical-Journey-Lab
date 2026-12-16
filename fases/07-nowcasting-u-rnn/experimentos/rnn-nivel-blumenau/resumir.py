"""Resume resultados/*/metricas.json em tabelas Markdown (resultados/RESUMO.md)."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rnn_nivel as rn  # noqa: E402

R = Path(__file__).resolve().parent / "resultados"


def fmt(v, d=3):
    return "—" if v is None else f"{v:.{d}f}"


def agrega(m, chaves, f):
    """Média ± desvio entre sementes da GRU; valor direto nas linhas de base."""
    vals = [f(m[k]) for k in chaves]
    vals = [v for v in vals if v is not None]
    if not vals:
        return "—"
    if len(chaves) == 1:
        return fmt(vals[0])
    return f"{np.mean(vals):.3f} ± {np.std(vals):.3f}"


def main():
    linhas = ["# Resultados — RNN de nível em Blumenau", "",
              "Gerado por `resumir.py` a partir de `resultados/*/metricas.json`. Só conjunto de **teste**.",
              "GRU: média ± desvio-padrão de 3 sementes.",
              "**Atenção:** os cruzamentos de cota e os picos vêm de poucos eventos (2–3 por experimento); servem como indicação, não como estimativa estável.", ""]
    for arq in sorted(R.glob("*/metricas.json")):
        res = json.loads(arq.read_text()); t = res["teste"]
        modelos = {"persistência": ["persistencia"], "tendência 3 h": ["tendencia_3h"], "ridge": ["ridge"],
                   "GRU": [k for k in t if k.startswith("gru")]}
        c = res["contagens"]
        linhas += [f"## Experimento {res['experimento']} ({res['estacoes']} estação(ões))", "",
                   f"Treino {c['treino']['anos']}, validação {c['validacao']['anos']}, teste {c['teste']['anos']}. "
                   f"Amostras: {res['amostras']}. Horas ≥ 4 m no teste: {c['teste']['horas_acima_4m']}; "
                   f"≥ 6 m: {c['teste']['horas_acima_6m']}.", ""]
        for nome, f in (("RMSE (m)", lambda x, h: x[h]["rmse"]),
                        ("MAE (m)", lambda x, h: x[h]["mae"]),
                        ("NSE do nível", lambda x, h: x[h]["nse"]),
                        ("Skill vs. persistência (1 − MSE/MSE_pers)", lambda x, h: x[h]["skill_vs_persistencia"])):
            linhas += [f"**{nome}**", "", "| modelo | " + " | ".join(f"t+{h}h" for h in range(1, 7)) + " |",
                       "|---|" + "---|" * 6]
            for mn, ks in modelos.items():
                linhas.append(f"| {mn} | " + " | ".join(agrega(t, ks, lambda x, h=h: f(x, f't+{h}h'))
                                                       for h in range(1, 7)) + " |")
            linhas.append("")
        for cota in ("4", "6"):
            linhas += [f"**Cruzamento da cota de {cota} m** (só horas com o rio abaixo de {cota} m em t; t+3h e t+6h)", "",
                       "| modelo | POD t+3h | FAR t+3h | CSI t+3h | POD t+6h | FAR t+6h | CSI t+6h | horas com cruzamento real (acertos+perdas) t+6h |",
                       "|---|---|---|---|---|---|---|---|"]
            for mn, ks in modelos.items():
                cel = []
                for h in ("t+3h", "t+6h"):
                    for q in ("pod", "far", "csi"):
                        cel.append(agrega(t, ks, lambda x, h=h, q=q: x[h][f"cota_{cota}m"][q]))
                x = t[ks[0]]["t+6h"][f"cota_{cota}m"]
                linhas.append(f"| {mn} | " + " | ".join(cel) + f" | {x['acertos'] + x['perdas']} |")
            linhas.append("")
        # Recalcula os picos a partir das previsões salvas (métrica no instante do pico).
        d = np.load(arq.parent / "previsoes_teste.npz")
        tidx = d["tempo"].astype("datetime64[h]").astype(np.int64)
        pk = {k: rn.erro_de_pico(tidx, d["obs"], d[k]) for k in t}
        res["picos_teste_4m"] = pk
        arq.write_text(json.dumps(res, indent=1, ensure_ascii=False))
        linhas += ["**Erro no pico de eventos ≥ 4 m** (previsão para o instante do pico observado − pico observado, m; média sobre eventos, t+6h)", "",
                   "| modelo | eventos | erro médio | erro médio absoluto |", "|---|---|---|---|"]
        for mn, ks in modelos.items():
            errs = [[e["t+6h"]["prev_no_pico"] - e["t+6h"]["pico_obs"] for e in pk[k]] for k in ks]
            me = [np.mean(e) for e in errs if e]; ma = [np.mean(np.abs(e)) for e in errs if e]
            linhas.append(f"| {mn} | {len(pk[ks[0]])} | {np.mean(me):+.3f} | {np.mean(ma):.3f} |" if me else f"| {mn} | 0 | — | — |")
        linhas.append("")
    (R / "RESUMO.md").write_text("\n".join(linhas))
    print("\n".join(linhas))


if __name__ == "__main__":
    main()

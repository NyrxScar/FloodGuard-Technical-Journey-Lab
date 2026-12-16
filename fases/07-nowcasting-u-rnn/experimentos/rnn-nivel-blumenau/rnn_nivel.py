"""RNN (GRU) que prevê o nível do Itajaí-Açu em Blumenau de 1 a 6 h à frente.

Entradas (janela das últimas 24 h, passo horário), para 4 estações da ANA
(Blumenau, Rio do Sul, Apiúna, Timbó): nível, chuva e uma máscara de falta para
cada um (4 canais por estação; o experimento A usa só Blumenau). Saída: variação do nível de Blumenau em t+1 … t+6 em relação
a t. Prever a variação (e não o nível) põe a persistência como ponto de partida.

Protocolo (fixado ANTES do treino; ver README):
- divisão cronológica por ano: DIVISAO abaixo, escolhida só pela cobertura de
  dados e pelo número de horas acima das cotas, sem olhar resultados;
- a normalização e o ridge são ajustados só no treino;
- a escolha da época (parada antecipada) usa só a validação;
- o teste é avaliado uma vez, no fim, para todos os modelos;
- 3 sementes para a GRU (média ± desvio).

Uso:  python rnn_nivel.py --divisao A            (só Blumenau, 2013–2022)
      python rnn_nivel.py --divisao B [--montante] (2013–2018, com/sem montante)
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
DADOS = AQUI / "dados" / "processados" / "horario.npz"
RESULTADOS = AQUI / "resultados"
JANELA, HORIZONTE = 24, 6
COTAS_M = (4.0, 6.0)  # AlertaBlu: atenção a partir de 4 m, alerta a partir de 6 m
# Divisões fixadas só pela cobertura (preparar.py) e pelas horas acima de 4 m:
# A — todo o período com nível de Blumenau; as estações a montante quase não têm
#     nível em 2019–2022, então em A só se usa Blumenau (nível e chuva).
# B — 2013–2018, quando Rio do Sul tem >98 % de cobertura; testa se o montante ajuda.
DIVISOES = {
    "A": {"treino": range(2013, 2019), "validacao": range(2019, 2021), "teste": range(2021, 2023)},
    "B": {"treino": range(2013, 2016), "validacao": range(2016, 2017), "teste": range(2017, 2019)},
}
DIVISAO = DIVISOES["A"]
ESCALA_NIVEL, ESCALA_CHUVA = 10.0, 10.0  # m, mm/h (escala fixa, sem olhar dados)


# ----------------------------------------------------------------------------- dados
def montar_canais(nivel: np.ndarray, chuva: np.ndarray) -> np.ndarray:
    """[estações, horas] -> [horas, 4*estações]: nível, máscara, chuva, máscara."""
    canais = []
    for i in range(nivel.shape[0]):
        n, c = nivel[i], chuva[i]
        canais += [np.nan_to_num(n / ESCALA_NIVEL), np.isfinite(n).astype(float),
                   np.nan_to_num(c / ESCALA_CHUVA), np.isfinite(c).astype(float)]
    return np.stack(canais, axis=1).astype(np.float32)


def janelas(nivel: np.ndarray, chuva: np.ndarray, janela: int = JANELA,
            horizonte: int = HORIZONTE, min_alvo_na_janela: float = 0.75):
    """Monta amostras (X, y, nível atual, índice da hora t).

    Uma hora t vira amostra se o nível de Blumenau existe em t e em t+1…t+h e se
    pelo menos `min_alvo_na_janela` da janela tem nível de Blumenau.
    """
    alvo = nivel[0]
    C = montar_canais(nivel, chuva)
    ok = np.isfinite(alvo)
    cobertura = np.convolve(ok.astype(float), np.ones(janela), "full")[: len(ok)] / janela
    ts = []
    for t in range(janela - 1, len(alvo) - horizonte):
        if ok[t] and ok[t + 1: t + 1 + horizonte].all() and cobertura[t] >= min_alvo_na_janela:
            ts.append(t)
    ts = np.array(ts, dtype=int)
    X = np.stack([C[t - janela + 1: t + 1] for t in ts]) if len(ts) else np.zeros((0, janela, C.shape[1]), np.float32)
    y = np.stack([alvo[t + 1: t + 1 + horizonte] - alvo[t] for t in ts]) if len(ts) else np.zeros((0, horizonte))
    return X, y.astype(np.float32), alvo[ts] if len(ts) else np.zeros(0), ts


# ----------------------------------------------------------------------------- métricas
def metricas(obs: np.ndarray, prev: np.ndarray, atual: np.ndarray) -> dict:
    """obs/prev: níveis [N, H] em m; atual: nível em t [N]. Métricas por horizonte."""
    out = {}
    for h in range(obs.shape[1]):
        o, p = obs[:, h], prev[:, h]
        e = p - o
        r = {"rmse": float(np.sqrt(np.mean(e ** 2))), "mae": float(np.mean(np.abs(e))),
             "nse": float(1 - np.sum(e ** 2) / np.sum((o - o.mean()) ** 2)),
             "skill_vs_persistencia": float(1 - np.sum(e ** 2) / np.sum((atual - o) ** 2))}
        for cota in COTAS_M:  # só horas em que o rio ainda está abaixo da cota em t
            m = atual < cota
            ob, pr = o[m] >= cota, p[m] >= cota
            a, b, c = int((ob & pr).sum()), int((~ob & pr).sum()), int((ob & ~pr).sum())
            r[f"cota_{cota:g}m"] = {"acertos": a, "falsos_alarmes": b, "perdas": c,
                                    "pod": a / (a + c) if a + c else None,
                                    "far": b / (a + b) if a + b else None,
                                    "csi": a / (a + b + c) if a + b + c else None}
        out[f"t+{h + 1}h"] = r
    return out


def erro_de_pico(tempo_idx: np.ndarray, obs: np.ndarray, prev: np.ndarray, cota: float = 4.0,
                 separacao_h: int = 48) -> list[dict]:
    """Para cada evento (trecho com nível observado >= cota em t+h, separados por
    > 48 h), pega o instante do pico observado e compara com a previsão feita
    para esse mesmo instante. Assim o atraso da previsão conta como erro (a
    persistência, por exemplo, erra o pico pelo quanto o rio subiu em h horas)."""
    H = obs.shape[1]
    eventos = []
    acima = np.where((obs >= cota).any(axis=1))[0]
    if not len(acima):
        return eventos
    grupos = np.split(acima, np.where(np.diff(tempo_idx[acima]) > separacao_h)[0] + 1)
    for g in grupos:
        ev = {"inicio_idx": int(tempo_idx[g[0]]), "n_horas": int(len(g))}
        for h in range(H):
            i = g[np.argmax(obs[g, h])]
            ev[f"t+{h + 1}h"] = {"pico_obs": float(obs[i, h]), "prev_no_pico": float(prev[i, h])}
        eventos.append(ev)
    return eventos


# ----------------------------------------------------------------------------- linhas de base
def persistencia(X, atual):
    return np.repeat(atual[:, None], HORIZONTE, axis=1)


def tendencia(X, atual, horas: int = 3):
    """Extrapola a variação média das últimas `horas` horas (nível de Blumenau)."""
    n, m = X[:, :, 0] * ESCALA_NIVEL, X[:, :, 1]
    passado = n[:, -1 - horas]
    taxa = np.where(m[:, -1 - horas] > 0, (atual - passado) / horas, 0.0)
    return atual[:, None] + taxa[:, None] * np.arange(1, HORIZONTE + 1)[None, :]


class Ridge:
    """Regressão ridge em forma fechada sobre a janela achatada (ajuste só no treino)."""

    def __init__(self, alpha: float = 1.0):
        self.alpha = alpha

    def fit(self, X, y):
        A = X.reshape(len(X), -1).astype(np.float64)
        self.mu, self.sd = A.mean(0), A.std(0) + 1e-6
        A = np.hstack([(A - self.mu) / self.sd, np.ones((len(A), 1))])
        R = self.alpha * np.eye(A.shape[1]); R[-1, -1] = 0
        self.W = np.linalg.solve(A.T @ A + R, A.T @ y)
        return self

    def predict(self, X):
        A = (X.reshape(len(X), -1) - self.mu) / self.sd
        return np.hstack([A, np.ones((len(A), 1))]) @ self.W


# ----------------------------------------------------------------------------- GRU
def criar_gru(n_canais: int, oculto: int = 64):
    import torch.nn as nn

    class GRUNivel(nn.Module):
        def __init__(self):
            super().__init__()
            self.gru = nn.GRU(n_canais, oculto, batch_first=True)
            self.saida = nn.Linear(oculto, HORIZONTE)

        def forward(self, x):
            _, h = self.gru(x)
            return self.saida(h[-1])

    return GRUNivel()


def treinar_gru(Xtr, ytr, Xva, yva, semente: int, epocas: int, paciencia: int = 8, lote: int = 256):
    import torch
    torch.manual_seed(semente); np.random.seed(semente)
    modelo = criar_gru(Xtr.shape[2])
    opt = torch.optim.Adam(modelo.parameters(), lr=1e-3)
    Xt, yt = torch.from_numpy(Xtr), torch.from_numpy(ytr)
    Xv, yv = torch.from_numpy(Xva), torch.from_numpy(yva)
    melhor, estado, sem_melhora, hist = np.inf, None, 0, []
    for ep in range(epocas):
        modelo.train()
        perm = torch.randperm(len(Xt))
        for i in range(0, len(Xt), lote):
            b = perm[i: i + lote]
            opt.zero_grad()
            perda = torch.mean((modelo(Xt[b]) - yt[b]) ** 2)
            perda.backward(); opt.step()
        modelo.eval()
        with torch.no_grad():
            rmse_va = float(torch.sqrt(torch.mean((modelo(Xv) - yv) ** 2)))
        hist.append({"epoca": ep + 1, "rmse_validacao_delta_m": rmse_va})
        if rmse_va < melhor:
            melhor, sem_melhora = rmse_va, 0
            estado = {k: v.clone() for k, v in modelo.state_dict().items()}
        else:
            sem_melhora += 1
            if sem_melhora >= paciencia:
                break
    modelo.load_state_dict(estado)
    return modelo, hist


def prever_gru(modelo, X):
    import torch
    with torch.no_grad():
        return modelo(torch.from_numpy(X)).numpy()


# ----------------------------------------------------------------------------- execução
def dividir(tempo, X, y, atual, ts):
    anos = tempo[ts].astype("datetime64[Y]").astype(int) + 1970
    return {nome: (X[np.isin(anos, list(r))], y[np.isin(anos, list(r))],
                   atual[np.isin(anos, list(r))], ts[np.isin(anos, list(r))])
            for nome, r in DIVISAO.items()}


def resumo_contagens(tempo, nivel):
    anos = tempo.astype("datetime64[Y]").astype(int) + 1970
    out = {}
    for nome, r in DIVISAO.items():
        m = np.isin(anos, list(r))
        n = nivel[0, m]
        out[nome] = {"anos": f"{min(r)}–{max(r)}", "horas_com_nivel": int(np.isfinite(n).sum()),
                     **{f"horas_acima_{c:g}m": int((n >= c).sum()) for c in COTAS_M}}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epocas", type=int, default=40)
    ap.add_argument("--sementes", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--so-contagens", action="store_true")
    ap.add_argument("--divisao", choices=list(DIVISOES), default="A")
    ap.add_argument("--montante", action="store_true", help="usa também Rio do Sul, Apiúna e Timbó")
    a = ap.parse_args()
    global DIVISAO
    DIVISAO = DIVISOES[a.divisao]
    nome_exp = f"{a.divisao}-{'montante' if a.montante else 'local'}"
    saida = RESULTADOS / nome_exp
    d = np.load(DADOS)
    tempo, nivel, chuva = d["tempo"], d["nivel_m"], d["chuva_mm"]
    if not a.montante:
        nivel, chuva = nivel[:1], chuva[:1]
    contagens = resumo_contagens(tempo, nivel)
    print(json.dumps(contagens, indent=1, ensure_ascii=False))
    if a.so_contagens:
        return
    X, y, atual, ts = janelas(nivel, chuva)
    p = dividir(tempo, X, y, atual, ts)
    for k, (Xs, *_r) in p.items():
        print(f"{k}: {len(Xs)} amostras")
    Xtr, ytr, _, _ = p["treino"]; Xva, yva, ava, _ = p["validacao"]; Xte, yte, ate, tte = p["teste"]

    previsoes, res = {}, {"experimento": nome_exp, "estacoes": int(nivel.shape[0]), "contagens": contagens, "amostras": {k: len(v[0]) for k, v in p.items()}}
    previsoes["persistencia"] = persistencia(Xte, ate)
    previsoes["tendencia_3h"] = tendencia(Xte, ate)
    ridge = Ridge(alpha=10.0).fit(Xtr, ytr)
    previsoes["ridge"] = ate[:, None] + ridge.predict(Xte)
    res["ridge_validacao_rmse_delta"] = float(np.sqrt(np.mean((ridge.predict(Xva) - yva) ** 2)))

    gru_prev, res["gru_treino"] = [], {}
    for s in a.sementes:
        t0 = time.time()
        modelo, hist = treinar_gru(Xtr, ytr, Xva, yva, s, a.epocas)
        res["gru_treino"][f"semente_{s}"] = {"historico": hist, "minutos": (time.time() - t0) / 60}
        gru_prev.append(ate[:, None] + prever_gru(modelo, Xte))
        print(f"GRU semente {s}: {len(hist)} épocas, melhor validação "
              f"{min(h['rmse_validacao_delta_m'] for h in hist):.4f} m", flush=True)
        if s == a.sementes[0]:
            import torch
            saida.mkdir(parents=True, exist_ok=True)
            torch.save(modelo.state_dict(), saida / "gru_semente0.pt")
    for i, g in enumerate(gru_prev):
        previsoes[f"gru_semente_{a.sementes[i]}"] = g

    obs = ate[:, None] + yte
    res["teste"] = {k: metricas(obs, v, ate) for k, v in previsoes.items()}
    res["picos_teste_4m"] = {k: erro_de_pico(tte, obs, v) for k, v in previsoes.items()}
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "metricas.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    np.savez_compressed(saida / "previsoes_teste.npz", tempo=tempo[tte], obs=obs,
                        **{k: v for k, v in previsoes.items()})
    print("\nTeste — RMSE (m) por horizonte:")
    for k in previsoes:
        print(f"  {k:<16}" + " ".join(f"{res['teste'][k][f't+{h}h']['rmse']:.3f}" for h in range(1, 7)))


if __name__ == "__main__":
    main()

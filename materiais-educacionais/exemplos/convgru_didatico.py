"""ConvGRU didático: por que o U-RNN precisa de memória (etapa 2026-12).

Um problema de brinquedo, pequeno o bastante para treinar em ~1 min de CPU:

* terreno sintético 32x32 com um vale;
* chuva uniforme variando no tempo (uma "tempestade" por evento);
* a "verdade" vem de um simulador simplificado: a chuva vira lâmina, a água
  escorre para vizinhos mais baixos (pela superfície terreno + água) e uma
  fração drena a cada passo.

Dois modelos recebem as MESMAS entradas no instante t (chuva de agora, chuva
acumulada, relevo):

* `ConvSemMemoria`: rede convolucional que vê só o instante t;
* `ConvGRUDidatico`: a mesma rede com uma célula ConvGRU, cujo estado oculto
  h_t carrega informação de t-1, t-2, ... É a ideia central do U-RNN, sem a
  estrutura em U nem a janela deslizante.

Duas condições (5 sementes cada):

* A: entradas completas (como no U-RNN, que recebe chuva acumulada). A chuva
  acumulada já RESUME o histórico; a memória tende a acrescentar pouco e o
  ConvGRU é mais difícil de otimizar. Resultado medido em 2026-12: a CNN venceu
  em 5 de 5 sementes (R² 0,894 ± 0,013 contra 0,617 ± 0,279).
* B: só a chuva do instante. Sem memória, a rede não tem como saber quanta água
  já caiu; aqui a recorrência deveria ser indispensável. Resultado medido em
  2026-12 (30 épocas, 5 sementes): ConvGRU com RMSE menor em 5 de 5 sementes
  (0,054 ± 0,010 m contra 0,075 m da CNN; R² 0,38 contra -0,15), MAS com CSI = 0:
  ela acerta o "volume" médio e subestima os picos, sem passar do limiar de
  0,25. Memória ajuda, mas não resolve sozinha.
  Saída completa: resultados/convgru-didatico-AB-5sementes.txt

A lição não é "recorrente sempre ganha": é que a memória substitui
informação que a entrada não traz, e que comparar modelos exige várias
sementes e capacidade parecida.

Uso:
    python convgru_didatico.py                          # 5 sementes x 2 modelos (~5 min)
    python convgru_didatico.py --sementes 1 --epocas 5  # versão rápida
Requer: numpy e torch (CPU basta).
"""
from __future__ import annotations

import argparse
import time

import numpy as np
import torch
from torch import nn

N, T = 32, 24  # grade N x N, T passos por evento


# ───────────────────────── dados sintéticos ─────────────────────────

def terreno(n=N):
    y, x = np.mgrid[0:n, 0:n] / (n - 1)
    return (0.6 * (x - 0.5) ** 2 + 0.3 * y + 0.05 * np.sin(6 * x)).astype("float32")


def simular(chuva, z, k=0.25, dreno=0.03):
    """Lâmina d'água (T, N, N) a partir da chuva (T,) e do relevo z (N, N)."""
    h = np.zeros_like(z)
    saida = []
    for r in chuva:
        h = h + r
        s = z + h
        fluxo = np.zeros_like(h)
        for eixo, passo in ((0, 1), (0, -1), (1, 1), (1, -1)):
            viz = np.roll(s, passo, axis=eixo)
            q = k * np.clip(s - viz, 0, None) / 4
            q = np.minimum(q, h / 4)                         # não sai mais água do que existe
            fluxo -= q
            fluxo += np.roll(q, -passo, axis=eixo)
        h = np.clip((h + fluxo) * (1 - dreno), 0, None)
        saida.append(h.copy())
    return np.stack(saida).astype("float32")


def evento(semente):
    rng = np.random.default_rng(semente)
    pico, dur, inten = rng.integers(3, 10), rng.integers(4, 10), rng.uniform(0.02, 0.06)
    t = np.arange(T)
    chuva = (inten * np.exp(-0.5 * ((t - pico) / (dur / 2.5)) ** 2)).astype("float32")
    return chuva


def tensores(chuva, z, com_acumulada=True):
    """Entradas (T, 3, N, N) = [chuva_t, chuva_acumulada_t, relevo] e alvo (T, 1, N, N).
    Com com_acumulada=False o canal da chuva acumulada é zerado: o modelo só vê
    a chuva do instante e precisa "lembrar" o resto."""
    alvo = simular(chuva, z)
    acum = np.cumsum(chuva) if com_acumulada else np.zeros_like(chuva)
    x = np.stack([np.stack([np.full_like(z, c), np.full_like(z, a), z])
                  for c, a in zip(chuva, acum)])
    return torch.from_numpy(x), torch.from_numpy(alvo[:, None])


# ───────────────────────── modelos ─────────────────────────

class CelulaConvGRU(nn.Module):
    """h_t = (1-z)*h_{t-1} + z*h~ ; z (atualização) e r (reset) vêm de convoluções."""

    def __init__(self, ent, oculto, k=3):
        super().__init__()
        self.oculto = oculto
        self.portas = nn.Conv2d(ent + oculto, 2 * oculto, k, padding=k // 2)
        self.cand = nn.Conv2d(ent + oculto, oculto, k, padding=k // 2)

    def forward(self, x, h):
        z, r = torch.sigmoid(self.portas(torch.cat([x, h], 1))).chunk(2, 1)
        h_til = torch.tanh(self.cand(torch.cat([x, r * h], 1)))
        return (1 - z) * h + z * h_til


class ConvGRUDidatico(nn.Module):
    def __init__(self, oculto=16):
        super().__init__()
        self.oculto = oculto
        self.enc = nn.Sequential(nn.Conv2d(3, oculto, 3, padding=1), nn.ReLU())
        self.gru = CelulaConvGRU(oculto, oculto)
        self.cabeca = nn.Conv2d(oculto, 1, 1)

    def forward(self, xs):  # xs: (T, B, 3, N, N)
        h = torch.zeros(xs.shape[1], self.oculto, *xs.shape[-2:])
        out = []
        for x in xs:
            h = self.gru(self.enc(x), h)
            out.append(nn.functional.softplus(self.cabeca(h)))  # >= 0, sem 'ReLU morta'
        return torch.stack(out)


class ConvSemMemoria(nn.Module):
    """Mesma ideia, sem estado. oculto=40 dá ~15 mil parâmetros, próximo do
    ConvGRU (~14 mil): a diferença de desempenho não vem de "mais capacidade"."""

    def __init__(self, oculto=40):
        super().__init__()
        self.rede = nn.Sequential(nn.Conv2d(3, oculto, 3, padding=1), nn.ReLU(),
                                  nn.Conv2d(oculto, oculto, 3, padding=1), nn.ReLU(),
                                  nn.Conv2d(oculto, 1, 1))

    def forward(self, xs):
        return torch.stack([nn.functional.softplus(self.rede(x)) for x in xs])


# ───────────────────────── métricas (mesma definição do test.py do U-RNN) ─────────

def metricas(pred, alvo, limiar=0.25):
    """limiar ~ entre a mediana e o 3º quartil da lâmina máxima (0,21 e 0,30)."""
    p, a = pred.ravel(), alvo.ravel()
    r2 = 1 - np.sum((p - a) ** 2) / (np.sum((a - a.mean()) ** 2) + 1e-12)
    rmse = float(np.sqrt(np.mean((p - a) ** 2)))
    pm, am = pred.max(0) > limiar, alvo.max(0) > limiar
    tp, fp, fn = (pm & am).sum(), (pm & ~am).sum(), (~pm & am).sum()
    return {"R2": float(r2), "RMSE": rmse, "CSI": float(tp / (tp + fp + fn + 1e-12))}


def treinar(modelo, treino, epocas, lr=3e-3):
    opt = torch.optim.Adam(modelo.parameters(), lr=lr)
    historico = []
    for _ in range(epocas):
        perdas = []
        for x, y in treino:
            opt.zero_grad()
            perda = nn.functional.mse_loss(modelo(x[:, None]), y[:, None])
            perda.backward()          # retropropagação através do tempo (BPTT)
            nn.utils.clip_grad_norm_(modelo.parameters(), 1.0)  # como no U-RNN (grad_clip=1)
            opt.step()
            perdas.append(perda.item())
        historico.append(float(np.mean(perdas)))
    return historico


def avaliar(modelo, dados):
    with torch.no_grad():
        ms = [metricas(modelo(x[:, None])[:, 0, 0].numpy(), y[:, 0].numpy()) for x, y in dados]
    return {k: float(np.mean([m[k] for m in ms])) for k in ms[0]}


def main(epocas=30, semente=0, verbose=True, com_acumulada=True):
    torch.manual_seed(semente)
    z = terreno()
    # Separação explícita: eventos (sementes) diferentes em cada conjunto
    treino = [tensores(evento(s), z, com_acumulada) for s in range(0, 12)]
    valid = [tensores(evento(s), z, com_acumulada) for s in range(100, 104)]
    teste = [tensores(evento(s), z, com_acumulada) for s in range(200, 206)]
    res = {}
    for nome, modelo in (("sem memória (CNN)", ConvSemMemoria()),
                         ("com memória (ConvGRU)", ConvGRUDidatico())):
        t0 = time.time()
        hist = treinar(modelo, treino, epocas)
        res[nome] = {"perda_treino_final": hist[-1], "validacao": avaliar(modelo, valid),
                     "teste": avaliar(modelo, teste), "segundos": time.time() - t0,
                     "parametros": sum(p.numel() for p in modelo.parameters())}
        if verbose:
            m = res[nome]["teste"]
            print(f"{nome:<22} params={res[nome]['parametros']:>6}  "
                  f"perda treino={hist[0]:.2e}->{hist[-1]:.2e}  "
                  f"TESTE: R2={m['R2']:.3f} RMSE={m['RMSE']:.4f} CSI={m['CSI']:.3f}  "
                  f"({res[nome]['segundos']:.0f}s)")
    return res


def varias_sementes(epocas, sementes, com_acumulada=True):
    """Uma semente só pode enganar: repete e resume média ± desvio no TESTE."""
    cond = "A: chuva + chuva acumulada + relevo" if com_acumulada else "B: só chuva do instante + relevo"
    print(f"\n=== Condição {cond} ===")
    todos = [main(epocas, s, verbose=True, com_acumulada=com_acumulada) for s in range(sementes)]
    print(f"Resumo em {sementes} sementes (TESTE, média ± desvio):")
    for nome in todos[0]:
        for k in ("R2", "RMSE", "CSI"):
            v = [r[nome]["teste"][k] for r in todos]
            print(f"  {nome:<22} {k:<5} {np.mean(v):.3f} ± {np.std(v):.3f}")
    vence = sum(r["com memória (ConvGRU)"]["teste"]["RMSE"] < r["sem memória (CNN)"]["teste"]["RMSE"]
                for r in todos)
    print(f"  ConvGRU com RMSE menor em {vence} de {sementes} sementes")
    return todos


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--epocas", type=int, default=30)
    ap.add_argument("--sementes", type=int, default=5)
    ap.add_argument("--condicao", choices=["A", "B", "ambas"], default="ambas")
    a = ap.parse_args()
    torch.set_num_threads(2)
    if a.condicao in ("A", "ambas"):
        varias_sementes(a.epocas, a.sementes, com_acumulada=True)
    if a.condicao in ("B", "ambas"):
        varias_sementes(a.epocas, a.sementes, com_acumulada=False)

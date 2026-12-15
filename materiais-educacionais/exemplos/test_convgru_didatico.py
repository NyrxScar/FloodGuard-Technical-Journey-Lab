"""Testes do ConvGRU didático (rápidos; pulados se o torch não estiver instalado)."""
import numpy as np
import pytest

torch = pytest.importorskip("torch")
import convgru_didatico as cg  # noqa: E402


def test_simulador_conserva_e_nao_negativo():
    z = cg.terreno()
    chuva = cg.evento(0)
    h = cg.simular(chuva, z)
    assert h.shape == (cg.T, cg.N, cg.N)
    assert (h >= 0).all()
    # com dreno, nunca há mais água do que choveu
    assert h[-1].mean() <= chuva.sum() + 1e-6


def test_formas_e_capacidade_parecida():
    x, y = cg.tensores(cg.evento(1), cg.terreno(), com_acumulada=False)
    assert x.shape == (cg.T, 3, cg.N, cg.N) and y.shape == (cg.T, 1, cg.N, cg.N)
    assert torch.all(x[:, 1] == 0)  # condição B: canal acumulado zerado
    gru, cnn = cg.ConvGRUDidatico(), cg.ConvSemMemoria()
    pg = sum(p.numel() for p in gru.parameters())
    pc = sum(p.numel() for p in cnn.parameters())
    assert abs(pg - pc) / pc < 0.15
    out = gru(x[:, None])
    assert out.shape == (cg.T, 1, 1, cg.N, cg.N) and (out >= 0).all()


def test_metricas_perfeitas_e_treino_reduz_perda():
    a = np.random.default_rng(0).random((cg.T, cg.N, cg.N)).astype("float32")
    m = cg.metricas(a, a)
    assert m["R2"] == pytest.approx(1.0) and m["RMSE"] == 0.0 and m["CSI"] == pytest.approx(1.0)
    torch.manual_seed(0)
    dados = [cg.tensores(cg.evento(s), cg.terreno()) for s in range(2)]
    hist = cg.treinar(cg.ConvSemMemoria(), dados, epocas=3)
    assert hist[-1] < hist[0]

"""Testes da preparação, das linhas de base e das métricas (dados sintéticos, sem rede)."""
import numpy as np
import pandas as pd
import pytest

import preparar
import rnn_nivel as r


def serie(horas=200, falta=()):
    t = np.arange(horas)
    nivel = np.stack([2 + np.sin(t / 10) + 0.01 * t] * 4)
    chuva = np.abs(np.stack([np.cos(t / 7)] * 4))
    for i in falta:
        nivel[0, i] = np.nan
    return nivel, chuva


def test_janelas_alvo_e_variacao_em_relacao_a_t():
    nivel, chuva = serie()
    X, y, atual, ts = r.janelas(nivel, chuva)
    assert X.shape[1:] == (r.JANELA, 16)
    t = ts[5]
    assert np.allclose(y[5], nivel[0, t + 1: t + 7] - nivel[0, t], atol=1e-5)
    assert np.isclose(atual[5], nivel[0, t])


def test_janelas_descarta_alvo_futuro_ausente():
    nivel, chuva = serie(falta=[100])
    _, _, _, ts = r.janelas(nivel, chuva)
    assert not any(t + 1 <= 100 <= t + 6 or t == 100 for t in ts)


def test_mascara_marca_faltas():
    nivel, chuva = serie(falta=[50])
    C = r.montar_canais(nivel, chuva)
    assert C[50, 1] == 0 and C[49, 1] == 1 and C[50, 0] == 0


def test_persistencia_tem_skill_zero_e_tendencia_acerta_reta():
    t = np.arange(100.0)
    nivel = np.stack([1 + 0.05 * t] * 4); chuva = np.zeros_like(nivel)
    X, y, atual, _ = r.janelas(nivel, chuva)
    obs = atual[:, None] + y
    m = r.metricas(obs, r.persistencia(X, atual), atual)
    assert m["t+1h"]["skill_vs_persistencia"] == pytest.approx(0.0)
    assert np.allclose(r.tendencia(X, atual), obs, atol=1e-4)


def test_contingencia_so_conta_quem_estava_abaixo_da_cota():
    atual = np.array([3.5, 3.5, 3.5, 5.0])
    obs = np.array([[4.2], [3.8], [4.1], [5.0]]).repeat(6, 1)
    prev = np.array([[4.1], [4.3], [3.9], [5.0]]).repeat(6, 1)
    c = r.metricas(obs, prev, atual)["t+1h"]["cota_4m"]
    assert (c["acertos"], c["falsos_alarmes"], c["perdas"]) == (1, 1, 1)
    assert c["csi"] == pytest.approx(1 / 3)


def test_ridge_recupera_relacao_linear():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(500, 24, 16)).astype(np.float32)
    y = X[:, -1, :6] * 0.5
    m = r.Ridge(alpha=1e-3).fit(X, y)
    assert np.allclose(m.predict(X), y, atol=1e-2)


def test_limpeza_remove_pico_isolado_e_leitura_impossivel():
    dh = pd.date_range("2020-01-01", periods=8, freq="15min")
    df = pd.DataFrame({"datahora": dh, "nivel_m": [2.0, 2.0, 2.0, 9.0, 2.0, 2.0, 25.0, 2.0],
                       "chuva_mm": [0, 1, -1, 0, 150, 0, 0, 0]})
    out = preparar.limpar(df)
    assert out["nivel_m"].isna().tolist() == [False, False, False, True, False, False, True, False]
    assert out["chuva_mm"].isna().sum() == 2


def test_agregacao_horaria_exige_3_leituras_de_chuva():
    dh = pd.date_range("2020-01-01", periods=8, freq="15min")
    df = pd.DataFrame({"datahora": dh, "nivel_m": [1.0] * 8,
                       "chuva_mm": [1, 1, 1, 1, 1, np.nan, np.nan, np.nan]})
    h = preparar.horario(df)
    assert h["chuva_mm"].iloc[0] == 4 and np.isnan(h["chuva_mm"].iloc[1])


def test_gru_aprende_sinal_simples():
    torch = pytest.importorskip("torch")
    rng = np.random.default_rng(0)
    X = rng.normal(size=(600, 24, 16)).astype(np.float32)
    y = np.repeat(X[:, -1, :1], 6, 1).astype(np.float32) * 0.3
    m, hist = r.treinar_gru(X[:500], y[:500], X[500:], y[500:], semente=0, epocas=30)
    assert hist[-1]["rmse_validacao_delta_m"] < 0.5 * float(np.std(y[500:]))


def test_erro_de_pico_penaliza_atraso_da_persistencia():
    obs = np.array([[3.0], [4.5], [6.0], [5.0]]).repeat(6, 1)
    atrasada = np.array([[2.0], [3.0], [4.5], [6.0]]).repeat(6, 1)
    ev = r.erro_de_pico(np.arange(4), obs, atrasada)
    assert len(ev) == 1 and ev[0]["t+1h"]["pico_obs"] == 6.0 and ev[0]["t+1h"]["prev_no_pico"] == 4.5

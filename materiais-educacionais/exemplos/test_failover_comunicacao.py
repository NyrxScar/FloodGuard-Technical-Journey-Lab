"""Testes do protótipo de failover (enlaces simulados; não é teste de rádio)."""
import pytest

from failover_comunicacao import (ControladorFailover, EnlaceSimulado, ErroIntegridade,
                                  Receptor, cenario_demonstracao, codificar, decodificar)


def msg(i):
    return {"message_id": f"m{i:02d}", "v": i}


def rodar(ctl, ticks):
    estados = []
    for t in range(ticks):
        ctl.tick(t, msg(t))
        estados.append(ctl.estado)
    return estados


def test_falha_isolada_nao_troca_de_enlace():
    ctl = ControladorFailover(EnlaceSimulado("p", fora_do_ar={2}), EnlaceSimulado("s"),
                              falhas_para_trocar=3)
    est = rodar(ctl, 6)
    assert "fallback_active" not in est and est[2] == "debouncing" and est[3] == "connected"


def test_troca_apos_n_falhas_consecutivas():
    ctl = ControladorFailover(EnlaceSimulado("p", fora_do_ar=set(range(1, 20))),
                              EnlaceSimulado("s"), falhas_para_trocar=3)
    est = rodar(ctl, 6)
    assert est[:4] == ["connected", "debouncing", "debouncing", "fallback_active"]


def test_histerese_no_retorno():
    p = EnlaceSimulado("p", fora_do_ar=set(range(1, 5)) | {7})
    ctl = ControladorFailover(p, EnlaceSimulado("s"), falhas_para_trocar=1, sucessos_para_voltar=3)
    est = rodar(ctl, 12)
    # primário volta no tick 5, oscila no 7 (zera a contagem) e só retorna após 3 sondagens OK
    assert est[5] == est[6] == est[7] == est[8] == est[9] == "fallback_active"
    assert est[10] == "connected"


def test_indisponibilidade_dupla_enfileira_e_reenvia_em_ordem():
    p = EnlaceSimulado("p", fora_do_ar=set(range(0, 10)))
    s = EnlaceSimulado("s", fora_do_ar={2, 3, 4})
    ctl = ControladorFailover(p, s, falhas_para_trocar=1)
    est = rodar(ctl, 8)
    assert "unavailable" in est and not ctl.fila
    ids = [decodificar(q)["message_id"] for q in s.entregues]
    assert ids == sorted(ids) and len(ids) == 8


def test_fila_limitada_registra_descarte():
    ctl = ControladorFailover(EnlaceSimulado("p", fora_do_ar=set(range(50))),
                              EnlaceSimulado("s", fora_do_ar=set(range(50))),
                              falhas_para_trocar=1, capacidade_fila=3)
    rodar(ctl, 6)
    assert len(ctl.fila) == 3
    assert sum(e["evento"] == "descarte_fila_cheia" for e in ctl.eventos) == 3


def test_receptor_descarta_duplicatas():
    rx = Receptor()
    q = codificar(msg(1))
    assert rx.receber(q) is True and rx.receber(q) is False
    assert [e["evento"] for e in rx.eventos] == ["duplicata_descartada"]


def test_crc_detecta_corrupcao():
    q = codificar(msg(1))
    with pytest.raises(ErroIntegridade):
        decodificar(q[:5] + b"X" + q[6:])
    rx = Receptor()
    s = EnlaceSimulado("s", corromper_em={0})
    s.enviar(q, 0)
    assert rx.receber(s.entregues[0]) is False
    assert rx.eventos[0]["evento"] == "rejeitado_integridade"


def test_cenario_demonstracao_sem_perdas():
    ctl, rx, _ = cenario_demonstracao()
    assert len(rx.aceitos) == 14
    transicoes = [(e["de"], e["para"]) for e in ctl.eventos if e["evento"] == "transicao"]
    assert transicoes == [("connected", "debouncing"), ("debouncing", "fallback_active"),
                          ("fallback_active", "unavailable"), ("unavailable", "fallback_active"),
                          ("fallback_active", "connected")]

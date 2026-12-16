"""Testes da análise de sensibilidade (usa as regras reais do MVP)."""
import numpy as np
import sensibilidade_motor_risco as s


def test_pesos_do_mvp_somam_1():
    assert abs(s.W0.sum() - 1) < 1e-9


def test_compensacao_hand_sozinho_gera_atencao():
    """Achado documentado: HAND ALTA sem chuva nem nível já dá 'atencao'."""
    assert s.casos_limite()["HAND ALTA, sem chuva, rio a zero, estável"][1] == "atencao"


def test_pesos_originais_reproduzem_a_base():
    F = s.grade_cenarios()
    assert np.array_equal(s.classes(F, s.W0), s.classes(F, s.W0.copy()))
    assert all(v == 0.0 for v in s.oat(F, s.classes(F, s.W0), delta=0.0).values())


def test_v2_dia_seco_com_hand_alta_e_seguro():
    """A v2 elimina a compensação: sem chuva nem nível, a classe é 'seguro'."""
    assert s.casos_limite_v2()["HAND ALTA, sem chuva, rio a zero, estável"] == "seguro"


def test_v2_evento_extremo_e_critico_em_qualquer_terreno():
    c = s.casos_limite_v2()
    assert c["HAND MUITO BAIXA, chuva e nível no máximo, subindo"] == "critico"
    assert c["HAND ALTA, chuva e nível no máximo, subindo"] == "critico"


def test_v2_tres_metros_sem_chuva_nao_e_critico():
    G = np.array([(h, 0.0, 3.0, 0.5) for h in s.HAND_PESOS])
    # 3 m é o início da cota de observação: 'atencao', e o HAND ALTA sobe um nível.
    assert list(s.classes_v2(G)) == [2, 1, 1, 1]

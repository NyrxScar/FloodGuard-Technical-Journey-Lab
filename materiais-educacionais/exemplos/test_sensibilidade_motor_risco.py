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

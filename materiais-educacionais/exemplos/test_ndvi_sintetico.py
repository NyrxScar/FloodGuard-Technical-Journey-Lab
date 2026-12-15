"""Testes do exemplo educacional de NDVI."""

import numpy as np

from ndvi_sintetico import calcular_ndvi, cena_sintetica, classificar, histograma


def test_formula_e_casos_limite():
    ndvi = calcular_ndvi(np.array([0.5, 0.2, 0.0]), np.array([0.1, 0.2, 0.0]))
    assert np.isclose(ndvi[0], (0.5 - 0.1) / (0.5 + 0.1))
    assert ndvi[1] == 0.0
    assert np.isnan(ndvi[2])  # soma zero -> NoData, nunca divisão por zero


def test_ndvi_no_intervalo_teorico():
    nir, red = cena_sintetica()
    ndvi = calcular_ndvi(nir, red)
    assert np.nanmin(ndvi) >= -1 and np.nanmax(ndvi) <= 1


def test_densidade_integra_1_e_pode_passar_de_1():
    nir, red = cena_sintetica()
    dens, bordas = histograma(calcular_ndvi(nir, red), densidade=True)
    assert np.isclose(np.sum(dens * np.diff(bordas)), 1.0)
    # A densidade pode passar de 1 sem significar "milhares de pixels" (erro da Fase 5).
    assert dens.max() > 1


def test_agua_e_vegetacao_densa_separadas():
    nir, red = cena_sintetica()
    classes = classificar(calcular_ndvi(nir, red))
    assert abs(sum(classes.values()) - 1) < 1e-9
    assert classes["agua_ou_sem_vegetacao (<0)"] > 0.2
    assert classes["vegetacao_densa (>=0.5)"] > 0.2

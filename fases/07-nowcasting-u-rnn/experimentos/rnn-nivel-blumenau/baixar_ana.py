"""Baixa séries telemétricas da ANA (nível, chuva) para a RNN de nível em Blumenau.

Fonte: serviço público de telemetria da ANA (HidroWeb / SNIRH),
`telemetriaws1.ana.gov.br/ServiceANA.asmx/DadosHidrometeorologicos`.
Os dados são da ANA (terceiros) e NÃO são versionados: ficam em `dados/brutos/`
(ignorado pelo git). Rodar de novo reaproveita o que já foi baixado.

Uso:  python baixar_ana.py [--inicio 2013] [--fim 2022] [--paralelo 4]
"""
from __future__ import annotations

import argparse
import calendar
import csv
import re
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

URL = ("https://telemetriaws1.ana.gov.br/ServiceANA.asmx/DadosHidrometeorologicos"
       "?codEstacao={c}&dataInicio={a}&dataFim={b}")
ESTACOES = {
    "83800002": "BLUMENAU (PCD) — Itajaí-Açu, alvo",
    "83300200": "RIO DO SUL - NOVO — Itajaí-Açu, montante",
    "83500000": "APIÚNA - RÉGUA NOVA — Itajaí-Açu, montante",
    "83677000": "TIMBÓ NOVO — rio Benedito, afluente",
}
DESTINO = Path(__file__).resolve().parent / "dados" / "brutos"
REGISTRO = re.compile(r"<DadosHidrometereologicos [^>]*>(.*?)</DadosHidrometereologicos>", re.S)


def _campo(registro: str, nome: str) -> str:
    m = re.search(rf"<{nome}>([^<]*)</{nome}>", registro)
    return m.group(1).strip() if m else ""


def parse_xml(texto: str) -> list[tuple[str, str, str]]:
    """Extrai (DataHora, Nivel em cm, Chuva em mm) de uma resposta XML da ANA."""
    return [(_campo(r, "DataHora"), _campo(r, "Nivel"), _campo(r, "Chuva"))
            for r in REGISTRO.findall(texto)]


def baixar_mes(codigo: str, ano: int, mes: int, tentativas: int = 4) -> str:
    arquivo = DESTINO / codigo / f"{ano}-{mes:02d}.csv"
    if arquivo.exists():
        return "cache"
    fim = calendar.monthrange(ano, mes)[1]
    url = URL.format(c=codigo, a=f"01/{mes:02d}/{ano}", b=f"{fim}/{mes:02d}/{ano}")
    for i in range(tentativas):
        try:
            texto = urllib.request.urlopen(url, timeout=180).read().decode("utf-8", "replace")
            if "DadosHidrometereologicos" not in texto and "Erro" in texto[:2000]:
                raise RuntimeError(texto[:200])
            linhas = parse_xml(texto)
            arquivo.parent.mkdir(parents=True, exist_ok=True)
            tmp = arquivo.with_suffix(".tmp")
            with tmp.open("w", newline="") as f:
                w = csv.writer(f); w.writerow(["datahora", "nivel_cm", "chuva_mm"]); w.writerows(linhas)
            tmp.rename(arquivo)
            return f"{len(linhas)}"
        except Exception as e:  # serviço instável: tenta de novo com espera
            erro = e
            time.sleep(5 * (i + 1))
    return f"falhou: {erro}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inicio", type=int, default=2013)
    ap.add_argument("--fim", type=int, default=2022)
    ap.add_argument("--paralelo", type=int, default=4)
    a = ap.parse_args()
    tarefas = [(c, y, m) for c in ESTACOES for y in range(a.inicio, a.fim + 1) for m in range(1, 13)]
    with ThreadPoolExecutor(a.paralelo) as ex:
        for (c, y, m), r in zip(tarefas, ex.map(lambda t: baixar_mes(*t), tarefas)):
            print(f"{c} {y}-{m:02d}: {r}", flush=True)


if __name__ == "__main__":
    main()

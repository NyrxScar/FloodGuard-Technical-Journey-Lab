#!/usr/bin/env python3
"""Verificador do portfólio FloodGuard Technical Journey Lab.

Checa, sobre os arquivos que SERIAM versionados (respeitando o .gitignore):
  1. estrutura mínima esperada;
  2. links internos em Markdown (arquivo de destino e âncora #seção);
  3. tamanho de arquivo (aviso > 25 MB, erro > 100 MB, limite do GitHub);
  4. privacidade: padrões de CPF, caminhos pessoais de usuário e e-mails em
     arquivos de texto.
Com --externos, testa também a disponibilidade dos links http(s) (requer rede).

Somente biblioteca padrão. Saída 0 = sem erros; 1 = há erros.
Material de terceiros/equipe preservado "como recebido" gera AVISOS, não erros.

Uso:
    python scripts/verificar_portfolio.py [--externos] [--raiz CAMINHO]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import unquote

ESTRUTURA = [
    "README.md",
    "LICENSE",
    ".gitignore",
    "CONTRIBUTING.md",
    "docs/diagnostico-inicial.md",
    "docs/trajetoria.md",
    "docs/arquitetura-geral.md",
    "docs/autoria-e-creditos.md",
    "docs/dados-e-licencas.md",
    "docs/referencias.md",
    "docs/glossario.md",
    "docs/historico-de-organizacao.md",
    "docs/relatorio-de-testes.md",
    "docs/reprodutibilidade.md",
    "docs/revisao-tecnica.md",
    "entrega-final/README.md",
    "entrega-final/poc-individual/README.md",
    "continuidade-do-projeto/README.md",
    "materiais-educacionais/README.md",
] + [
    f"fases/{d}/README.md"
    for d in (
        "01-fundamentacao",
        "02-sensoriamento-remoto",
        "03-unimesh-meshtastic-lora",
        "04-setup-tecnico",
        "05-ndvi",
        "06-suscetibilidade-hand",
        "07-nowcasting-u-rnn",
        "08-integracao-lora-json",
    )
]

# Pastas preservadas como recebidas (equipe ou terceiros): problemas viram avisos.
PRESERVADAS = (
    "continuidade-do-projeto/mvp-floodguard/",
    "fases/07-nowcasting-u-rnn/repositorio-entregue/U-RNN/",
)
# Arquivos escritos nesta organização dentro das pastas preservadas: checados com rigor.
PRESERVADAS_EXCECOES = (
    "continuidade-do-projeto/mvp-floodguard/README.md",
    "continuidade-do-projeto/mvp-floodguard/docs/NOTA-DE-ATUALIZACAO-2026-12.md",
)

AVISO_MB, ERRO_MB = 25, 100
TEXTO = {".md", ".txt", ".py", ".ipynb", ".json", ".yml", ".yaml", ".toml", ".ts", ".tsx",
         ".js", ".html", ".sql", ".cfg", ".ini", ".example", ".csv"}

RE_CPF = re.compile(r"(?<!\d)\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)")
RE_CAMINHO = re.compile(r"(?i)(?:[a-z]:\\{1,2}users\\{1,2}(?!<)[\w.\-]+|/home/(?!runner\b|<)[\w.\-]+/|/Users/(?!<)[\w.\-]+/)")
RE_EMAIL = re.compile(r"[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)*\.[a-zA-Z]{2,}\b")
EMAILS_PERMITIDOS = re.compile(r"(?i)noreply|no-reply|example\.(com|org)|users\.noreply\.github\.com|@anthropic\.com|git@github\.com")

RE_LINK = re.compile(r"(?<!!)\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
RE_IMG = re.compile(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)>?\s*\)")
RE_HTML_HREF = re.compile(r"""(?:href|src)=["']([^"']+)["']""")
RE_AUTOLINK = re.compile(r"<(https?://[^>\s]+)>")
RE_URL_NUA = re.compile(r"(?<![(<\[])https?://[^\s)<>\]`|\"']+")


class Relatorio:
    def __init__(self) -> None:
        self.erros: list[str] = []
        self.avisos: list[str] = []

    def erro(self, msg: str) -> None:
        self.erros.append(msg)

    def aviso(self, msg: str) -> None:
        self.avisos.append(msg)


def preservado(rel: str) -> bool:
    return rel.startswith(PRESERVADAS) and rel not in PRESERVADAS_EXCECOES


def arquivos_versionaveis(raiz: Path) -> list[str]:
    try:
        out = subprocess.run(
            ["git", "-C", str(raiz), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            check=True, capture_output=True,
        ).stdout.decode("utf-8")
        arquivos = [a for a in out.split("\0") if a]
        return sorted(a for a in arquivos if (raiz / a).is_file())
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("AVISO: git indisponível; considerando todos os arquivos (sem .gitignore).")
        return sorted(
            str(p.relative_to(raiz)).replace(os.sep, "/")
            for p in raiz.rglob("*")
            if p.is_file() and ".git" not in p.parts
        )


def sem_blocos_de_codigo(texto: str) -> str:
    """Remove blocos ``` e trechos `inline` para não confundir links/títulos."""
    linhas, dentro = [], False
    for linha in texto.splitlines():
        if linha.lstrip().startswith(("```", "~~~")):
            dentro = not dentro
            linhas.append("")
            continue
        if dentro:
            linhas.append("")
        elif re.match(r"^\s{0,3}#{1,6}\s", linha):
            # Títulos mantêm o código inline: a âncora do GitHub inclui esse texto.
            linhas.append(linha)
        else:
            # Código inline nunca é link (ex.: `href="/painel"` citado num relatório).
            linhas.append(re.sub(r"`[^`]*`", "", linha))
    return "\n".join(linhas)


def slug_github(titulo: str) -> str:
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", titulo)        # imagens
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)         # links -> texto
    t = re.sub(r"<[^>]+>", "", t)                           # tags HTML
    t = t.strip().lower()
    t = re.sub(r"[^\w\- ]", "", t)                          # pontuação (mantém letras/dígitos unicode)
    return t.replace(" ", "-")


def ancoras(caminho: Path, cache: dict[Path, set[str]]) -> set[str]:
    if caminho in cache:
        return cache[caminho]
    texto = sem_blocos_de_codigo(caminho.read_text(encoding="utf-8", errors="replace"))
    vistos: dict[str, int] = {}
    resultado: set[str] = set()
    for linha in texto.splitlines():
        m = re.match(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$", linha)
        if not m:
            continue
        base = slug_github(m.group(2).replace("`", ""))
        n = vistos.get(base, 0)
        resultado.add(base if n == 0 else f"{base}-{n}")
        vistos[base] = n + 1
    for m in re.finditer(r"""<a\s+(?:name|id)=["']([^"']+)["']""", texto):
        resultado.add(m.group(1))
    cache[caminho] = resultado
    return resultado


def checar_estrutura(raiz: Path, versionaveis: set[str], rel: Relatorio) -> None:
    for item in ESTRUTURA:
        if not (raiz / item).exists():
            rel.erro(f"[estrutura] ausente: {item}")
        elif item not in versionaveis:
            rel.erro(f"[estrutura] existe mas seria ignorado pelo .gitignore: {item}")


def checar_links(raiz: Path, versionaveis: list[str], rel: Relatorio) -> list[tuple[str, str]]:
    conjunto = set(versionaveis)
    diretorios = {str(Path(a).parent).replace(os.sep, "/") for a in versionaveis}
    for a in list(diretorios):
        partes = a.split("/")
        for i in range(1, len(partes)):
            diretorios.add("/".join(partes[:i]))
    cache: dict[Path, set[str]] = {}
    externos: list[tuple[str, str]] = []

    for arq in (a for a in versionaveis if a.endswith(".md")):
        caminho = raiz / arq
        texto = sem_blocos_de_codigo(caminho.read_text(encoding="utf-8", errors="replace"))
        alvos = RE_LINK.findall(texto) + RE_IMG.findall(texto) + RE_HTML_HREF.findall(texto)
        externos += [(arq, u) for u in RE_AUTOLINK.findall(texto)]
        reportar = rel.aviso if preservado(arq) else rel.erro
        for alvo in alvos:
            if alvo.startswith(("http://", "https://")):
                externos.append((arq, alvo))
                continue
            if alvo.startswith(("mailto:", "data:", "tel:")):
                continue
            destino_txt, _, ancora = alvo.partition("#")
            destino_txt = unquote(destino_txt)
            if destino_txt:
                destino = (caminho.parent / destino_txt).resolve()
                try:
                    rel_dest = str(destino.relative_to(raiz.resolve())).replace(os.sep, "/")
                except ValueError:
                    reportar(f"[link] {arq}: aponta para fora do repositório: {alvo}")
                    continue
                if not destino.exists():
                    reportar(f"[link] {arq}: destino inexistente: {alvo}")
                    continue
                if destino.is_file() and rel_dest not in conjunto:
                    reportar(f"[link] {arq}: destino não versionado (.gitignore): {alvo}")
                    continue
                if destino.is_dir() and rel_dest not in diretorios and rel_dest != ".":
                    reportar(f"[link] {arq}: pasta sem arquivos versionados: {alvo}")
                    continue
            else:
                destino = caminho
            if ancora and destino.is_file() and destino.suffix == ".md":
                if unquote(ancora).lower() not in ancoras(destino, cache):
                    reportar(f"[âncora] {arq}: '#{ancora}' não existe em {destino_txt or arq}")
    return externos


def checar_tamanho(raiz: Path, versionaveis: list[str], rel: Relatorio) -> None:
    for arq in versionaveis:
        mb = (raiz / arq).stat().st_size / 1_048_576
        if mb > ERRO_MB:
            rel.erro(f"[tamanho] {arq}: {mb:.1f} MB (> {ERRO_MB} MB, recusado pelo GitHub)")
        elif mb > AVISO_MB:
            rel.aviso(f"[tamanho] {arq}: {mb:.1f} MB (> {AVISO_MB} MB)")


def checar_privacidade(raiz: Path, versionaveis: list[str], rel: Relatorio) -> None:
    for arq in versionaveis:
        p = raiz / arq
        if p.suffix.lower() not in TEXTO or p.stat().st_size > 5_000_000:
            continue
        texto = p.read_text(encoding="utf-8", errors="replace")
        reportar = rel.aviso if preservado(arq) else rel.erro
        for m in RE_CPF.finditer(texto):
            rel.erro(f"[privacidade] {arq}: padrão de CPF: {m.group(0)[:4]}***")
        for m in RE_CAMINHO.finditer(texto):
            reportar(f"[privacidade] {arq}: caminho pessoal: {m.group(0)}")
        emails = {e for e in RE_EMAIL.findall(texto) if not EMAILS_PERMITIDOS.search(e)}
        emails = {e for e in emails if not re.search(r"\.(png|jpe?g|svg|gif|webp)$", e, re.I)}
        for e in sorted(emails):
            rel.aviso(f"[privacidade] {arq}: e-mail: {e}")


LOGIN_HOSTS = ("accounts.google.com", "login.microsoftonline.com", "github.com/login",
               "auth.", "/signin", "/login")


def _testar_url(url: str) -> dict:
    """HEAD; se recusado (403/405/429/501), repete com GET. Classifica o resultado.

    Categorias: ok | redirecionado | exige_login | bloqueado_para_robos |
    nao_encontrado | erro_http | falha_de_rede.
    """
    headers = {"User-Agent": "portfolio-link-check/1.1"}
    ultimo: dict = {}
    for metodo in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=metodo, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                final = r.geturl()
                if any(h in final for h in LOGIN_HOSTS):
                    return {"categoria": "exige_login", "status": r.status, "final": final, "metodo": metodo}
                cat = "ok" if final.rstrip("/") == url.rstrip("/") else "redirecionado"
                return {"categoria": cat, "status": r.status, "final": final, "metodo": metodo}
        except urllib.error.HTTPError as e:
            ultimo = {"status": e.code, "metodo": metodo}
            if e.code in (403, 405, 429, 501) and metodo == "HEAD":
                continue
            if e.code in (401, 407):
                return {"categoria": "exige_login", **ultimo}
            if e.code in (404, 410):
                return {"categoria": "nao_encontrado", **ultimo}
            if e.code in (403, 429):
                return {"categoria": "bloqueado_para_robos", **ultimo}
            return {"categoria": "erro_http", **ultimo}
        except Exception as e:  # noqa: BLE001
            return {"categoria": "falha_de_rede", "erro": type(e).__name__, "metodo": metodo}
    return {"categoria": "erro_http", **ultimo}


def checar_externos(externos: list[tuple[str, str]], rel: Relatorio,
                    saida_json: str | None = None) -> None:
    from concurrent.futures import ThreadPoolExecutor

    urls = sorted({u.rstrip(".,;)") for _, u in externos})
    with ThreadPoolExecutor(max_workers=8) as ex:
        res = dict(zip(urls, ex.map(_testar_url, urls)))
    onde: dict[str, list[str]] = {}
    for arq, u in externos:
        onde.setdefault(u.rstrip(".,;)"), []).append(arq)
    for url, r in res.items():
        if r["categoria"] not in ("ok", "redirecionado"):
            rel.aviso(f"[externo:{r['categoria']}] {url} ({r.get('status', r.get('erro'))}) "
                      f"em {sorted(set(onde[url]))[0]}" + (" e outros" if len(set(onde[url])) > 1 else ""))
    if saida_json:
        Path(saida_json).write_text(json.dumps(
            {u: {**r, "arquivos": sorted(set(onde[u]))} for u, r in res.items()},
            indent=2, ensure_ascii=False), encoding="utf-8")
    cont: dict[str, int] = {}
    for r in res.values():
        cont[r["categoria"]] = cont.get(r["categoria"], 0) + 1
    print("Links externos por categoria:", dict(sorted(cont.items())))


def main() -> int:
    ap = argparse.ArgumentParser(description="Verificador do portfólio")
    ap.add_argument("--externos", action="store_true", help="testar links http(s) (requer rede)")
    ap.add_argument("--raiz", default=str(Path(__file__).resolve().parents[1]))
    ap.add_argument("--relatorio-links", metavar="ARQUIVO.json",
                    help="com --externos, grava o resultado de cada link em JSON")
    args = ap.parse_args()

    raiz = Path(args.raiz).resolve()
    versionaveis = arquivos_versionaveis(raiz)
    rel = Relatorio()

    checar_estrutura(raiz, set(versionaveis), rel)
    externos = checar_links(raiz, versionaveis, rel)
    checar_tamanho(raiz, versionaveis, rel)
    checar_privacidade(raiz, versionaveis, rel)
    if args.externos:
        checar_externos(externos, rel, args.relatorio_links)

    total_mb = sum((raiz / a).stat().st_size for a in versionaveis) / 1_048_576
    print(f"Arquivos versionáveis: {len(versionaveis)} ({total_mb:.1f} MB)")
    print(f"Links externos encontrados: {len({u for _, u in externos})}"
          + ("" if args.externos else " (não testados; use --externos)"))
    for a in rel.avisos:
        print(f"AVISO  {a}")
    for e in rel.erros:
        print(f"ERRO   {e}")
    print(f"\nResumo: {len(rel.erros)} erro(s), {len(rel.avisos)} aviso(s).")
    return 1 if rel.erros else 0


if __name__ == "__main__":
    sys.exit(main())

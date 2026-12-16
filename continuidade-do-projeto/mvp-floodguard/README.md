# FloodGuard (MVP): cópia preservada no portfólio

> **Atenção: este não é o README original da equipe.** O README raiz do
> repositório do MVP **não estava no acervo** (a cópia veio sem ele e sem histórico
> Git), embora outros documentos da equipe façam referência a ele. Este arquivo foi
> criado na organização do portfólio (2026-12) só para orientar a navegação. Ele
> traz números verificados por execução e não altera nenhum documento da equipe.

## O que é

Monorepo do **FloodGuard / Nelumbo**: uma plataforma de apoio à decisão sobre
inundações em Blumenau/SC. É continuidade **coletiva e posterior** à bolsa (ver
[continuidade-do-projeto](../README.md)).

| Parte | Tecnologia | Pasta |
|---|---|---|
| API e motor de risco explicável | Python, FastAPI, pydantic, SQLAlchemy | [`services/api/`](services/api/) |
| Frontend | React 19, Vite, TypeScript, Tailwind, Leaflet | [`apps/web/`](apps/web/) |
| Banco geoespacial | PostGIS 16-3.4 (docker-compose), migrations 001–003 | [`db/`](db/) |
| Pipeline geo (HAND → GeoJSON/PostGIS) | geopandas, rasterio | [`services/geo/`](services/geo/README.md) |
| Payload mesh simulado | JSON | [`services/simulator/`](services/simulator/README.md) |
| Dados leves de Blumenau | GPKG e GeoJSON (cerca de 21 MB) | [`data/hand/`](data/hand/README.md), `apps/web/public/geo/` |

## Situação verificada em 2026-12-15

| Verificação | Resultado | Evidência |
|---|---|---|
| Testes do backend (pytest) | **85/85**; **106/106** em 2026-12-16, com o motor de risco v2 | [log 12-15](../evidencias/pytest-backend-2026-12-15.txt) · [log 12-16](../evidencias/pytest-backend-2026-12-16.txt) |
| Testes do frontend (vitest) | **50/50** | [log](../evidencias/vitest-e-build-frontend-2026-12-15.txt) |
| Build de produção | OK. O aviso de bundle de 518 kB foi resolvido em 2026-12-16 (maior arquivo de 217 kB) | Idem |
| API com servidor real | 22 rotas no OpenAPI; rotas de demo e status respondem 200; rotas PostGIS respondem 503 explícito sem banco | [smoke test](../evidencias/smoke-test-api-2026-12-15.txt) |
| PostGIS e migrations | **Bloqueado por dependência externa** (Docker indisponível no ambiente) | — |
| Rotas do frontend | 11 (`/`, `/painel`, `/mapa`, `/alertas`, `/alertas/:id`, `/telemetria`, `/sos`, `/operacao`, `/abrigos`, `/acesso`, `/sobre`) e 404 | `apps/web/src` |
| Hardware e rádio | Não existe (`SIMULATION_MODE=true` é o único modo) | `.env.example` |
| U-RNN | **Não integrado** | — |

## Como executar

```bash
# API
cd services/api && python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt && python -m pytest -v
uvicorn app.main:app --reload            # http://localhost:8000/docs

# Web
cd apps/web && npm ci && npx vitest run && npm run dev   # VITE_API_URL opcional

# Banco (opcional; sem ele, a API usa o fallback estático)
cp .env.example .env && docker compose up -d postgis
```

## Histórico das fases F6 e F7

> Seções recriadas pelo portfólio em 2026-12-16. Os documentos da equipe apontam para
> as seções "F6" e "F7" de um README original que não veio no acervo. O resumo abaixo
> foi montado a partir das descrições da própria equipe em `docs/relatorio-geral-floodguard.md`
> e `docs/arvore-arquivos-floodguard.md`.

### F6 — Identidade visual, mapa funcional e backend de demo
- Mapa Leaflet real em `/mapa`, com **fallback estático geoespacial** (GeoJSON gerado por
  `services/geo/scripts/generate_web_geojson.py`) quando o PostGIS não está disponível.
- Endpoints de demonstração `GET /api/geo/demo-map` e `GET /api/geo/demo-points`.

### F7 — Alertas e abrigos simulados
- `GET /api/alerts/demo`, `GET /api/alerts/demo/{id}` e `GET /api/shelters/demo`, todos
  **simulados e sem persistência**, consumidos pelas telas `/alertas` e `/abrigos`.

## Autoria

Trabalho coletivo. A iniciativa e o projeto foram liderados por **Nyrx Oliveira
de Aquino Farias**, com **Pedro Zanette**, **Pedro Silva** e **João Benvenutti**.
A origem de cada componente está em [`docs/autoria-licenca.md`](docs/autoria-licenca.md)
(documento da equipe) e em [autoria-e-creditos.md](../../docs/autoria-e-creditos.md#3-continuidade-do-projeto-mvp-floodguard-coletivo),
que registra as divergências entre as fontes.

## Licença

O MVP é distribuído sob a **licença MIT** ([`LICENSE`](LICENSE)), com titularidade da equipe:
Nyrx Scarlett Oliveira de Aquino Farias, Pedro Zanette, Pedro Silva e João Benvenutti.
Definição informada pela responsável pelo portfólio em 2026-12-16. Dados de terceiros
(DEM, malhas IBGE, ottobacias ANA) seguem as próprias licenças ([dados-e-licencas.md](../../docs/dados-e-licencas.md)).

## Diferenças em relação à documentação da equipe

Ver [`docs/NOTA-DE-ATUALIZACAO-2026-12.md`](docs/NOTA-DE-ATUALIZACAO-2026-12.md).

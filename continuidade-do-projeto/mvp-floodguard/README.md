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
| Testes do backend (pytest) | **85/85** | [log](../evidencias/pytest-backend-2026-12-15.txt) |
| Testes do frontend (vitest) | **50/50** | [log](../evidencias/vitest-e-build-frontend-2026-12-15.txt) |
| Build de produção | OK, com aviso de bundle de 518 kB | Idem |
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

## Autoria

Trabalho coletivo. A iniciativa e o projeto foram liderados por **Nyrx Oliveira
de Aquino Farias**, com **Pedro Zanette**, **Pedro Silva** e **João Benvenutti**.
A origem de cada componente está em [`docs/autoria-licenca.md`](docs/autoria-licenca.md)
(documento da equipe) e em [autoria-e-creditos.md](../../docs/autoria-e-creditos.md#3-continuidade-do-projeto-mvp-floodguard-coletivo),
que registra as divergências entre as fontes.

## Licença

O MVP **não tem arquivo de licença** no acervo. Até a equipe decidir, todos os
direitos ficam reservados aos autores. A licença MIT da raiz deste portfólio
**não** se aplica a esta pasta.

## Diferenças em relação à documentação da equipe

Ver [`docs/NOTA-DE-ATUALIZACAO-2026-12.md`](docs/NOTA-DE-ATUALIZACAO-2026-12.md).

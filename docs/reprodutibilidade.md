# Reprodutibilidade: inventário de execução

Para cada código ou notebook do acervo: linguagem, dependências, entradas, comando,
resultado esperado, situação verificada em 2026-12-15 e limitações. Os dados
grandes **não são versionados**; o procedimento para obtê-los está em
[dados-e-licencas.md](dados-e-licencas.md).

> Recomendação geral: use um ambiente virtual por componente. As dependências
> geoespaciais (GDAL/rasterio), o PyTorch e o FastAPI têm requisitos
> conflitantes entre si.

## 1. PoC individual (`entrega-final/poc-individual/`)

| Arquivo | Linguagem | Dependências | Entradas | Comando | Resultado esperado | Situação | Limitações |
|---|---|---|---|---|---|---|---|
| `IOT/simulator.py` | Python (testado em 3.12) | folium (só para o mapa) | Nenhuma: as estações estão no código | `python IOT/simulator.py` | `data/input/telemetry_output.json` (9 payloads) e `data/mapa_estacoes.html` | Executado e testado | Leituras determinísticas; rótulos de rede fixos |
| `IOT/risk_engine.py` | Python (testado em 3.12) | numpy, scipy, pyproj | `data/input/telemetry_output.json`; `data/processed/hand_metrics.json` (opcional, com contingência) | `python IOT/risk_engine.py` | `data/processed/telemetry_processed_with_risk.json` | Executado e testado | Sem a matriz HAND, opera em contingência |
| `gis/export_hand_json.py` | Python | rasterio, numpy, pyproj | `hand.tif` | `python gis/export_hand_json.py` (caminhos no topo do script) | `data/hand_metrics.json`, que deve ser movido para `data/processed/` ([R7](revisao-tecnica.md#r7-referências-a-arquivos-inexistentes-poc)) | Executado sobre o `hand.tif` da Fase 6 | Amostra 1 a cada 5 pixels |
| `gis/calculoHandInteiro.py` | Python | geopandas, rasterio, rioxarray, whitebox, pystac-client, planetary-computer, requests | Downloads IBGE, ANA e DEM | `python gis/calculoHandInteiro.py` | `hand.tif` e camadas intermediárias em `gis/outputs_*` | Não executado | Cerca de 2 GB de download; licença do DEM a confirmar |
| `tests/` | Python | `requirements-testes.txt` | Fixture versionada (153 pontos reais) | `python -m pytest -v tests` | 63 aprovados (2026-12) | Testado | Um teste é pulado se a matriz real não existir |
| `../demonstracoes/diferencial_hand.py` (2026-12) | Python | numpy, scipy, pyproj | Fixture versionada | `python entrega-final/demonstracoes/diferencial_hand.py` | Tabela "mesmo nível, terreno diferente" | Executado e testado | Usa o motor original sem alterá-lo |

## 2. Fase 6: HAND (`fases/06-suscetibilidade-hand/hand/`)

| Arquivo | Linguagem | Dependências | Entradas | Comando | Resultado esperado | Situação | Limitações |
|---|---|---|---|---|---|---|---|
| `HAND_MAPA_BLUMENAU_Nyrx_RAPIDO.ipynb` | Python (Jupyter) | `requirements.txt` da pasta (whitebox, geopandas, rasterio…) | `outputs_dem/dem_contrib_clipped.tif` (não versionado), malha IBGE e ottobacias (gpkg versionados) | Executar as células na ordem; para reproduzir só o HAND: 8, 11, 14, 17, 28 e 29 | `outputs_hand/hand.tif` e figura do mapa | Executado parcialmente; resultado **idêntico** ao entregue | Artefato −9999 ([R9](revisao-tecnica.md#r9-artefato-hand-valor-9999-não-tratado-como-nodata-fase-6)); a célula 23 baixa o DEM |
| `Teste_HAND_MAPA_Nyrx.ipynb` | Python (Jupyter) | Idem | Caminhos locais Windows (redigidos) | — | Versão exploratória | Não executado | Caminhos absolutos; substituído pelo RAPIDO |
| `mapa_ottobacias_blumenau.html` | HTML (Folium) | Navegador | — | Abrir no navegador | Mapa interativo | Artefato entregue | Carrega tiles externos |
| `material-orientadores/codigo-base/*.ipynb` | Python | — | Dados de Porto Alegre | — | — | Não executado | Material de apoio; não versionado |

| `../experimentos/hand_correcao_nodata.py` (2026-12) | Python | rasterio, rioxarray, numpy, whitebox, geopandas, matplotlib | DEM recortado (não versionado) e polígono de Blumenau | `python hand_correcao_nodata.py --work DIR` e depois `python figura_comparacao_hand.py --work DIR` (na pasta `experimentos/`) | JSON e PNG da comparação entre o original e o corrigido | Executado | Exige o mesmo DEM local; leva alguns minutos |

### Procedimento mínimo

```bash
python -m venv .venv-geo && . .venv-geo/bin/activate
pip install -r fases/06-suscetibilidade-hand/hand/requirements.txt jupyter nbclient
# Coloque o DEM recortado em hand/outputs_dem/dem_contrib_clipped.tif
# (via célula 23 ou fonte equivalente; ver dados-e-licencas.md)
jupyter lab fases/06-suscetibilidade-hand/hand/HAND_MAPA_BLUMENAU_Nyrx_RAPIDO.ipynb
```

O registro da reexecução está em
[`evidencias/reproducao-celulas-selecionadas-2026-12-15.ipynb`](../fases/06-suscetibilidade-hand/evidencias/reproducao-celulas-selecionadas-2026-12-15.ipynb).

## 3. Fase 7: U-RNN (`fases/07-nowcasting-u-rnn/repositorio-entregue/U-RNN/`)

| Arquivo | Linguagem | Dependências | Entradas | Comando | Resultado esperado | Situação | Limitações |
|---|---|---|---|---|---|---|---|
| `code/test.py` | Python | PyTorch (CPU) + `code/requirements.txt` | `data/urbanflood24_lite/` (87 MB) e `exp/<timestamp>/save_model/*.pth.tar`, ambos baixados dos links do README e não versionados | `cd code && WANDB_MODE=disabled python test.py --exp_config configs/lite.yaml --timestamp 20260316_130418_443889` (`--device` é `auto` desde 2026-12) | Tabela de métricas (média R² 0,9890) e figuras | Executado; métricas idênticas antes e depois da correção de portabilidade | Pesos dos autores; dataset sintético |
| `code/main.py` | Python | Idem + GPU recomendada | Idem | `python main.py --exp_config configs/lite.yaml` | Treino | Não executado diretamente | Avalia no teste e tem o defeito da cabeça `cls` ([R15](revisao-tecnica.md#r15-treino-original-do-u-rnn-não-aprende-cabeça-cls-sem-gradiente)); use o harness abaixo |
| `../../experimentos/treino_urnn.py` (2026-12) | Python | torch (CPU ou CUDA), numpy, wandb (`WANDB_MODE=disabled`) | Dataset Lite | `cd fases/07-nowcasting-u-rnn/experimentos && WANDB_MODE=disabled python treino_urnn.py --run X --epochs 20 --threads 4` | `resultados/X/` com history.csv, checkpoints e status | Executado em CPU ([experimentos](../fases/07-nowcasting-u-rnn/experimentos/README.md)) | Cerca de 36 s por época em CPU com 4 threads; pico de RSS de cerca de 2,8 GB |
| `../../experimentos/baseline_analogo.py` (2026-12) | Python | numpy, torch (para importar `test.py`) | Dataset Lite | `python baseline_analogo.py` | `resultados/baselines.json` | Executado | — |
| `code/notebooks/`, `tutorials/` | Jupyter | Idem | Idem | — | Tutoriais do repositório original | Não executado | Material do upstream |
| `code/urnn_to_tensorrt.py` | Python | TensorRT + GPU NVIDIA | Modelo | — | Conversão | Não executado | Exige GPU |

## 4. MVP FloodGuard (`continuidade-do-projeto/mvp-floodguard/`)

| Componente | Linguagem | Dependências | Entradas | Comando | Resultado esperado | Situação | Limitações |
|---|---|---|---|---|---|---|---|
| `services/api` | Python (testado em 3.12) | `requirements-dev.txt` (FastAPI, pydantic, SQLAlchemy, psycopg, pytest, httpx) | `.env` opcional (ver `.env.example`) | `python -m pytest -v`; `uvicorn app.main:app --reload` | 106 testes aprovados (2026-12-16); API em `:8000` | Testado (sem banco) | Rotas PostGIS respondem 503 sem banco |
| `apps/web` | TypeScript / React 19 | `package-lock.json` | `VITE_API_URL` opcional | `npm ci && npx vitest run && npm run build`; `npm run dev` | 50 testes; `dist/` | Testado e compilado | Bundle dividido em 2026-12-16 (maior arquivo de 217 kB) |
| `db/` + `docker-compose.yml` | SQL / PostGIS | Docker | — | `docker compose up -d` | Banco com migrations 001–003 | Bloqueado por dependência externa | Docker sem permissão no ambiente de teste |
| `services/geo/scripts/*.py` | Python | geopandas, rasterio, psycopg | Rasters HAND locais | Ver `services/geo/README.md` | GeoJSON para `apps/web/public/geo` e carga no PostGIS | Não executado | Depende de dados e do banco |
| `services/geo/notebooks/*.ipynb` | Python (Colab) | Colab/Drive | Drive da equipe | — | HAND de Blumenau | Não executado | Ambiente Colab |

## 5. Fases sem código executável no acervo

| Fase | O que seria necessário | Situação |
|---|---|---|
| 02: Sentinel-2 | Script do Google Earth Engine e projeto QGIS | Ausentes (lacuna permanente) |
| 05: NDVI | Notebook GEE/geemap | Ausente (lacuna permanente). O tutorial educacional reproduz o método com dados sintéticos ([tutorial NDVI](../materiais-educacionais/tutoriais/02-ndvi-e-histogramas.md)) |
| 03, 04, 08 | Hardware LoRa/Meshtastic | Nada a executar |

## 5b. Exemplos educacionais (`materiais-educacionais/exemplos/`)

| Arquivo | Dependências | Comando | Situação |
|---|---|---|---|
| `ndvi_sintetico.py` | numpy (matplotlib opcional) | `python ndvi_sintetico.py` | Testado (4) |
| `failover_comunicacao.py` | nenhuma (stdlib) | `python failover_comunicacao.py` | Testado (8) |
| `sensibilidade_motor_risco.py` | numpy; importa `continuidade-do-projeto/.../risk_rules.py` | `python sensibilidade_motor_risco.py` | Testado (3) |
| `convgru_didatico.py` | numpy, torch (CPU) | `python convgru_didatico.py` (cerca de 5 min) | Testado (3; pulado sem torch) |

**Incompatibilidades registradas (2026-12):** o `python3` do sistema não tem numpy, então os exemplos exigem um venv. O `code/requirements.txt` do U-RNN não declara o `GitPython`, que é importado por `exp_record.py` (corrigido com import preguiçoso). O `wandb` é importado pelo `main.py` mesmo sem uso, por isso use `WANDB_MODE=disabled`. Nenhuma versão de dependência foi alterada.

## 6. Verificação estrutural

```bash
python scripts/verificar_portfolio.py             # links internos, estrutura, tamanho, privacidade
python scripts/verificar_portfolio.py --externos  # também testa os links externos (requer rede)
```

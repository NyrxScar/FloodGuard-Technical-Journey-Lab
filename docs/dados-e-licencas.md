# Dados, privacidade e licenças

## 1. Política de versionamento

| Regra | Aplicação |
|---|---|
| Rasters (`*.tif`, `*.sdat`) **não** são versionados | São grandes e podem ser regenerados pelos notebooks e scripts |
| Dados brutos de terceiros **não** são versionados | São obtidos na fonte oficial pelo procedimento descrito abaixo |
| Dados sem licença declarada **não** são redistribuídos | UrbanFlood24 Lite e pesos do U-RNN |
| Material dos orientadores fica só no disco | Pastas `**/material-orientadores/` (ignoradas pelo Git) |
| Dados pessoais ficam só no disco | `_privado-local/` (ignorado pelo Git) |
| Derivados pequenos e necessários à execução **são** versionados | GeoPackages de limites e ottobacias, GeoJSONs do MVP, figuras, `hand_metrics_amostra.json` |

O total versionável é de cerca de 85 MB, e nenhum arquivo passa de 25 MB.

## 2. Inventário dos dados

| Dado | Fonte e responsável | Licença | Tamanho | Versionado? | Onde fica localmente | Como obter |
|---|---|---|---|---|---|---|
| Malha Municipal Digital 2023 | IBGE | **CC BY 4.0** (confirmado no documento de termos do IBGE, 2024) | ~190 MB (zip), ~460 MB extraída | Não | `fases/06-suscetibilidade-hand/hand/outputs_dem/` | Baixada automaticamente pelo notebook RAPIDO (célula "Parte 4"). URL: `https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2023/Brasil/BR_Municipios_2023.zip` (alternativa: `.../UFs/SC/SC_Municipios_2023.zip`) |
| Ottobacias | ANA, via API REST do SNIRH | Dados públicos da ANA; **termos de reuso a confirmar** | < 1 MB por consulta | Sim, recortes de Blumenau (`ottobacias_blumenau_*.gpkg`) | `.../hand/outputs_dem/` | Consulta automática pela bounding box (célula "Parte 4") |
| Séries telemétricas (nível e chuva, 15 min) de 4 estações do Itajaí | ANA, serviço `telemetriaws1.ana.gov.br/ServiceANA.asmx` | Dados públicos da ANA; **termos de reuso a confirmar** | ~33 MB em CSV (2013–2022) | Não (`dados/` no `.gitignore`); só métricas e pesos do modelo | `fases/07-nowcasting-u-rnn/experimentos/rnn-nivel-blumenau/dados/` | `baixar_ana.py` (2026-12-16) |
| DEM: ANADEM (opção A) ou Copernicus DEM GLO-30 (fallback) | ANA/SNIRH; ESA/DLR/Airbus via Microsoft Planetary Computer | Copernicus DEM: licença própria Copernicus (o STAC registra `proprietary`), **gratuita e com redistribuição permitida**, desde que se informe a origem. Derivados devem trazer o aviso "produced using Copernicus WorldDEM-30 © DLR e.V. …" ([licença COPDEM-30](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf), conferida em 2026-12). ANADEM v1.0 (ANA/UFRGS): **licença não localizada** nos registros do SNIRH consultados em 2026-12. Como o ANADEM é derivado do Copernicus GLO-30 ([UFRGS/HGE](https://www.ufrgs.br/hge/anadem-modelo-digital-de-terreno-mdt/)), presume-se que herde o aviso de atribuição, **mas isso não foi confirmado** | DEM recortado de Blumenau: 6,6 MB | Não | `.../hand/outputs_dem/dem_contrib_clipped.tif` | Célula "Parte 6" do notebook RAPIDO, que tenta o ANADEM tile 22J e depois o STAC `cop-dem-glo-30`. **Não se sabe qual das duas fontes gerou o DEM entregue**, porque o arquivo `dem_source.tif` não está no acervo |
| HAND de Blumenau (`hand.tif`) | Derivado (Nyrx) | Segue a licença do DEM | 26 MB | Não | `.../hand/outputs_hand/` | Regenerar com o notebook RAPIDO, que produz o resultado idêntico ao entregue (ver Fase 6) |
| `hand_metrics.json` (PoC) | Derivado (Nyrx) | Segue a licença do DEM | 19,5 MB, 87.791 pontos | Não (o `.gitignore` da própria PoC exclui `data/processed/*`) | `entrega-final/poc-individual/data/processed/` | `python gis/calculoHandInteiro.py` e depois `python gis/export_hand_json.py` (este grava em `data/`) |
| `hand_metrics_amostra.json` | Subconjunto real do anterior (153 pontos a até 600 m das estações) | Segue a licença do DEM | 31 KB | Sim | `entrega-final/poc-individual/tests/fixtures/` | Já versionado; usado nos testes |
| DEM de Porto Alegre (`MDE_ROI.*`, `MED_ROI_Clipped.tif`) e AOI | Fornecido pelo orientador (Google Drive da atividade) | Não declarada | ~1,2 GB | Não | `fases/06-.../material-orientadores/codigo-base/dados-poa/` | Pedir aos orientadores |
| UrbanFlood24 Lite | Cao et al. (U-RNN), figshare DOI `10.6084/m9.figshare.28082549` | **Nenhuma licença declarada** no registro do figshare (consulta à API em 2026-12-15). **Atenção:** em `location1`, a lâmina do evento de teste `r100y_p0.5_d3h` é byte a byte idêntica à do evento de treino `r100y_p0.6_d3h` ([Fase 7, experimentos](../fases/07-nowcasting-u-rnn/experimentos/README.md)) | 87 MB, 90 arquivos | Não | `fases/07-.../repositorio-entregue/U-RNN/data/` | Ver `repositorio-entregue/U-RNN/tutorials/en/02-datasets.md` (download pelo link dos autores) |
| Pesos pré-treinados U-RNN (`checkpoint_143_...pth.tar`) | Cao et al. | Não declarada separadamente | 35 MB | Não | `.../U-RNN/exp/20260316_130418_443889/save_model/` | Ver `tutorials/en/03-pretrained-weights.md` |
| Camadas HAND do MVP (`.gpkg`, `.geojson`) | Equipe do MVP (pipeline `PedroZanette/Hand`) | Segue a licença do DEM | gpkg 18 MB, geojson 6,4 MB | Sim (necessárias ao modo de fallback do mapa) | `continuidade-do-projeto/mvp-floodguard/` | — |
| Imagens Sentinel-2 (Fase 2) | ESA/Copernicus | Dados Sentinel abertos, com atribuição | — | Só o PDF com os mapas | — | Google Earth Engine, coleção `COPERNICUS/S2_SR_HARMONIZED` (o script não está no acervo) |
| Mapas-base (OSM, Esri World Imagery) | OpenStreetMap; Esri | ODbL; termos da Esri (somente visualização) | — | Só nas figuras | — | Carregados pelo `contextily` em tempo de execução |

### Preparação local para reproduzir a Fase 6

```bash
cd fases/06-suscetibilidade-hand/hand
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt jupyter
jupyter notebook HAND_MAPA_BLUMENAU_Nyrx_RAPIDO.ipynb
# As células baixam IBGE (~190 MB), ottobacias (ANA) e o DEM; mantenha ~2 GB livres.
```

## 3. Software e textos de terceiros

| Material | Autor | Licença | Situação no portfólio |
|---|---|---|---|
| U-RNN (código) | Cao et al.; `LICENSE` MIT © 2020 jhhuang | MIT | Versionado com `LICENSE` original preservado |
| WhiteboxTools | Whitebox Geospatial Inc. | MIT (ferramenta aberta) | Dependência baixada em tempo de execução |
| Apostila UniMESH v1.0 | Prof. Lucas Moreira de Lacerda | **Publicação autorizada** (informada pela responsável, 2026-12) | Versionada em `fases/03-.../material-de-apoio/` |
| Relatório FEBRACE 2024 | Nyrx O. A. Farias e Nicoly S. de Castro | **Inclusão autorizada pela coautora** (informada pela responsável) | Versionado em `complementares/febrace-bioplastico/` |
| Enunciados, e-mails e feedbacks | Orientadores | Sem autorização de redistribuição | **Não versionados** (`material-orientadores/`); resumidos e citados com crédito |
| Código-base HAND de Porto Alegre | Prof. Alex Salazar | Sem licença declarada | **Não versionado**; descrito na Fase 6 |
| MVP FloodGuard | Equipe (ver [autoria](autoria-e-creditos.md)) | **MIT** ([LICENSE](../continuidade-do-projeto/mvp-floodguard/LICENSE)), definida em 2026-12-16 | Versionado como registro do trabalho coletivo |

## 4. Revisão de privacidade (2026-12-15)

| Verificação | Resultado | Tratamento |
|---|---|---|
| CPF | 1 ocorrência (líder do projeto) no Anexo IV | Arquivo em `_privado-local/` (não versionado) |
| E-mails de orientadores e listas de colegas | Nos e-mails das atividades | Em `material-orientadores/` (não versionado) |
| Caminho pessoal do Windows com nome de terceiro | Notebook `Teste_HAND_MAPA_Nyrx.ipynb` e README da PoC | Substituído por `<pasta-local>`; originais em `_privado-local/` |
| Caminhos pessoais de orientador (`/home/...`) | Nos notebooks do código-base | Não versionado |
| Tokens, senhas, chaves | Nenhum encontrado. `.env.example` do MVP traz apenas credenciais locais de desenvolvimento (`floodguard/floodguard`) | — |
| **E-mail pessoal da responsável** | Aparece no cabeçalho dos PDFs de autoria própria (Fases 4 e 5 e complementares) | **Pendência**: decidir se permanece. Os PDFs originais não foram editados. **Proposta (2026-12, etapa 2):** foram geradas versões públicas redigidas dos 4 PDFs (`semana-4-cultura…`, `semana-5-mercado…`, `anexo-1-setup-tecnico-integrado-sbc`, `relatorio-ndvi-semana-5`) em `_privado-local/propostas-publicas-redigidas/*-publico.pdf`, fora do Git. A redação é verdadeira (PyMuPDF `apply_redactions`, que remove o texto, e não apenas uma tarja). Depois da redação, o e-mail não aparece no `pdftotext` nem nos metadados. Os originais versionados não foram tocados (o SHA-256 foi conferido). **Decisão humana:** revisar visualmente e, se aprovado, substituir os versionados, lembrando que o histórico do Git continua contendo os originais |
| Nomes de colegas no MVP | Autoria declarada pela equipe | Mantido (crédito legítimo) |
| Caminho `/home/<usuário>/` de um colega | 1 ocorrência em `mvp-floodguard/docs/auditoria-demo-f6-2.md` (documento da equipe) | **Pendência**: documento da equipe preservado sem edição. Revisar com a equipe |
| Links para documentos no Google Docs | 2 links no notebook `HAND_MAPA_BLUMENAU_Nyrx_RAPIDO.ipynb` (documentação da Fase 6) | **Teste de 2026-12:** os dois abrem **anonimamente** (HTTP 200 em `/edit`, sem redirecionar para login), ou seja, qualquer pessoa com o link pode lê-los. **Pendência (decisão da responsável):** manter público ou restringir. Nenhuma permissão foi alterada e o notebook não foi editado ([relatório de links](relatorio-de-links.md)) |
| E-mail público do autor do U-RNN | `pyproject.toml` do repositório upstream | Mantido (metadado público do pacote, licença MIT) |

A verificação automática fica em `scripts/verificar_portfolio.py`, que busca CPF,
caminhos pessoais, e-mails e arquivos grandes entre os arquivos versionáveis.

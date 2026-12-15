# Referências

Referências usadas nas atividades, organizadas por tema. A coluna **Fase** indica
onde cada uma foi usada no acervo. Os links foram conferidos quanto à forma; a
verificação de disponibilidade fica em `scripts/verificar_portfolio.py --externos`.

## Artigos científicos centrais

| Referência | Fase |
|---|---|
| CAO, X. et al. **U-RNN high-resolution spatiotemporal nowcasting of urban flooding.** *Journal of Hydrology*, 2025. DOI: [10.1016/j.jhydrol.2025.133117](https://doi.org/10.1016/j.jhydrol.2025.133117). Código: [github.com/holmescao/U-RNN](https://github.com/holmescao/U-RNN). Dados: [figshare 28082549](https://figshare.com/articles/dataset/Supplementary_data_of_U-RNN_high-resolution_spatiotemporal_nowcasting_of_urban_flooding_/28082549) | 7 |
| NOBRE, A. D. et al. **Height Above the Nearest Drainage – a hydrologically relevant new terrain model.** *Journal of Hydrology*, 404, 2011. DOI: [10.1016/j.jhydrol.2011.03.051](https://doi.org/10.1016/j.jhydrol.2011.03.051) | 6, PoC |
| **Development of a smart sensing unit for LoRaWAN-based IoT flood monitoring and warning system in catchment areas.** *Internet of Things and Cyber-Physical Systems*, 2023. DOI: [10.1016/j.iotcps.2023.04.005](https://doi.org/10.1016/j.iotcps.2023.04.005) | 8, PoC |
| **A Meshtastic-based LoRa Mesh System for Smart Campus Applications: From Solar-Powered Sensing to Containerized Data Management.** arXiv, 2026. [arxiv.org/abs/2605.20379](https://arxiv.org/abs/2605.20379) | 8, PoC |
| ROUSE, J. W. et al. **Monitoring vegetation systems in the Great Plains with ERTS.** NASA, 1973 | 5 |
| TUCKER, C. J. **Red and photographic infrared linear combinations for monitoring vegetation.** *Remote Sensing of Environment*, 8(2), 1979. DOI: [10.1016/0034-4257(79)90013-0](https://doi.org/10.1016/0034-4257%2879%2990013-0) | 5 |
| McFEETERS, S. K. **The use of the Normalized Difference Water Index (NDWI) in the delineation of open water features.** *International Journal of Remote Sensing*, 17(7), 1996. DOI: [10.1080/01431169608948714](https://doi.org/10.1080/01431169608948714) | 2 (opcional) |

## Livros e referências nacionais (citados nas entregas)

| Referência | Fase |
|---|---|
| JENSEN, J. R. *Sensoriamento remoto do ambiente: uma perspectiva em recursos terrestres.* 2. ed. Parêntese, 2009 | 5 |
| PONZONI, F. J.; SHIMABUKURO, Y. E.; KUPLICH, T. M. *Sensoriamento remoto da vegetação.* 2. ed. Oficina de Textos, 2012 | 5 |
| TUCCI, C. E. M. *Gestão de águas pluviais urbanas.* Ministério das Cidades, 2005 | 5 |
| ANA. *Conjuntura dos recursos hídricos no Brasil 2019.* Brasília, 2019 | 5 |
| Referências do artigo SBC da Fase 4 (Prestes et al., 2025; Silva e Cintra, 2022; Nemer, Costa e Silva, 2026; CEMADEN; FEMA): ver o PDF em `fases/04-setup-tecnico/entrega/` | 4 |

## Documentação técnica oficial

| Recurso | Fase |
|---|---|
| NASA ARSET: [Fundamentals of Remote Sensing](https://appliedsciences.nasa.gov/get-involved/training/english/arset-fundamentals-remote-sensing) | 1, 2 |
| [Copernicus Sentinel-2: documentação](https://sentiwiki.copernicus.eu/web/s2-mission) | 2, 5 |
| [Google Earth Engine: guias](https://developers.google.com/earth-engine/guides) | 2, 5 |
| [QGIS: documentação](https://docs.qgis.org/) | 2 |
| [WhiteboxTools: hydrological analysis](https://jblindsay.github.io/wbt_book/available_tools/hydrological_analysis.html) | 6, PoC |
| [IBGE: malhas territoriais](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais.html) | 6 |
| [ANA / SNIRH: metadados](https://metadados.snirh.gov.br/) | 6 |
| [Microsoft Planetary Computer: Copernicus DEM GLO-30](https://planetarycomputer.microsoft.com/dataset/cop-dem-glo-30) | 6, PoC |
| [Meshtastic: documentação](https://meshtastic.org/docs/) · [MQTT](https://meshtastic.org/docs/software/integrations/mqtt/) · [Telemetry module](https://meshtastic.org/docs/configuration/module/telemetry/) | 3, 8, PoC |
| [The Things Network: LoRaWAN](https://www.thethingsnetwork.org/docs/lorawan/) | 3 |
| [Cloudflare: what is mesh networking](https://www.cloudflare.com/learning/network-layer/what-is-mesh-networking/) | 3 |
| [Embarcados: conheça a tecnologia LoRa e o protocolo LoRaWAN](https://embarcados.com.br/conheca-tecnologia-lora-e-o-protocolo-lorawan/) (substitui `embarcados.com.br/lora-introducao/`, que retornou 404 em 2026-12) | 3 |
| [PyTorch: instalação](https://pytorch.org/get-started/locally/) | 7 |
| [FastAPI](https://fastapi.tiangolo.com/) · [React](https://react.dev/) · [Leaflet](https://leafletjs.com/) · [PostGIS](https://postgis.net/documentation/) | MVP |

## Materiais de apoio do projeto

| Material | Fase |
|---|---|
| LACERDA, L. M. **Apostila Técnica UniMESH: JSON, tratamento do dado, envio para placa LoRa e validação da transmissão inicial.** v1.0, UniSENAI/ISI/FIT, 17 abr. 2026: [PDF](../fases/03-unimesh-meshtastic-lora/material-de-apoio/apostila-unimesh-validacao-prototipo-v1.pdf) | 3, 8 |
| Plano de trabalho da bolsa (Anexo IV, Edital UniSENAI nº 36/2025): não versionado (contém dados pessoais) | Contexto |

## Nota sobre ferramentas de IA

Os PDFs entregues nas Fases 4 e 5 listam o ChatGPT nas referências. O feedback da
Fase 4 observou que isso "não era necessário". O registro foi mantido nos originais
por transparência. A documentação do portfólio (2026-12) foi produzida com apoio de
assistente de IA, como registrado em [autoria-e-creditos.md](autoria-e-creditos.md).

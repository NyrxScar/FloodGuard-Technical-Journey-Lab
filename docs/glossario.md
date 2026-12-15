# Glossário

Os termos estão agrupados por tema. Cada um tem uma definição curta e indica onde
aparece no acervo.

## Risco e componentes

Esta é a distinção conceitual mais importante do projeto. Ela foi cobrada nos
enunciados das Fases 6 e 7 e pela banca da apresentação final.

| Termo | Definição | No FloodGuard |
|---|---|---|
| **Suscetibilidade** | Predisposição **natural** de uma área a sofrer o fenômeno, dada por fatores físicos (relevo, drenagem, solo). Não depende de chuva nem de pessoas | O HAND (Fase 6) mede suscetibilidade |
| **Perigo** (*hazard*) | O fenômeno potencialmente danoso **com magnitude e probabilidade**: uma cheia com certa profundidade e extensão, num certo tempo | O nível d'água medido e o nowcasting (U-RNN) descrevem o perigo |
| **Exposição** | Pessoas, edificações e infraestrutura **localizadas** na área atingível | Abrigos e população no MVP (simulados) |
| **Vulnerabilidade** | Propensão dos elementos expostos a sofrer dano (condição socioeconômica, tipo de construção, mobilidade) | Não modelada |
| **Capacidade de resposta** | Recursos para enfrentar o evento (alertas, abrigos, Defesa Civil) | Abrigos, alertas, fluxo SOS (MVP) |
| **Risco** | Combinação de perigo, exposição e vulnerabilidade, modulada pela capacidade. Forma usual: *R = f(H, E, V)* | Nenhum componente do acervo calcula risco nesse sentido completo. Os "motores de risco" da PoC e do MVP classificam **perigo contextualizado pela suscetibilidade** |

> Menor população **não reduz o perigo físico**; reduz a exposição e, portanto, o
> risco agregado (observação da banca final).

## Sensoriamento remoto

| Termo | Definição |
|---|---|
| **Sensoriamento remoto** | Obtenção de informação sobre a superfície sem contato físico, pela radiação eletromagnética refletida ou emitida |
| **Observação da Terra (EO)** | Uso sistemático de sensores orbitais para monitorar o planeta |
| **Constelação satelital** | Conjunto de satélites coordenados; reduz o tempo de revisita (por exemplo, Sentinel-2A/2B/2C) |
| **Sensor óptico (passivo)** | Mede a luz solar refletida; depende de iluminação e é bloqueado por nuvens (Sentinel-2) |
| **SAR** (*Synthetic Aperture Radar*) | Radar ativo de micro-ondas; funciona de noite e através de nuvens. A água lisa aparece escura (Sentinel-1). Útil em enchentes, que costumam ocorrer sob nebulosidade |
| **Banda espectral** | Intervalo de comprimentos de onda medido. No Sentinel-2: B02 azul, B03 verde, B04 vermelho, B08 infravermelho próximo (NIR) |
| **Composição RGB verdadeira** | B04/B03/B02 exibidas como vermelho/verde/azul (Fase 2) |
| **Reflectância** | Fração da radiação incidente refletida pelo alvo (0–1) |
| **NDVI** | `(NIR − RED)/(NIR + RED)`. Vigor da vegetação. Vegetação densa: cerca de 0,6–0,9; solo e área urbana: cerca de 0–0,3; água: tipicamente negativo (Fase 5) |
| **NDWI** (McFeeters) | `(GREEN − NIR)/(GREEN + NIR)`. Realça corpos d'água (sugerido como extensão opcional na Fase 2) |
| **Histograma de densidade** | Histograma normalizado para que a **área** total seja 1 (`density=True`). O eixo vertical **não** é contagem de pixels |
| **Google Earth Engine (GEE)** | Plataforma em nuvem para processar catálogos de imagens orbitais |
| **QGIS** | SIG livre de desktop para análise e cartografia |

## Geoprocessamento e hidrologia

| Termo | Definição |
|---|---|
| **SIG / GIS** | Sistema de informação geográfica |
| **Raster** e **vetor** | Grade de pixels (DEM, HAND) e geometrias (pontos, linhas, polígonos) |
| **CRS / EPSG** | Sistema de referência de coordenadas. EPSG:4326 = graus (WGS84); EPSG:3857 = Web Mercator (mapas web); EPSG:31982 = SIRGAS 2000 / UTM 22S (metros, usado na PoC) |
| **NoData** | Valor que marca "sem dado" num raster. Se não for declarado, é tratado como medida real (ver revisão R9) |
| **DEM / MDE** | Modelo Digital de Elevação: altitude por pixel. O Copernicus GLO-30 é um **DSM**, porque inclui prédios e vegetação |
| **Depressão espúria (*sink*)** | Célula ou região sem saída de fluxo, geralmente um erro do DEM. É removida por *fill* ou *breach* |
| **D8** | Direção de fluxo: cada célula escoa para a vizinha (entre 8) de maior declive |
| **Acumulação de fluxo** | Número de células (ou área) que drenam para cada célula |
| **Limiar de canal** (*threshold*) | Acumulação mínima para considerar uma célula parte da drenagem (2.000 células na Fase 6) |
| **HAND** | *Height Above Nearest Drainage*: desnível vertical entre a célula e o canal ao qual ela drena (Nobre et al., 2011) |
| **Ottobacias** | Codificação hierárquica de bacias de Otto Pfafstetter, adotada pela ANA |
| **WhiteboxTools** | Biblioteca de geoprocessamento hidrológico usada nas Fases 6 e na PoC |
| **KDTree** | Estrutura de busca do vizinho mais próximo, usada pela PoC para ligar a estação ao ponto HAND mais próximo |

## Inteligência artificial

| Termo | Definição |
|---|---|
| **CNN** | Rede neural convolucional; aprende filtros espaciais |
| **U-Net** | Arquitetura codificador-decodificador com conexões de atalho (*skip*) entre níveis; preserva detalhe espacial |
| **RNN / GRU** | Redes recorrentes, com memória entre passos de tempo; a GRU usa portas de atualização e de reinício |
| **ConvGRU** | GRU com convoluções no lugar de multiplicações densas; mantém a estrutura espacial do estado |
| **U-RNN** | U-Net com ConvGRU multiescala para nowcasting de inundação urbana (Cao et al., 2025) |
| **SWP** | *Sliding Window-based Pre-warming*: o treino em janelas deslizantes "aquece" o estado oculto antes do gradiente |
| **Nowcasting** | Previsão de curtíssimo prazo (minutos a poucas horas) da evolução de um fenômeno |
| **Inferência** | Usar um modelo já treinado para produzir predições |
| **Checkpoint / pesos** | Parâmetros salvos de um modelo treinado |
| **R²** | Coeficiente de determinação, `1 − SSE/SST`: fração da variância explicada. **Não** é acurácia |
| **RMSE / MAE** | Erro quadrático médio (raiz) e erro absoluto médio, nas unidades da variável (metros) |
| **CSI** | *Critical Success Index* = acertos / (acertos + falsos alarmes + perdas) para a área inundada |

## Comunicação e IoT

| Termo | Definição |
|---|---|
| **LoRa** | Modulação de rádio de longo alcance e baixa potência (Chirp Spread Spectrum), em sub-GHz (915 MHz no Brasil) |
| **Spreading Factor (SF)** | Parâmetro do LoRa: SF maior dá mais alcance e menos taxa de dados |
| **LoRaWAN** | Protocolo de rede sobre LoRa em topologia **estrela-de-estrelas**: dispositivos → gateways → servidor de rede |
| **Rede mesh** | Topologia em malha em que os nós retransmitem mensagens uns dos outros |
| **Meshtastic** | Firmware e aplicativo de código aberto que cria **rede mesh sobre LoRa** para mensagens e telemetria |
| **UniMesh / UniMESH** | Nome da rede mesh do Americas TechGuard baseada em Meshtastic (apostila do Prof. Lucas Lacerda) |
| **Gateway** | Ponte entre a rede de rádio e a internet ou o servidor |
| **MQTT** | Protocolo publicar/assinar leve, usado por Meshtastic e IoT para levar telemetria a servidores |
| **Payload** | Conteúdo útil de uma mensagem. Em LoRa é limitado a dezenas ou centenas de bytes |
| **Contrato de dados** | Especificação de campos, tipos e limites que um payload deve respeitar (o `TelemetryValidator` da PoC) |
| **UUID v4** | Identificador aleatório de 128 bits; evita duplicidade de mensagens |
| **Failover / debounce** | Troca automática para um canal reserva / espera antes de reagir a oscilações. Na PoC são **apenas rótulos simulados** |

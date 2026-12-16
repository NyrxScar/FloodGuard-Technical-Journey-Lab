# Arquitetura geral do FloodGuard

Este documento separa **quatro níveis**, que não devem ser confundidos:

1. **Arquitetura conceitual:** o que a solução completa pretende ser (Fase 4 e
   README da PoC, parte 2).
2. **PoC individual:** o que foi implementado e testado como entrega da bolsa.
3. **MVP coletivo:** o que a equipe implementou depois.
4. **Planejado / não validado:** tudo o que ainda não existe ou nunca foi testado
   em campo.

## 1. Problema

Em eventos como as cheias do RS (2024) e as recorrentes do Vale do Itajaí, a
Defesa Civil decide sob pressão com dados fragmentados: o relevo suscetível, a
chuva e o nível dos rios ficam em fontes separadas. Além disso, a comunicação
convencional (energia e rede celular) costuma falhar justamente durante o evento.

## 2. Arquitetura conceitual (fim a fim)

```mermaid
flowchart TB
    subgraph ENTRADA["1–3 · Dados de entrada e sensoriamento remoto"]
        S2["Sentinel-2 (óptico)<br/>NDVI/NDWI · Fases 2 e 5"]
        S1["Sentinel-1 (SAR)<br/>mancha d'água sob nuvens · Fase 4"]
        DEM["DEM (ANADEM / Copernicus)"]
        BASE["IBGE (limites) · ANA (ottobacias)"]
        SENS["Sensores de campo<br/>nível d'água, chuva"]
    end
    subgraph GEO["4–5 · Processamento geoespacial"]
        HAND["HAND · suscetibilidade<br/>Fase 6"]
        NOW["Nowcasting U-RNN · perigo dinâmico<br/>Fase 7"]
    end
    subgraph DEC["6 · Análise e classificação"]
        MOTOR["Motor de classificação<br/>perigo + suscetibilidade<br/>(+ exposição e vulnerabilidade: futuro)"]
    end
    subgraph COM["7–8 · Mensagens e comunicação"]
        JSON["Payload JSON validado<br/>Fase 8 / PoC"]
        MESH["LoRa / Meshtastic (mesh)<br/>LoRaWAN (estrela) · Fase 3"]
    end
    subgraph SAI["9–10 · Alertas e usuários"]
        DASH["Painel da Defesa Civil"]
        APP["Cidadão: alertas, abrigos, SOS"]
    end
    S2 --> MOTOR
    S1 --> MOTOR
    DEM --> HAND
    BASE --> HAND
    HAND --> MOTOR
    NOW -.-> MOTOR
    SENS --> JSON --> MESH --> MOTOR
    MOTOR --> DASH --> APP
```

**LoRaWAN × Meshtastic** (observação da banca): são arquiteturas diferentes.
LoRaWAN usa topologia **estrela-de-estrelas**, com gateways e um servidor de rede.
Meshtastic é uma **malha** em que os nós retransmitem uns aos outros sobre a camada
física LoRa. A solução conceitual usa as duas como caminhos de comunicação
complementares.

## 3. Implementação da PoC individual (entrega final da bolsa)

```mermaid
flowchart LR
    subgraph GIS["gis/ · offline"]
        A["calculoHandInteiro.py<br/>IBGE + ANA + DEM → WhiteboxTools"] --> B["hand.tif"]
        B --> C["export_hand_json.py<br/>1 ponto a cada 5 pixels, 4 classes"]
        C --> D[("hand_metrics.json<br/>87.791 pontos")]
    end
    subgraph IOT["IOT/"]
        E["simulator.py<br/>3 estações × 3 ciclos"] --> F{"TelemetryValidator<br/>contrato"}
        F --> G[("telemetry_output.json")]
        E --> H["PayloadCompactor<br/>−60% bytes JSON"]
        E --> M["mapa_estacoes.html<br/>(Folium)"]
        G --> R["risk_engine.py<br/>KDTree UTM 22S, raio 500 m"]
        D --> R
        R --> O[("telemetry_processed_with_risk.json<br/>classe + justificativa")]
    end
```

| Componente | Situação | Evidência |
|---|---|---|
| Simulador, validador e compactador | **Implementado e testado** | 30+ testes; log de execução |
| Motor de risco com KDTree e contingência | **Implementado e testado** | Testes de regras, limites e busca espacial |
| Integração simulador → motor | **Testado** (ponta a ponta) | `test_integracao.py` |
| Exportação HAND → JSON | **Executado** | Reexecutado sobre o `hand.tif` da Fase 6 |
| Pipeline HAND em script (`calculoHandInteiro.py`) | **Implementado, não reexecutado** | Depende de downloads de cerca de 2 GB |
| Failover LoRaWAN → Meshtastic | **Planejado** (só rótulos simulados) | [Revisão R4](revisao-tecnica.md#r4-failover-automático-lorawan--meshtastic-com-debounce-poc) |
| Hardware LoRa e envio real por Meshtastic | **Não implementado** | — |
| API REST Node, PostGIS, app Expo, push | **Planejado** (README da PoC, parte 2) | — |

## 4. Implementação do MVP (continuidade coletiva)

```mermaid
flowchart LR
    W["apps/web<br/>React 19 + Vite + Leaflet<br/>11 rotas"] -- "HTTP/JSON" --> API["services/api<br/>FastAPI · 22 rotas"]
    API --> ENG["engine/<br/>score = 0,45·HAND + 0,30·chuva<br/>+ 0,20·nível + 0,05·tendência"]
    API -. "opcional" .-> DB[("PostGIS<br/>migrations 001–003")]
    API --> FB["fallback estático<br/>public/geo/*.geojson"]
    GEO["services/geo<br/>scripts HAND → GeoJSON/PostGIS"] --> FB
    GEO -.-> DB
```

| Componente | Situação | Evidência |
|---|---|---|
| API (22 rotas), motor de risco, payload mesh simulado | **Implementado e testado** | 106/106 pytest (2026-12-16); smoke test com servidor real |
| Frontend (painel, mapa, alertas, telemetria, abrigos, SOS, operação, acesso) | **Implementado e testado** | 50/50 vitest; build de produção |
| PostGIS | **Implementado, não validado** | Docker inacessível no ambiente de teste; as rotas respondem 503 por design |
| Autenticação, persistência de alertas e abrigos | **Não implementado** | Documentação do MVP |
| U-RNN | **Não integrado** | Aparece apenas no roadmap |
| Hardware e rádio | **Não implementado** (`SIMULATION_MODE=true`) | `.env.example` |
| Deploy de demonstração | **Informado** (link na Vercel) | Não verificado em 2026-12-15 |

## 5. Relação PoC → MVP

O MVP **não é uma evolução direta do código da PoC**. É uma consolidação coletiva
de vários repositórios da equipe (ver [autoria](autoria-e-creditos.md#3-continuidade-do-projeto-mvp-floodguard-coletivo)).
O que se mantém de um para o outro:

- conceitos: HAND como camada de suscetibilidade, 4 níveis de classificação e
  justificativa textual em cada avaliação;
- o recorte de Blumenau;
- a visão de produto "Nelumbo", com papéis de visitante, cidadão e Defesa Civil,
  abrigos e SOS. Essa visão foi apresentada por Nyrx na banca da PoC e aparece
  implementada nas telas do MVP.

## 6. Próximo passo conceitual recomendado

Seguindo a banca, o primeiro passo é formalizar o modelo como
**risco = f(perigo, exposição, vulnerabilidade)**, com pesos rastreáveis e análise
de sensibilidade. Depois, reduzir o MVP ao fluxo crítico: **ingestão → perigo →
validação pela Defesa Civil → alerta → abrigo**.

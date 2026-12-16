# FloodGuard: Technical Journey Lab

**Do satélite ao alerta: a trajetória técnica de Nyrx Oliveira de Aquino Farias
no Americas TechGuard, da fundamentação à PoC de monitoramento de inundações e à
continuidade do projeto em equipe.**

Este repositório reúne, organiza e valida as entregas da bolsa de pesquisa
**Americas TechGuard** (UniSENAI, Edital 36/2025, programa *100K Strong in the
Americas*, com ISI-SE e Florida Institute of Technology). Ele separa com rigor
o que foi **entregue**, o que foi **reexecutado** e o que foi **escrito depois**
como material educacional.

## O problema

Em enchentes como as do RS (2024) e as recorrentes do Vale do Itajaí, a Defesa
Civil decide sob pressão com dados fragmentados: relevo, chuva e nível dos rios
ficam em fontes separadas. E a comunicação costuma falhar justamente durante o
evento. A pergunta que atravessa o projeto é: **como transformar dados
geoespaciais e de sensores em alertas explicáveis que cheguem a quem precisa,
mesmo sem rede celular?**

## Trajetória

```mermaid
flowchart LR
    F1[01 Fundamentação] --> F2[02 Sentinel-2] --> F5[05 NDVI] --> F6[06 HAND]
    F3[03 LoRa/Mesh] --> F4[04 Arquitetura]
    F2 --> F4
    F3 --> F8[08 JSON/Alertas]
    F6 --> POC[[PoC individual<br/>entrega final]]
    F8 --> POC
    F4 -.-> POC
    F7[07 U-RNN] -.->|roadmap| POC
    POC --> MVP[MVP FloodGuard<br/>equipe] --> INC[Incubação<br/>Inova SENAI]
```

**nov/2025 → ago/2026: bolsa (8 fases + PoC).** Depois disso, a continuidade
coletiva. Linha do tempo detalhada em [docs/trajetoria.md](docs/trajetoria.md).

## Navegação

| Fase | Tema | Status comprovado |
|---|---|---|
| [01](fases/01-fundamentacao/README.md) | Fundamentação e escolha de eixo | Estudado (parcial) |
| [02](fases/02-sensoriamento-remoto/README.md) | Sentinel-2: Porto Alegre antes e depois de maio de 2024 | Executado |
| [03](fases/03-unimesh-meshtastic-lora/README.md) | Meshtastic, LoRa e mesh (rede UniMesh) | Estudado |
| [04](fases/04-setup-tecnico/README.md) | Setup técnico integrado (artigo SBC) | Proposto |
| [05](fases/05-ndvi/README.md) | NDVI e risco de inundação | Executado |
| [06](fases/06-suscetibilidade-hand/README.md) | Suscetibilidade com HAND em Blumenau | Implementado; reexecutado |
| [07](fases/07-nowcasting-u-rnn/README.md) | Nowcasting com U-RNN (CPU) | Executado; reexecutado; treino próprio em CPU (2026-12); RNN de nível do rio em Blumenau com dados da ANA |
| [08](fases/08-integracao-lora-json/README.md) | LoRa/Meshtastic, JSON e alertas | Requisitos atendidos na PoC |
| **[Entrega final](entrega-final/README.md)** | **PoC individual**: telemetria JSON + HAND + motor de risco explicável | **Implementado e testado** (63 testes) |
| [Continuidade](continuidade-do-projeto/README.md) | MVP FloodGuard (equipe) e incubação Inova SENAI | Implementado e testado (106 + 50 testes) |
| [Complementares](complementares/) | FEBRACE 2024 (bioplástico) e atividades de cultura | — |
| [Materiais educacionais](materiais-educacionais/README.md) | Tutoriais, exercícios e desafios em 4 níveis | Escrito em 2026-12 |

### Legenda de status
**Proposto** (descrito, não feito) → **Estudado** (conceitos registrados) →
**Iniciado** (execução parcial) → **Executado** (rodou, gerou resultado) →
**Implementado** (código reutilizável) → **Testado** (testes automatizados ou
reexecução verificada) → **Validado** (confirmado com dados reais, usuários ou
campo). **Nenhuma unidade está validada em campo.**

## Entrega final × continuidade

| | PoC individual | MVP FloodGuard |
|---|---|---|
| Natureza | **Entrega oficial da bolsa** | Continuidade posterior |
| Autoria | Nyrx | **Equipe**: Nyrx (liderança), Pedro Zanette, Pedro Silva, João Benvenutti |
| Stack | Python (scipy, pyproj, folium) | FastAPI, React 19, PostGIS |
| Destaque | Contrato JSON, KDTree em UTM, regras explicáveis, contingência | Plataforma com painel, mapa, alertas, abrigos e SOS |

## Resultados verificados (2026-12-15)

- **PoC:** 63/63 testes (61 na 1ª rodada + 2 da demonstração do diferencial HAND); 9 payloads válidos; −60,67 % de bytes com a compactação.
- **HAND (Fase 6):** reexecução gerou um `hand.tif` **idêntico** ao entregue e revelou um artefato de NoData, documentado e não ocultado. Na etapa 2026-12, o HAND foi **recalculado com o NoData corrigido**: dentro da área de estudo, só 0,086 % dos pixels mudam de classe ([experimentos](fases/06-suscetibilidade-hand/experimentos/README.md)).
- **U-RNN (Fase 7):** inferência com os pesos dos autores reproduzida exatamente (R² médio 0,9890; CSI 0,9512), em CPU. Na etapa 2026-12: código portável CPU/GPU e **treino próprio de 200 épocas em CPU** (131 min). No teste, o RMSE foi de 0,0113 m, contra 0,0156 m dos pesos dos autores, com as ressalvas de uma localidade e poucos eventos. Também entraram linhas de base e a detecção de uma duplicata treino/teste no dataset ([experimentos](fases/07-nowcasting-u-rnn/experimentos/README.md)).
- **MVP:** 106/106 (backend, motor de risco v2 em 2026-12-16), 50/50 (frontend), build OK; PostGIS bloqueado por falta de Docker.

- **Etapa 2026-12 (análises, não implementações no sistema):** [sensibilidade dos pesos do motor de risco](docs/modelagem-de-risco.md), [desenho e protótipo simulado do failover](docs/comunicacao-failover.md) (não integrado; sem rádio) e [verificação de links externos](docs/relatorio-de-links.md).

Detalhes, comandos e limitações: [relatório de testes](docs/relatorio-de-testes.md) ·
[revisão técnica](docs/revisao-tecnica.md) · [reprodutibilidade](docs/reprodutibilidade.md).

## Tecnologias

Sentinel-1/2 · Google Earth Engine · QGIS · WhiteboxTools · GeoPandas · rasterio ·
HAND · PyTorch (U-RNN/ConvGRU) · LoRa · Meshtastic · LoRaWAN · MQTT · JSON ·
SciPy (KDTree) · pyproj · Folium · FastAPI · React · Leaflet · PostGIS · pytest · vitest.

## Documentação

[Diagnóstico inicial](docs/diagnostico-inicial.md) ·
[Arquitetura](docs/arquitetura-geral.md) ·
[Autoria e créditos](docs/autoria-e-creditos.md) ·
[Dados e licenças](docs/dados-e-licencas.md) ·
[Glossário](docs/glossario.md) ·
[Referências](docs/referencias.md) ·
[Modelagem de risco](docs/modelagem-de-risco.md) ·
[Comunicação e failover](docs/comunicacao-failover.md) ·
[Relatório de links](docs/relatorio-de-links.md) ·
[Histórico de organização](docs/historico-de-organizacao.md) ·
[Como contribuir](CONTRIBUTING.md)

## Agradecimentos

Aos orientadores **Valério Piana**, **Lucas Lacerda**, **Alex Salazar**,
**Milena** e **Fernando**, pela condução das atividades, pelos materiais-base e
pelos feedbacks que moldaram esta trajetória.

Aos colegas **Pedro Zanette**, **Pedro Silva** e **João Benvenutti**, pela
construção coletiva do MVP FloodGuard e pela caminhada conjunta no programa de
incubação do **Inova SENAI**, até a etapa final.

## Licença

Os documentos e o código **de autoria de Nyrx** estão sob a [licença MIT](LICENSE).
**Exceções:** o MVP (`continuidade-do-projeto/mvp-floodguard/`) é coletivo e está sob licença MIT,
com titularidade da equipe ([LICENSE](continuidade-do-projeto/mvp-floodguard/LICENSE)); o código U-RNN é de Cao et al. (MIT, com a licença
própria na pasta); a apostila UniMESH é do Prof. Lucas Lacerda (publicada com
autorização); o relatório FEBRACE é de coautoria. Dados de terceiros seguem as
licenças descritas em [dados-e-licencas.md](docs/dados-e-licencas.md).

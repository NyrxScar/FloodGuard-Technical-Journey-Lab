# Fase 8: Integração LoRa/Meshtastic, JSON e alertas

| | |
|---|---|
| **Período** | 08–18/07/2026 |
| **Status** | **Proposto** nesta pasta. O artefato específico da Fase 8 **não está no acervo**. Os requisitos foram atendidos depois pela **PoC individual** (20/07–06/08/2026), que está **implementada e testada** |
| **Autoria** | Enunciado: orientadores. PoC: Nyrx |

## Contexto e problema
Depois de suscetibilidade (Fase 6) e nowcasting (Fase 7), a Fase 8 pedia uma
etapa de integração aplicada: estruturar dados ambientais em **JSON**,
conectá-los a uma arquitetura **LoRa/Meshtastic** com referências **LoRaWAN** e
mostrar como esses dados podem apoiar alertas para celulares. A entrega pedida
era um repositório GitHub público. Quem não tivesse acesso a hardware podia
entregar uma solução por **simulação**.

## Objetivos (do enunciado)
- Estudar o artigo de 2023 sobre LoRaWAN aplicado ao monitoramento de inundações e a referência Meshtastic de 2026.
- Definir um payload JSON padronizado com leitura, localização, identificação, nível de risco, timestamp e mensagem.
- Implementar código para gerar, validar, interpretar e encaminhar os payloads.
- Documentar a integração possível com hardware e com o aplicativo Meshtastic.
- **Não afirmar que Meshtastic é LoRaWAN.**

## Conceitos e tecnologias
LoRa (camada física), Meshtastic (malha), LoRaWAN (estrela de estrelas), MQTT,
JSON Schema, UUID v4, ISO 8601, orçamento de bytes.
Ver [tutorial do payload JSON e do motor de risco](../../materiais-educacionais/tutoriais/05-payload-json-e-motor-de-risco.md).

## Como os requisitos foram atendidos (na PoC)
| Requisito | Onde | Situação |
|---|---|---|
| Payload JSON padronizado | `TelemetryValidator` em [`simulator.py`](../../entrega-final/poc-individual/IOT/simulator.py) | **Testado** |
| Validação do contrato | Idem | **Testado** (campos, tipos, limites físicos) |
| Compactação para enlace restrito | `PayloadCompactor` | **Testado** (−60,67 % de bytes JSON) |
| Interpretação e nível de risco | [`risk_engine.py`](../../entrega-final/poc-individual/IOT/risk_engine.py) | **Testado** |
| Estados de rede (LoRaWAN, Meshtastic, indisponível) | Simulador | Rótulos simulados; **failover não implementado** |
| Hardware e envio real por Meshtastic | — | **Não realizado** |
| Envio para celulares | — | Planejado (MVP e roadmap) |

Detalhes em [entrega-final](../../entrega-final/README.md).

## Dificuldades, limitações e soluções
- O artefato da Fase 8 propriamente dito não está no acervo. Como todo o material
  disponível já foi enviado, isso é uma **lacuna permanente**.
- Não há hardware. O próprio enunciado previa a alternativa por simulação.

## Aprendizados
Projetar um **contrato de dados** antes do transporte. Separar camada física,
protocolo de rede e aplicação.

## Relação com outras fases
Fase 3 (conceitos de LoRa e mesh) → **Fase 8** → PoC e MVP (payload mesh simulado).

## Material
- Enunciado e instruções (local, não versionado): `material-orientadores/periodo-8-enunciado.pdf` e `email-instrucoes-fase-8.txt`.
- [Apostila UniMESH](../03-unimesh-meshtastic-lora/material-de-apoio/apostila-unimesh-validacao-prototipo-v1.pdf): fluxo de bancada JSON → placa LoRa.

## Referências
[Artigo LoRaWAN 2023 e Meshtastic Smart Campus 2026](../../docs/referencias.md#artigos-científicos-centrais).

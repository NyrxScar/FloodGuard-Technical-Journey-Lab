# Comunicação LoRa/Meshtastic: o que existe, o que é protótipo e o que falta

> **Resumo honesto:** não há failover de comunicação **implementado** na PoC nem
> no MVP. Nesta etapa foi construído um **protótipo de software** da lógica de
> failover, testado só com **enlaces simulados**. Nenhum rádio, gateway ou nó
> Meshtastic foi usado.

## 1. Situação por componente

| Componente | Onde | O que faz de fato | Evidência |
|---|---|---|---|
| Rótulos de estado de rede | PoC, `IOT/simulator.py` | Atribui `connected`, `debouncing`, `fallback_active` ou `unavailable` **por cenário**, de forma determinística (`(ciclo + índice) % 2`). Não mede enlace | Teste `test_estado_de_rede_e_rotulo_deterministico_nao_failover` ([R4](revisao-tecnica.md#r4-failover-automático-lorawan--meshtastic-com-debounce-poc)) |
| Compactação do payload | PoC, `PayloadCompactor` | JSON minificado com chaves curtas (−60,67 % de bytes). Não é codificação binária LoRa | Testes da PoC |
| Payload "mesh" | MVP, `engine/mesh_payload.py` (Pedro Zanette) | Monta a string `FG|município|NÍVEL|região` e devolve `implemented=False`, com latência **fixa** por nível | Código e docstring do módulo |
| **Protótipo de failover** | [`materiais-educacionais/exemplos/failover_comunicacao.py`](../materiais-educacionais/exemplos/failover_comunicacao.py) (etapa 2026-12) | Máquina de estados com debounce, histerese, fila, deduplicação e CRC sobre enlaces simulados | 8 testes automatizados |
| Rádio real (LoRaWAN, Meshtastic) | — | **Não existe** | — |

## 2. O protótipo: decisões de projeto

| Requisito | Mecanismo | Parâmetro |
|---|---|---|
| Estado da conexão | Confirmação (ACK) por envio no enlace ativo; sondagem periódica do primário enquanto o secundário está ativo | — |
| Detecção de falha | Contagem de falhas **consecutivas** | `falhas_para_trocar` (debounce) |
| Critério de alternância | N falhas seguidas no primário: `connected → debouncing → fallback_active` | N = 3 por padrão |
| Recuperação | Retorno ao primário só depois de M sondagens seguidas bem-sucedidas (histerese, para não oscilar) | M = 3 por padrão |
| Indisponibilidade total | Estado `unavailable`; as mensagens vão para uma **fila limitada** (store-and-forward) e são reenviadas **em ordem** quando algum enlace volta | `capacidade_fila`; descarte do mais antigo, registrado |
| Mensagens duplicadas | O receptor guarda os `message_id` já vistos (cache LRU) e descarta repetições, como as de um reenvio durante a troca de enlace | `capacidade_cache` |
| Integridade | CRC-32 sobre o JSON canônico; quadro corrompido é rejeitado e registrado | — |
| Registro de eventos | Cada transição, enfileiramento e descarte vira um evento com o *tick* lógico e o motivo | — |

Os rótulos são os mesmos do contrato JSON da PoC. Assim, o protótipo poderia
substituir os rótulos fixos do simulador sem mudar o formato do payload.

### Cenário de demonstração (saída real)

```
cd materiais-educacionais/exemplos && python failover_comunicacao.py
t= 3: connected -> debouncing (1 falha(s) consecutiva(s))
t= 4: debouncing -> fallback_active (2 falhas consecutivas no primário)
t= 6: fallback_active -> unavailable (secundário também sem ACK)
t= 8: unavailable -> fallback_active (meshtastic voltou a confirmar)
t=11: fallback_active -> connected (2 sondagens OK no primário)
Receptor: 14 mensagens únicas aceitas de 14 geradas; 2 duplicatas descartadas
```

O que os testes garantem: uma falha isolada não troca de enlace; a troca ocorre
após N falhas; o retorno respeita a histerese, inclusive se o primário oscilar;
nenhuma mensagem se perde numa queda dupla curta e a ordem é preservada; a fila
cheia descarta e registra; duplicatas e quadros corrompidos são rejeitados.

## 3. O que o protótipo **não** resolve

| Tema | Por que importa | O que seria preciso |
|---|---|---|
| ACK em LoRaWAN | Mensagens *confirmed uplink* custam tempo no ar e o *duty cycle* é limitado (1 % em várias faixas) | Medir o custo no plano regional (AU915 no Brasil) e decidir quais mensagens pedem confirmação |
| ACK em Meshtastic | A rede é *flood routing*: confirmação ponta a ponta é limitada e a latência varia com o número de saltos | Teste de campo com nós reais |
| Tamanho do payload | O payload útil LoRa tem dezenas de bytes, conforme o *spreading factor*; o JSON compacto da PoC (175 B) passa disso em SF altos | Codificação binária (por exemplo, CBOR ou *protobuf*, como o Meshtastic já usa) |
| Relógio e ordem | O protótipo usa *ticks*; nós reais têm relógios dessincronizados | Numeração de sequência por estação |
| Segurança | CRC detecta corrupção acidental, **não** adulteração | Autenticação (o LoRaWAN tem MIC; o Meshtastic tem criptografia de canal) |
| Energia | Sondagens e reenvios gastam bateria | Ajustar intervalos à autonomia medida |

## 4. Próximos passos sugeridos

1. Integrar o protótipo ao simulador da PoC **numa cópia**, substituindo os
   rótulos fixos e preservando a entrega.
2. Bancada com dois nós Meshtastic e um gateway LoRaWAN: medir a taxa de
   entrega, a latência e o tempo de detecção de falha.
3. Só então chamar o mecanismo de "failover implementado", com essas medidas como
   evidência.

Referências: apostila UniMESH ([Fase 3](../fases/03-unimesh-meshtastic-lora/README.md)),
[documentação do Meshtastic](https://meshtastic.org/docs/) e [LoRaWAN (TTN)](https://www.thethingsnetwork.org/docs/lorawan/).

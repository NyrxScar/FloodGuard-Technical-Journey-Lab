# 4. LoRa, Meshtastic e redes mesh

*Nível: iniciante · Fases de origem: [03](../../fases/03-unimesh-meshtastic-lora/README.md) e [08](../../fases/08-integracao-lora-json/README.md) · Escrito em 2026-12*

## Fundamentos

### Três coisas diferentes
| Camada | O que é | Analogia |
|---|---|---|
| **LoRa** | Modulação de rádio (camada física), com *Chirp Spread Spectrum* em sub-GHz (915 MHz no Brasil) | A "voz" |
| **LoRaWAN** | Protocolo de rede sobre LoRa, em **estrela de estrelas**: sensores → gateways → servidor de rede → aplicação | Uma rede de telefonia com torres |
| **Meshtastic** | Firmware e aplicativo que formam uma **malha (mesh)** sobre LoRa, em que cada nó retransmite os outros | Um telefone sem fio que passa recado de vizinho em vizinho |

> A banca da apresentação final e o enunciado da Fase 8 insistiram nisso:
> **Meshtastic não é LoRaWAN.** As duas usam LoRa, mas a arquitetura de rede é
> diferente.

### Por que o LoRa vai longe
- **Sub-GHz:** menos atenuação e melhor difração que 2,4 GHz.
- **CSS:** o sinal "varre" a frequência, o que o torna robusto a ruído e permite
  receber abaixo do nível do ruído.
- **Fator de espalhamento (SF):** SF maior dá mais alcance, porém **menos bytes
  por segundo** e mais tempo no ar.

### A consequência de projeto: mensagens pequenas
Com taxas de centenas de bit/s a poucos kbit/s, mais limites de tempo de
transmissão, **cada byte conta**. Esse foi o "contra" do LoRa apontado na Fase 3,
e é a razão de existir do `PayloadCompactor` da PoC ([tutorial 5](05-payload-json-e-motor-de-risco.md)).

### Mesh × estrela em um desastre
| | Estrela (LoRaWAN) | Mesh (Meshtastic) |
|---|---|---|
| Ponto único de falha | Gateway e backhaul de internet | Não há |
| Alcance | Raio do gateway | Cresce com o número de nós |
| Gerência e escala | Melhor (servidor de rede) | Mais difícil (inundação de mensagens, limite de saltos) |
| Celular do cidadão | Não conecta diretamente | Conecta, por Bluetooth com um nó |

Daí a ideia de **dois caminhos complementares** na arquitetura conceitual. Ver
[arquitetura-geral](../../docs/arquitetura-geral.md#2-arquitetura-conceitual-fim-a-fim).

## Prática guiada (conceitual, sem hardware)
1. Abra o [meshmap.net](https://meshmap.net/) e conte os nós em SC. Na Fase 3
   eram 7. Compare com hoje.
2. Leia a [Apostila UniMESH](../../fases/03-unimesh-meshtastic-lora/material-de-apoio/apostila-unimesh-validacao-prototipo-v1.pdf),
   seções 2 e 3: a arquitetura de bancada é JSON no computador → mensagem curta
   → placa LoRa via Meshtastic.
3. Na documentação do [Meshtastic](https://meshtastic.org/docs/), localize o
   tamanho máximo de payload de uma mensagem. Compare com os 445 bytes do JSON
   completo da PoC e com os 175 bytes do JSON compactado.

## Status no projeto
Não há hardware nem envio real em nenhuma unidade do acervo. Na PoC, os estados
de rede são **rótulos simulados** ([R4](../../docs/revisao-tecnica.md#r4-failover-automático-lorawan--meshtastic-com-debounce-poc)).

### Laboratório: failover simulado (2026-12)
[`exemplos/failover_comunicacao.py`](../exemplos/failover_comunicacao.py) é um **protótipo didático em software**,
sem rádio. Ele implementa os estados `connected → debouncing → fallback_active → unavailable`, com debounce
(3 falhas seguidas para trocar), histerese (3 sondagens boas para voltar), fila *store-and-forward*,
deduplicação por `message_id` e CRC-32. O desenho e o que falta para virar um sistema real estão em
[comunicacao-failover.md](../../docs/comunicacao-failover.md).

```bash
cd materiais-educacionais/exemplos
python failover_comunicacao.py          # cenário com queda, recuperação e quadro corrompido
python -m pytest -q test_failover_comunicacao.py
```
Os testes provam a **lógica**. Não provam que o failover funciona em campo: isso exige rádios,
medição de RSSI/SNR e ensaios de cobertura.

Próximo passo: [exercícios da Fase 3](../exercicios.md#fase-3-lora-e-mesh).

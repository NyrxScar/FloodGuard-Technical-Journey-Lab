# 7. Do problema à arquitetura

*Nível: intermediário · Fase de origem: [04](../../fases/04-setup-tecnico/README.md) · Escrito em 2026-12*

## Fundamentos

### A sequência de perguntas
1. **Problema:** quem sofre, com o quê, e qual decisão está mal informada hoje?
2. **Objetivo:** que decisão o sistema deve melhorar?
3. **Dados:** o que existe (satélite, DEM, sensores, cadastros) e com que frequência?
4. **Processamento:** que transformação produz informação útil (HAND, índice, modelo)?
5. **Decisão:** que regra ou modelo converte essa informação em ação (alerta)?
6. **Comunicação:** como a mensagem chega, inclusive quando a infraestrutura falha?
7. **Usuário:** quem age, e com que interface?
8. **Evolução:** o que fica para depois, e por quê?

### Lições do feedback da Fase 4 e da banca final
| Lição | Origem |
|---|---|
| Um **diagrama** vale mais que páginas de texto para leitores técnicos | Feedback da Fase 4 |
| Respeitar o formato pedido; síntese é competência | Feedback da Fase 4 |
| Separar **escopo da PoC** e **visão futura** | Ponto positivo da banca |
| Reduzir o MVP ao **fluxo crítico** antes de ampliar | Banca |
| Nomear corretamente perigo, exposição e vulnerabilidade | Banca |

### Níveis de maturidade (usados neste portfólio)
Proposto → Estudado → Iniciado → Executado → Implementado → Testado → Validado.
Um diagrama honesto **marca** o nível de cada caixa.

## Prática guiada
1. Leia a [arquitetura geral](../../docs/arquitetura-geral.md) e identifique, em
   cada diagrama, o que é conceitual, o que é PoC e o que é MVP.
2. Escolha **um** fluxo crítico: ingestão → perigo → validação pela Defesa Civil → alerta → abrigo.
3. Desenhe-o em Mermaid, com no máximo 7 caixas, marcando o status de cada uma:

```mermaid
flowchart LR
    A["Sensor de nível<br/>(simulado)"] --> B["Contrato JSON<br/>(testado)"]
    B --> C["Motor: perigo + HAND<br/>(testado)"]
    C --> D["Validação humana<br/>Defesa Civil<br/>(planejado)"]
    D --> E["Alerta ao cidadão<br/>(planejado)"]
    E --> F["Abrigo disponível<br/>(planejado)"]
```

4. Para cada caixa "planejado", escreva o **menor experimento** que a moveria para "testado".

Próximo passo: [exercícios da Fase 4](../exercicios.md#fase-4-arquitetura).

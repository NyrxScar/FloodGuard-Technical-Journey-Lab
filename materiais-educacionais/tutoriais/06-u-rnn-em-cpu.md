# 6. Nowcasting com U-RNN em CPU

*Nível: avançado · Fase de origem: [07](../../fases/07-nowcasting-u-rnn/README.md) · Escrito em 2026-12*

## Fundamentos

### Nowcasting × suscetibilidade × risco
| | Pergunta | Exemplo no projeto |
|---|---|---|
| Suscetibilidade | Onde **pode** alagar? (estático) | HAND, Fase 6 |
| **Nowcasting** | Quanto vai alagar **nas próximas horas**, dada esta chuva? (dinâmico, perigo) | U-RNN, Fase 7 |
| Risco | Quem e o que será afetado, e com que dano? | Perigo × exposição × vulnerabilidade |

### Entradas e saídas do U-RNN (configuração Lite)
- **Entradas estáticas** (por localidade, em `geodata/`): elevação
  (`absolute_DEM.npy`), impermeabilização (`impervious.npy`) e bueiros/rede de
  drenagem (`manhole.npy`).
- **Entradas dinâmicas:** série de chuva. A lâmina dos passos anteriores é
  carregada pela própria recorrência (ConvGRU).
- **Saída por passo:** mapa de profundidade da lâmina (128 × 128 pixels de 8 m).
- **Tempo:** 36 passos de 10 min, ou seja, 6 h.

### Arquitetura em uma imagem mental
Uma **U-Net** (codificador → gargalo → decodificador com *skip connections*),
em que as convoluções comuns viram **ConvGRU**. Cada pixel ganha "memória" do
que aconteceu nos passos anteriores. A técnica **SWP** (*Sliding Window-based
Pre-warming*) treina por janelas para caber na memória.

### Ler métricas sem se enganar
| Métrica | O que mede | Armadilha |
|---|---|---|
| R² | Fração da **variância** explicada | **Não é "% de acerto"** ([R1](../../docs/revisao-tecnica.md#r1-r²-interpretado-como-precisão-u-rnn)). Com muitos pixels secos, fica alto com facilidade |
| RMSE / MAE | Erro médio em metros | 1,5 cm de RMSE parece pouco, mas compare com a profundidade típica |
| CSI | Acerto da **mancha** (acima de um limiar) | É a métrica mais próxima de "o alerta estava certo?" |

## Prática guiada

O guia completo (Windows/CPU) está no [README entregue](../../fases/07-nowcasting-u-rnn/repositorio-entregue/U-RNN/README.md).
Resumo validado em Linux em 2026-12-15:

```bash
cd fases/07-nowcasting-u-rnn/repositorio-entregue/U-RNN
python -m venv .venv && . .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r code/requirements.txt
# Baixe o UrbanFlood24 Lite para data/ e os pesos para exp/ (links no README entregue)
cd code
WANDB_MODE=disabled python test.py --exp_config configs/lite.yaml \
    --timestamp 20260316_130418_443889 --device cpu
```
Desde 2026-12, `--device` tem padrão `auto` (GPU se houver, senão CPU) e pode ser omitido.

Resultado esperado: R² médio de **0,9890**, RMSE de **0,0156 m** e CSI de
**0,9512**, em cerca de 20–60 s, a depender da CPU ([log de referência](../../fases/07-nowcasting-u-rnn/evidencias/reexecucao-inferencia-cpu-2026-12-15.txt)).

### Trilha de 10 passos aplicada
Use a [trilha](../README.md#método-a-trilha-de-10-passos) como roteiro:
- passo 4: abra `test.py` e marque os blocos de dados, modelo, inferência, métricas e figuras;
- passo 6: troque o evento ou salve as métricas em CSV;
- passo 7: construa a "Mini U-RNN" sintética ([desafio](../desafios.md#fase-7-mini-u-rnn-didática)).

## Limitações honestas
- Pesos e dataset são dos autores. Os eventos são **simulados** sobre as localidades do dataset original, e o teste usa só `location1`.
- Não há adaptação para Blumenau: faltariam DEM de alta resolução, impermeabilização e chuva de radar.
- **Não está integrado à PoC nem ao MVP.**

Próximo passo: [U-RNN do zero: memória, treino, inferência e métricas](08-u-rnn-do-zero.md) e
[exercícios da Fase 7](../exercicios.md#fase-7-u-rnn).

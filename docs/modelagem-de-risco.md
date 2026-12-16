# Modelagem de risco: perigo, exposição e vulnerabilidade

> **Situação (atualizada em 2026-12-16):** a parte "gatilho de perigo +
> modulação qualitativa pelo HAND" desta proposta **foi implementada no MVP como
> motor v2** (`continuidade-do-projeto/mvp-floodguard/docs/motor-de-risco.md`),
> com o nível do rio nas cotas oficiais do AlertaBlu. O restante (exposição,
> vulnerabilidade, calibração com eventos) continua como proposta. Nenhum peso
> novo foi criado: sem eventos observados, qualquer número seria tão arbitrário
> quanto os atuais. A v2 **não foi validada** contra eventos reais.
>
> Texto original da situação: "proposta metodológica, não implementada. Este
> documento examina os motores existentes (PoC e MVP), mede uma fragilidade deles
> e propõe como evoluir."

## 1. Os conceitos

Na formulação da redução de risco de desastres (UNDRR), **risco** é a
combinação de três dimensões:

| Dimensão | Pergunta | Exemplo em Blumenau |
|---|---|---|
| **Perigo** | O evento acontece? Com que intensidade? | Itajaí-Açu a 10 m; 120 mm em 24 h |
| **Exposição** | O que está no caminho? | Pessoas, casas, escolas e vias na mancha de inundação |
| **Vulnerabilidade** | Quanto o que está exposto sofre? | Idosos sozinhos, casas térreas, falta de rota de fuga |

A **suscetibilidade** (HAND) é a propensão do terreno a alagar, sem considerar a
chuva. Ela ajuda a estimar **onde** o perigo se manifesta, mas não é perigo, e
muito menos risco. Definições: [glossário](glossario.md#risco-e-componentes).

## 2. O que os motores atuais fazem

| | PoC (individual) | MVP (equipe) |
|---|---|---|
| Entradas | Nível d'água, chuva acumulada, HAND (classe e peso) | HAND, chuva, nível d'água, tendência |
| Forma | Regras em cascata (limiares) | Soma ponderada `0,45·HAND + 0,30·chuva + 0,20·nível + 0,05·tendência` |
| Dimensões cobertas | **Perigo** (com suscetibilidade) | **Perigo** (com suscetibilidade) |
| Exposição | Não | Não |
| Vulnerabilidade | Não | Não |
| Calibração | Nenhuma (valores demonstrativos, declarados no código) | Nenhuma (declarado em `risk_rules.py`) |

Os dois motores estimam **perigo localizado**, e não risco. Os nomes de campos
(`risk_*`) foram mantidos e estão explicados no glossário (revisão
[R11](revisao-tecnica.md#r11-suscetibilidade--perigo--exposição--vulnerabilidade--risco)).

## 3. Uma fragilidade medida: a soma compensatória

Script: [`materiais-educacionais/exemplos/sensibilidade_motor_risco.py`](../materiais-educacionais/exemplos/sensibilidade_motor_risco.py).
Ele importa as constantes **reais** do MVP e avalia 588 combinações regulares de
entradas.

**Casos-limite:**

| Situação | Score | Classe |
|---|---:|---|
| HAND ALTA, **sem chuva, rio a zero**, estável | 0,475 | **atenção** |
| HAND MUITO BAIXA, chuva e nível no máximo, subindo | 0,573 | alerta (nunca crítico) |
| HAND ALTA, chuva e nível no máximo, subindo | 1,000 | crítico |

Numa soma, um fator alto **compensa** a ausência dos outros. O terreno baixo
sozinho já leva a "atenção" num dia seco. Ou seja, a suscetibilidade, que é
estática, está sendo tratada como se fosse um gatilho.

**Sensibilidade aos pesos** (fração dos 588 cenários que mudam de classe):

| Perturbação | Muda de classe |
|---|---:|
| Peso do HAND ±20 % (um de cada vez, renormalizando) | 7–8 % |
| Peso da chuva ±20 % | ~6 % |
| Peso do nível ±20 % | ~4 % |
| Todos os pesos variando juntos, peso HAND 0,45 ± 0,04 | 5,8 % em média (p95: 11 %) |
| Todos juntos, peso HAND 0,45 ± 0,08 | 12,7 % (p95: 25 %) |
| Pesos quase arbitrários (peso HAND 0,45 ± 0,22) | 35 % (p95: 56 %) |

**Leitura:** uma dúvida moderada sobre os pesos (que hoje não têm nenhuma
justificativa empírica) muda a classe de um em cada oito cenários. O
resultado **depende da escolha dos pesos** quase tanto quanto dos dados.

## 4. Proposta: como representar cada dimensão

| Dimensão | Variável candidata | Fonte candidata | Situação |
|---|---|---|---|
| Perigo (estático) | HAND, classe de declividade | DEM Copernicus/ANADEM (já usado) | Disponível |
| Perigo (dinâmico) | Nível do Itajaí-Açu na régua de Blumenau; chuva observada e prevista | Rede hidrometeorológica (ANA/Hidroweb, Defesa Civil/AlertaBlu, Cemaden) | A integrar; conferir termos de uso |
| Perigo (previsão) | Lâmina prevista para as próximas horas | Nowcasting (U-RNN, Fase 7) | Só em dataset sintético; não adaptado a Blumenau |
| Exposição | População por setor, edificações, equipamentos críticos (escolas, hospitais) | Censo IBGE 2022 (grade e setores), OpenStreetMap (ODbL), cadastros municipais | A levantar |
| Vulnerabilidade | Idade, renda, tipo de domicílio, mobilidade reduzida | Censo IBGE 2022 (setores); cadastros da assistência social (dados sensíveis) | A levantar; exige cuidado com a LGPD |

## 5. Como combinar sem inventar pesos

Em ordem de preferência, conforme os dados disponíveis:

1. **Separar o gatilho do contexto (não compensatório).** O perigo dinâmico
   (nível e chuva) **dispara** o alerta. A suscetibilidade e a exposição
   **modulam** a prioridade e a abrangência, mas não disparam alerta sozinhas.
   Isso corrige o caso "dia seco = atenção" sem nenhum peso numérico. É o que a
   PoC já faz parcialmente, com regras em cascata.
2. **Matriz de risco qualitativa** (perigo × consequência em 3–5 níveis), como as
   usadas pela Defesa Civil. As categorias são discutidas com especialistas e
   documentadas. É transparente e auditável, mas também é subjetiva. A
   subjetividade, porém, fica explícita.
3. **Pesos aprendidos com dados**, quando houver eventos observados (cotas de
   enchente, ocorrências, manchas de satélite). Por exemplo, uma regressão
   logística de "alagou / não alagou" com validação por blocos espaciais. Os
   pesos deixam de ser opinião e passam a ser estimativa, com intervalo de
   confiança.
4. **Pesos por especialistas** (AHP, Delphi), só como último recurso, com o
   painel e a consistência registrados. Mesmo assim, os pesos precisam passar
   pela análise de sensibilidade da seção 3.

**O que evitar:** somar perigo, exposição e vulnerabilidade normalizados de 0 a 1
como se fossem comensuráveis; usar o mesmo peso para todos os municípios; e
calibrar os limiares no mesmo evento usado para avaliá-los.

## 6. Sensibilidade e validação

- **Sensibilidade:** antes de qualquer uso, publicar (a) a variação um peso por
  vez, (b) Monte Carlo sobre os pesos e (c) os casos-limite, como na seção 3.
  Se a classe muda muito com perturbações pequenas, o motor não está pronto.
- **Validação do perigo:** comparar alertas simulados com eventos passados
  (quantos eventos reais o motor teria alertado e com quanta antecedência; quantos
  falsos alarmes). Métricas: POD, FAR e CSI, separando perdas de falsos alarmes.
  Plano para o HAND: [validação com cheias históricas](../fases/06-suscetibilidade-hand/experimentos/validacao-com-cheias-historicas.md).
- **Validação do risco:** só é possível com dados de impacto (danos, ocorrências),
  e por isso fica para depois da validação do perigo.
- **Validação com usuários:** a Defesa Civil precisa entender **por que** cada
  alerta foi dado. Explicabilidade é requisito, não acessório.

### 6.1 Motor v2 implementado: o que a sensibilidade mostra (2026-12-16)

Parte 4 de `materiais-educacionais/exemplos/sensibilidade_motor_risco.py`, numa
grade física de 924 cenários (chuva 0–150 mm, nível 0–10 m, 4 classes HAND, 3
tendências):

| | v1 (soma ponderada) | v2 (gatilho + HAND) |
|---|---|---|
| HAND ALTA, seco, rio a zero | atencao | **seguro** |
| HAND MUITO BAIXA, extremo | alerta | **critico** |
| Distribuição (seguro/atencao/alerta/critico) | 57 / 334 / 360 / 173 | 72 / 174 / 168 / 510 |
| Mudança de classe, referência de chuva ±20 % | 10,2 % / 10,3 % | 7,8 % / 13,6 % |
| Mudança de classe, cotas de nível ±20 % | 1,9 % / 2,4 % | 7,8 % / 18,2 % |

54,3 % dos cenários mudam de classe entre as versões. Leitura honesta: a v2
corrige os dois casos-limite, mas é **mais conservadora** (mais `critico`, porque
o pior indicador não é diluído) e mais sensível às referências de nível, já que o
nível agora decide sozinho. A grade é uniforme, não a distribuição real de
Blumenau: a maior parte do tempo o rio fica abaixo de 3 m e sem chuva forte.
A validação com eventos observados continua pendente.

## 7. Limitações deste documento

- A análise de sensibilidade usa uma grade regular de entradas, não a
  distribuição real de chuva e nível em Blumenau. Com dados reais, as frações
  mudariam.
- As fontes da seção 4 foram listadas como candidatas. Acesso e licença **não
  foram verificados** (exceto IBGE e OSM, cujas licenças são conhecidas).
- Nada aqui substitui protocolos oficiais de alerta da Defesa Civil.

# Fase 6 · Plano de validação do HAND com registros históricos de cheia

> **Situação: planejado, não executado.** Nenhum registro de cheia observada
> (mancha, cota por rua ou ocorrência georreferenciada) está no acervo. Este
> documento define o que seria preciso para validar o mapa e como fazê-lo sem
> "ajustar o limiar até dar certo".

## Por que validar

As classes de 3, 10 e 25 m foram herdadas do código-base de Porto Alegre e
**não foram calibradas** para Blumenau. Sem comparação com cheias reais, o mapa
diz onde o relevo é baixo em relação à drenagem, mas não diz se essa leitura
coincide com onde a água efetivamente chegou.

## Fontes candidatas (a confirmar acesso e licença)

| Fonte | O que oferece | Situação |
|---|---|---|
| Defesa Civil de Blumenau: **cotas de enchente por rua** e mapa do app AlertaBlu | Nível do Itajaí-Açu (régua de Blumenau) em que cada logradouro alaga. Reportagem de 2025 informa que a última atualização é de 2011–2012 e que um novo mapa está em preparo ([NSC Total](https://www.nsctotal.com.br/?p=7352983); [boa prática AlertaBlu, MDR](https://www.gov.br/mdr/pt-br/assuntos/protecao-e-defesa-civil/boas-praticas/001_boaspraticas_monitoramentoalerta_aplicativo_alertablu_blumenau_sc_fev2022.pdf)) | **Não encontrado como dado aberto.** Pedir à Defesa Civil formato, licença e permissão de uso |
| Levantamento de cotas-enchente (FURB/Defesa Civil): 1.851 pontos ([SBRH 2013](https://files.abrhidro.org.br/Eventos/Trabalhos/66/SBRH2013__PAP013055.pdf)) | Metodologia e possivelmente os pontos | Artigo público; os pontos em si não foram localizados |
| Manchas de inundação mapeadas por satélite (por exemplo, Sentinel-1 em eventos recentes, como na Fase 2) | Extensão observada de um evento específico | Viável com Sentinel-1 (licença Copernicus livre), mas exige processamento novo |
| Setorização de risco do SGB/CPRM | Polígonos de risco alto/muito alto | Não verificada nesta etapa |

## Método proposto

1. **Separar calibração e teste.** Escolher um evento (ou um conjunto de ruas)
   para ajustar limiares e outro, **independente**, para medir o desempenho. É a
   mesma disciplina de treino × teste da Fase 7.
2. **Converter para a mesma pergunta.** A cota por rua diz "alaga quando o rio
   passa de X m". Para cada cota X, os pontos com cota ≤ X são "alagados". O HAND
   responde "altura acima da drenagem". A hipótese testável é: *pontos com cota
   de enchente menor tendem a ter HAND menor* (correlação de postos de Spearman,
   sem supor relação linear).
3. **Medir como classificação**, para cada limiar de HAND:
   - **CSI** = acertos / (acertos + falsos alarmes + perdas);
   - taxa de acerto (POD) e taxa de falso alarme (FAR), reportadas
     **separadamente**, porque para a Defesa Civil perder uma área alagada não
     custa o mesmo que um falso alarme;
   - curva ROC e AUC variando o limiar, em vez de fixar 3 m de antemão.
4. **Tratar a autocorrelação espacial.** Pixels vizinhos não são independentes.
   Validar por blocos (por bairro ou sub-bacia) evita superestimar o acerto.
5. **Registrar as limitações** de cada fonte: cotas de 2011–2012 refletem a
   cidade daquela época; manchas de satélite falham sob vegetação densa e em áreas
   urbanas (sombra de radar).

## O que isso responderia

- Se os limiares herdados de POA servem para Blumenau ou precisam ser ajustados.
- Se as manchas planas a leste e a nordeste (ver [README](README.md)) coincidem
  com áreas que de fato alagam ou são efeito do preenchimento de depressões.
- Quanto o HAND sozinho explica, o que justifica (ou não) seu peso no motor de
  risco ([modelagem de risco](../../../docs/modelagem-de-risco.md)).

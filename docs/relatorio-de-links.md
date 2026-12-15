# Relatório de links externos e acesso a materiais (2026-12)

O relatório anterior encontrou 64 links externos e **não testou nenhum**. Nesta
etapa, todos foram testados, assim como os links que ficam dentro do notebook da
Fase 6 (Google Docs), que o verificador não varria.

## Como foi testado

```bash
python scripts/verificar_portfolio.py --externos --relatorio-links links.json
```

- Requisição `HEAD`. Se o site recusar (403, 405, 429 ou 501), uma nova
  tentativa é feita com `GET`. A versão anterior do verificador **contava 403,
  405 e 429 como sucesso**, o que escondia links bloqueados. Isso foi corrigido.
- Redirecionamento para uma página de login (`accounts.google.com` e similares)
  é classificado como **exige login**.
- Cliente genérico (`portfolio-link-check/1.1`), sem cookies e sem conta. O
  teste mostra o que **uma pessoa qualquer** consegue abrir.
- Um teste automático não confirma o **conteúdo**, só a resposta do servidor.

## Resultado (2026-12-15, depois das correções)

| Categoria | Qtde | Significado |
|---|---:|---|
| ok | 43 | Respondeu 2xx no próprio endereço |
| redirecionado | 18 | Respondeu 2xx depois de redirecionar (DOIs, Baidu, CDN do Hugging Face, etc.) |
| bloqueado para robôs | 6 | 403 até com GET. O site recusa clientes automáticos; **não verificado**, abrir no navegador |
| não encontrado | 2 | 404. Ambos ficam no README **original** da PoC (ver abaixo) |
| erro HTTP | 1 | `metadados.snirh.gov.br/` responde 400 para a raiz. **Não verificado** |
| **Total** | **70** | Os 64 do relatório anterior, mais os acrescentados nesta etapa. Reverificação final em 2026-12-15: 68 → 70, porque os novos documentos acrescentaram 2 links, ambos ok |

### Links quebrados e o que foi feito

| Link | Onde | Situação | Ação |
|---|---|---|---|
| `doi.org/10.1029/2011WR011275` | README original da PoC (referência ao HAND) | O DOI **não existe** (Crossref: 404) | O correto é `10.1016/j.jhydrol.2011.03.051`. **Nota** acrescentada ao bloco de revisão do README; o texto original foi preservado |
| `whiteboxgeo.com/manual/wbt_book/…/hydrological_analysis.html` | README original da PoC e `docs/referencias.md` | O manual saiu do site da empresa | Em `referencias.md`, trocado pelo endereço oficial atual, `jblindsay.github.io/wbt_book/…` (200; a página documenta `ElevationAboveStream`). README da PoC preservado |
| `embarcados.com.br/lora-introducao/` | `docs/referencias.md` | 404 | Trocado pelo artigo introdutório equivalente do mesmo site ("Conheça a tecnologia LoRa e o protocolo LoRaWAN"). É **outro texto**, e isso ficou registrado na referência |
| `doi.org/10.1016/0034-4257(79` | `docs/referencias.md` | Link truncado: os parênteses do DOI quebravam o Markdown | Parênteses codificados (`%28`/`%29`); agora resolve |

### Bloqueados para robôs (verificar manualmente)

`appliedsciences.nasa.gov` (ARSET), `doi.org/10.1080/01431169608948714`
(Taylor & Francis), `cloudflare.com/learning/…`, `ibge.gov.br/…/malhas-territoriais`
e dois artigos em `sciencedirect.com`. São páginas institucionais conhecidas;
o 403 é política anti-robô, não indício de link quebrado. Os DOIs dos dois
artigos do ScienceDirect resolvem (categoria "redirecionado").

## Materiais em nuvem: quem consegue abrir

| Material | Dono | Teste anônimo | Observação |
|---|---|---|---|
| 2 documentos Google Docs citados no notebook da Fase 6 | Responsável pelo portfólio | **Abrem sem login** (200 em `/edit`) | **Decisão pendente**: são documentos pessoais. Se não devem ser públicos, restringir o compartilhamento no Google Drive. **Nenhuma permissão foi alterada** |
| 5 arquivos no Google Drive (dataset e pesos do U-RNN) | Autores do U-RNN (upstream) | Abrem sem login | Links oficiais de download dos autores |
| 6 pastas no Baidu Pan | Autores do U-RNN | Respondem 200 (página de compartilhamento) | O download exige conta Baidu e, em alguns casos, a senha `urnn`, publicada pelos autores |
| Demonstração do MVP (Vercel) | Equipe do MVP | **200** | Ver [demo-publicada.md](../continuidade-do-projeto/demo-publicada.md). Só a resposta foi conferida; o conteúdo não foi auditado |
| Repositório da PoC no GitHub (`NyrxScar/…-PoC-`) | Responsável | 200 (público) | — |

## Caminhos locais e links pessoais (versionados)

| Ocorrência | Onde | Situação |
|---|---|---|
| `/home/<colega>/` | `mvp-floodguard/docs/auditoria-demo-f6-2.md` (documento da equipe) | Pendente: revisar com a equipe (documento preservado) |
| `/home/<usuária>/` nos `config.json` dos experimentos U-RNN | Gerado pelo harness desta etapa | **Corrigido**: o harness passou a gravar caminhos relativos |
| Caminhos `C:\…` com nome de terceiro | Notebook de teste da Fase 6 e README da PoC | Já redigidos na etapa anterior (originais em `_privado-local/`) |

## Fontes de dados: origem, licença e condições de uso

| Fonte | Situação da licença em 2026-12 |
|---|---|
| Copernicus DEM GLO-30 | **Confirmada**: licença Copernicus gratuita, com redistribuição permitida e citação de origem obrigatória; derivados devem trazer o aviso de produção "Copernicus WorldDEM-30 © DLR e.V." ([licença](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf)) |
| ANADEM v1.0 (ANA/UFRGS) | **Não confirmada.** Os registros consultados no SNIRH não trazem campo de licença. É derivado do Copernicus GLO-30 ([UFRGS/HGE](https://www.ufrgs.br/hge/anadem-modelo-digital-de-terreno-mdt/)) |
| Ottobacias (ANA/SNIRH) | **Não confirmada** (dados públicos; termos de reuso não localizados) |
| Malha municipal IBGE 2023 | CC BY 4.0 (confirmado na etapa anterior) |
| UrbanFlood24 Lite e pesos do U-RNN | **Sem licença declarada** (figshare); não redistribuídos |
| Cotas de enchente de Blumenau (Defesa Civil/AlertaBlu) | Não encontradas como dado aberto. Ver [plano de validação](../fases/06-suscetibilidade-hand/experimentos/validacao-com-cheias-historicas.md) |

O inventário completo está em [dados-e-licencas.md](dados-e-licencas.md).

## Limitações

- Os resultados valem para a data do teste; links mudam.
- "OK" significa que o servidor respondeu, não que o conteúdo é o esperado.
- A CI não testa links externos (é instável e depende da rede). Repita o comando
  acima antes de publicar.

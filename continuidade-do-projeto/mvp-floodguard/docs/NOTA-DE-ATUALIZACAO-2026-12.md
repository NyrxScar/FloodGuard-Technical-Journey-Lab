# Nota de atualização (2026-12): portfólio, não equipe

Esta nota foi acrescentada na organização do portfólio (e ampliada na etapa de aprimoramento de 2026-12). Até 2026-12-15, **nenhum documento da
equipe nesta pasta foi alterado** (a exceção de 2026-12-16, um caminho pessoal redigido, está na seção abaixo). Ela registra as diferenças entre o que os
documentos dizem e o que foi verificado por execução em 2026-12-15.

| Documento | Afirmação | Verificado | Evidência |
|---|---|---|---|
| `resumo-executivo-floodguard.md` e `relatorio-geral-floodguard.md` (67 testes); `plano-desenvolvimento-senai-floodguard.md` (65 testes) | Contagem total de testes | **85** testes de backend + **50** de frontend | [pytest](../../evidencias/pytest-backend-2026-12-15.txt), [vitest](../../evidencias/vitest-e-build-frontend-2026-12-15.txt) |
| `resumo-executivo-floodguard.md`, `relatorio-geral-floodguard.md` | 8 telas | **11 rotas + 404**. `/sos`, `/operacao` e `/acesso` (fase "F11") não estão documentadas | `apps/web/src` |
| `autoria-licenca.md`, `resumo-executivo-floodguard.md`, `relatorio-geral-floodguard.md`, `plano-desenvolvimento-senai-floodguard.md` | A equipe é formada por João Benvenutti, Nyrx Oliveira e Pedro Zanette (Pedro Silva não aparece em nenhum dos quatro) | A responsável pelo portfólio informa que **Pedro Silva** também integrou a equipe | [autoria-e-creditos.md](../../../docs/autoria-e-creditos.md#3-continuidade-do-projeto-mvp-floodguard-coletivo) |
| `plano-desenvolvimento-senai-floodguard.md` (seção 7.1) | Participação de Nyrx descrita como "participação no acordo de consolidação" | A responsável informa que Nyrx **idealizou e liderou** a iniciativa, mobilizou e articulou a equipe e conduziu a proposta ao programa de incubação do Inova SENAI, que chegou à etapa final | Idem |
| `autoria-licenca.md` | O repositório da PoC de Nyrx "não tem código" | O código está na branch `Min_Poc`, hoje em `entrega-final/poc-individual/` | [entrega-final](../../../entrega-final/README.md) |
| `autoria-licenca.md`, `arvore-arquivos-floodguard.md` | Links para `README.md` raiz | Esse README não estava no acervo. Um README de navegação foi criado e identificado como do portfólio | [README](../README.md) |
| Vários | Links para READMEs e arquivos de outros repositórios da equipe | Fora do acervo. Os links ficam quebrados nesta cópia | — |

Cabe à equipe atualizar os próprios documentos, se quiser.

## Correções no MVP (2026-12-16, a pedido da responsável)

| O que estava quebrado | Correção | Verificação |
|---|---|---|
| **Mapa base:** o CARTO `dark_all` passou a exigir chave de API e devolvia a imagem "API KEY REQUIRED" em `/mapa` e nos minimapas (também na demo publicada) | Novo componente `apps/web/src/components/DarkBasemap.tsx`, compartilhado, com o Esri World Dark Gray (base + camada de nomes), sem chave; classe `.basemap-dark` em `index.css` para escurecer; `maxNativeZoom` 16 | Captura do build de produção (`vite preview`) com o mapa, os nomes das cidades e a atribuição da Esri; 50/50 testes do frontend |
| **Build:** bundle único de 518 kB (aviso do Vite acima de 500 kB) | `vite.config.ts`: bibliotecas separadas em `vendor-react`, `vendor-mapa` e `vendor` | Sem aviso; o maior arquivo tem 217 kB |
| **Licença:** inexistente | `LICENSE` MIT, com titularidade da equipe (definida pela responsável) | — |
| **Links para `README.md#f6…` e `#f7…`** (seções de um README original ausente) | Seções "F6" e "F7" recriadas no `README.md` desta pasta, a partir das descrições da própria equipe | Verificador: 0 âncoras quebradas no MVP |
| **Caminho pessoal** (pasta local de um integrante, com o nome de usuário) em `auditoria-demo-f6-2.md` | Substituído por `<pasta-local-do-autor>`; original guardado fora do Git (`_privado-local/`) | Verificador: 0 avisos de privacidade no MVP |

Pendente para a equipe: a **demo publicada na Vercel** só recebe a correção do mapa quando for
reconstruída a partir deste código. Os termos de uso dos tiles da Esri para uso público/comercial
também devem ser conferidos.


## Motor de risco v2 (2026-12-16, a pedido da responsável)

- A soma ponderada (v1) foi trocada por um **gatilho de perigo** (o pior entre chuva e nível decide a classe) com
  **modulação pelo HAND** de no máximo um nível. HAND alto num dia seco deixou de gerar `atencao`; um evento extremo
  em terreno alto passou a ser `critico`.
- O nível do rio agora segue as **cotas oficiais do AlertaBlu** (3 / 6 / 8 m); antes, 3,0 m já saturava em crítico.
- A v1 continua disponível para comparação. Detalhes e limitações em [motor-de-risco.md](motor-de-risco.md).
- Testes: `services/api/tests/test_risk_engine_v2.py`. Os testes anteriores continuam passando (106 no total).

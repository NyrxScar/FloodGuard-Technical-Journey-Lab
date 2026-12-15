# Nota de atualização (2026-12): portfólio, não equipe

Esta nota foi acrescentada na organização do portfólio (e ampliada na etapa de aprimoramento de 2026-12). **Nenhum documento da
equipe nesta pasta foi alterado.** Ela registra as diferenças entre o que os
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

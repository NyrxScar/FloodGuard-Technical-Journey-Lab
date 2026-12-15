# Como contribuir

Este repositório é um **portfólio com valor de evidência**. Contribuições são
bem-vindas, desde que preservem a rastreabilidade e a honestidade dos
registros.

## Regras

1. **Não altere entregas originais.** PDFs, notebooks e READMEs entregues ficam
   como estão. Correções entram como **nota** no topo, em documento à parte (ver
   [revisão técnica](docs/revisao-tecnica.md)) ou como novo arquivo datado em `evidencias/`.
2. **Não altere resultados nem métricas** para melhorar a apresentação. Uma
   reexecução com resultado diferente é registrada **ao lado** do original.
3. **Marque o status com precisão:** Proposto, Estudado, Iniciado, Executado,
   Implementado, Testado ou Validado ([legenda](README.md#legenda-de-status)).
   Ler o código não é executar.
4. **Autoria:** o MVP é coletivo; o código U-RNN é de terceiros. Atualize
   [autoria-e-creditos.md](docs/autoria-e-creditos.md) quando acrescentar material.
5. **Dados:** não versione rasters, datasets, checkpoints nem arquivos com mais de
   25 MB. Documente fonte, licença e procedimento de obtenção em
   [dados-e-licencas.md](docs/dados-e-licencas.md).
6. **Privacidade:** nada de CPF, e-mails pessoais, caminhos de usuário ou material
   dos orientadores (`material-orientadores/` é ignorado pelo Git).
7. **Movimentações:** registre origem → destino em
   [historico-de-organizacao.md](docs/historico-de-organizacao.md).

## Antes de abrir um pull request

```bash
python scripts/verificar_portfolio.py          # estrutura, links, tamanho, privacidade

cd entrega-final/poc-individual
pip install -r requirements-testes.txt && python -m pytest -q tests

cd ../../materiais-educacionais/exemplos
pip install numpy pytest && python -m pytest -q
```

Se mexer no MVP (com acordo da equipe):

```bash
cd continuidade-do-projeto/mvp-floodguard/services/api && pip install -r requirements-dev.txt && python -m pytest -q
cd ../../apps/web && npm ci && npx vitest run && npm run build
```

O CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) executa essas mesmas verificações.

## Estilo

- Documentação em português do Brasil, com termos técnicos em inglês quando consagrados (*nowcasting*, *payload*).
- Diagramas em Mermaid, dentro do Markdown.
- Datas no formato AAAA-MM-DD nos nomes de arquivos de evidência.

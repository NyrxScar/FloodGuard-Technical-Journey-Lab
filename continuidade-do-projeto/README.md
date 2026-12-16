# Continuidade do projeto: MVP FloodGuard e incubação

> Esta pasta reúne o trabalho **posterior à bolsa e coletivo**. A entrega oficial
> da bolsa é a [PoC individual](../entrega-final/README.md).

## Da PoC ao MVP

Depois da entrega da PoC, Nyrx **idealizou e liderou a continuidade do
projeto**. Ela mobilizou as pessoas e articulou uma equipe com **Pedro Zanette**,
**Pedro Silva** e **João Benvenutti** para consolidar os trabalhos individuais em
um produto único, o **FloodGuard / Nelumbo**, e conduziu a proposta ao programa
de incubação do **Inova SENAI**, onde o projeto **chegou à etapa final**. O
desenvolvimento do MVP é **coletivo**.

O MVP **não é uma evolução direta do código da PoC**. Ele consolida componentes
de vários repositórios da equipe, e a origem de cada um está documentada pela
própria equipe. Da PoC, o MVP herda os conceitos (HAND como camada de
suscetibilidade, 4 níveis de classificação, justificativa explicável) e a visão
de produto "Nelumbo" apresentada à banca. Ver [arquitetura-geral, seção 5](../docs/arquitetura-geral.md#5-relação-poc--mvp).

## Conteúdo

| Item | Descrição |
|---|---|
| [`mvp-floodguard/`](mvp-floodguard/README.md) | Cópia do monorepo (API FastAPI, web React, PostGIS, pipeline geo), **preservada como recebida**, mais um README de navegação e uma nota de atualização |
| [`evidencias/`](evidencias/) | Testes e smoke test executados em 2026-12-15 |
| [`demo-publicada.md`](demo-publicada.md) | Endereço da demonstração publicada (Vercel) e situação da verificação de acesso. Convertido de `link-demo-vercel.txt` em 2026-12 |

## Situação verificada (2026-12-15)

| Componente | Situação |
|---|---|
| Backend: 106 testes (2026-12-16, motor v2; eram 85 em 2026-12-15) | **Aprovado** |
| Frontend: 50 testes e build | **Aprovado** (aviso de tamanho de bundle) |
| API com servidor real | **Aprovado com ressalvas** (sem banco, rotas PostGIS respondem 503 por design) |
| PostGIS e migrations | **Bloqueado por dependência externa** (Docker) |
| Hardware, rádio, U-RNN, autenticação | **Não implementado** |
| Validação com a Defesa Civil e em campo | **Não realizada** |

Detalhes em [relatorio-de-testes.md](../docs/relatorio-de-testes.md).

## Programa de incubação Inova SENAI

| | |
|---|---|
| Participação | Candidatura conduzida por Nyrx, com a equipe do MVP |
| Resultado | **Chegou à etapa final** (informado pela responsável pelo portfólio) |
| Material no acervo | Nenhum (pitch, parecer ou certificado não foram enviados). Por isso **não há pasta dedicada** |

O [checklist de apresentação](mvp-floodguard/docs/checklist-apresentacao-floodguard.md)
e o [plano de desenvolvimento](mvp-floodguard/docs/plano-desenvolvimento-senai-floodguard.md)
da equipe são os documentos de produto mais próximos desse contexto, mas não
mencionam o programa explicitamente.

## Autoria

Trabalho coletivo. Ver [autoria-e-creditos.md](../docs/autoria-e-creditos.md#3-continuidade-do-projeto-mvp-floodguard-coletivo),
que também registra as divergências entre as fontes. O MVP está sob a **licença MIT**,
com titularidade da equipe ([LICENSE](mvp-floodguard/LICENSE)).

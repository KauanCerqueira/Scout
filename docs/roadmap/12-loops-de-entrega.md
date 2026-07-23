# Loops de entrega — Projeto Scout

Status geral: **Em andamento**

Este é o roteiro de execução. Os roadmaps numerados por área continuam sendo
a fonte de tarefas detalhadas. Cada loop entrega uma capacidade utilizável e
testada antes do próximo.

## Loop 1 — Fundação local

Status: **Concluído**

Objetivo: ter dados, safety, API e painel mínimos rodando em Windows local,
com Redis no WSL.

Roadmaps: [01](01-camada-de-dados.md), [03](03-safety.md),
[07](07-api.md), [08](08-painel-web.md).

Saída: criar e visualizar perfil rascunho; alterar kill switch e teto; log e
fila manual disponíveis no painel.

Validação operacional em 2026-07-22: Redis 7 no WSL respondeu pela API Python
em `localhost:6379`; um job real foi enfileirado e consumido por um worker RQ,
terminando em `FINISHED`.

## Loop 2 — Onboarding e ativação de perfil

Status: **Em andamento — credenciais DeepSeek/Tavily e currículos reais pendentes**

Objetivo: criar e ativar perfis reais por currículo, sem inventar dados.

Roadmap: [11-onboarding-ia.md](11-onboarding-ia.md).

Saída: upload DOCX/PDF, extração, perguntas, pesquisa salarial com fontes,
rascunho retomável e confirmação de um perfil ativo.

## Loop 3 — Avaliação e materiais

Status: **Concluído**

Objetivo: decidir o fit de uma vaga e preparar material seguro.

Roadmaps: [02](02-fit-scoring.md), [05](05-generator.md).

Saída: vaga de teste recebe score, decisão e currículo/respostas ATS-safe
sem dados fora do perfil confirmado.

## Loop 4 — Discovery diário

Status: **Em validação — HTML real das fontes pendente**

Objetivo: encontrar, deduplicar e avaliar vagas diariamente para perfis
ativos nas seis fontes do MVP.

Roadmap: [04-discovery.md](04-discovery.md).

Saída: cada conector produz vagas por perfil com fixtures e retry testados.

## Loop 5 — Submission controlado

Status: **Bloqueado por contas, credenciais e formulários reais**

Objetivo: enviar candidaturas apenas quando o perfil autorizou automação e a
conta da plataforma está configurada.

Roadmap: [06-submission.md](06-submission.md).

Saída: envio auditável, teto diário, kill switch e intervenção humana segura
para MFA/CAPTCHA.

## Loop 6 — Validação multi-fonte

Status: **Bloqueado por contas e validação real**

Objetivo: estabilizar os seis conectores sem fazer uma fonte bloquear outra.

Roadmap: [10-expansao-multi-fonte.md](10-expansao-multi-fonte.md).

Saída: fontes configuradas validadas com conta real; fontes sem conta seguem
para revisão manual; falhas de parsing são isoladas e alertadas.

## Loop 7 — Telegram posterior ao MVP

Status: **Posterior ao MVP**

Objetivo: adicionar alertas e digest ao Telegram quando token e `chat_id`
estiverem disponíveis.

Roadmap: [09-bot-telegram.md](09-bot-telegram.md).

## Loop 8 — Base SaaS low ticket

Status: **Não iniciado**

Objetivo: preparar o Scout para sair do modo local e virar produto hospedado,
com autenticação, isolamento por conta e base comercial simples.

Roadmap: [12-saas-low-ticket.md](12-saas-low-ticket.md).

Saída: ADR de transição aprovado; modelo de conta definido; plano técnico de
auth, PostgreSQL, billing, credenciais seguras e observabilidade fechado.

## Loop 9 — Implementação SaaS inicial

Status: **Não iniciado**

Objetivo: executar a primeira versão do Scout SaaS low ticket sem expor dados
entre contas e sem perder os guardrails do produto.

Roadmaps: [12-saas-low-ticket.md](12-saas-low-ticket.md), [07](07-api.md),
[08](08-painel-web.md), [01](01-camada-de-dados.md).

Saída: login funcional, painel protegido, PostgreSQL ativo, isolamento por
conta validado, billing inicial configurado e trilha operacional mínima em pé.

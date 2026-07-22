# Revisão final parcial — 2026-07-22

## Evidências aprovadas

- `python -m pytest -q`: 37 testes aprovados.
- `python -m alembic check`: nenhum drift de schema.
- Migração de banco vazio: revisões 0001 até 0005 aplicadas.
- `npm.cmd run build`: painel compilado e TypeScript validado.
- Chromium do Playwright instalado localmente.
- Redis 7 instalado na distro WSL `ScoutUbuntu`, acessível pelo backend em
  `localhost:6379`.
- Job de prova enfileirado e consumido por RQ com estado final `FINISHED`.
- Painel validado em navegador local na porta `3001`, sem erros ou avisos de
  console; build Next.js e TypeScript aprovados após a revisão do onboarding.
- Pesquisa salarial simulada aceita somente duas fontes independentes com
  citações permitidas e rejeita páginas duplicadas do mesmo domínio.
- Duas conexões SQLite concorrendo pelo último slot diário produziram uma
  reserva, uma revisão manual e um único `SubmissionAttempt`.

## Guardrails verificados

- LinkedIn é aceito somente como vaga colada manualmente e não entra em
  submission.
- Gap confirmado interrompe scoring antes do score automático.
- Currículo usa uma versão confirmada do perfil e possui hash imutável.
- Submission reserva teto em transação, usa lease, não repete resultado
  ambíguo e isola perfil/plataforma.
- O segundo desafio MFA/CAPTCHA bloqueia somente o perfil/plataforma do dia.
- `account_configured` só pode ser alterado pelo endpoint que grava no keyring.

## Bloqueios externos

- Faltam contas e credenciais dos seis portais para testar formulários reais.
- Faltam HTMLs reais autorizados para estabilizar os seletores de discovery.
- Faltam chaves DeepSeek/Tavily e currículos DOCX/PDF reais para validar o
  onboarding externo e a pesquisa salarial.
- Telegram continua posterior ao MVP e depende de token e `chat_id`.

O MVP não está validado ponta a ponta enquanto esses bloqueios permanecerem.

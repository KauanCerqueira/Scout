# Revisão final parcial — 2026-07-22

## Evidências aprovadas

- `python -m pytest -q`: 73 testes aprovados na suíte integral final.
- `python -m alembic check`: nenhum drift de schema.
- Migração de banco vazio: revisões 0001 até 0007 aplicadas; cada revisão
  anterior sobe até `head`, e candidatura legada recebe avaliação/plataforma
  por backfill sem perda.
- A migração de snapshots consolida duplicatas legadas, remapeia referências
  operacionais e preserva o ID histórico da auditoria por alias persistente.
- `npm.cmd run build`: painel compilado e TypeScript validado.
- Chromium do Playwright instalado localmente.
- Redis 7 instalado na distro WSL `ScoutUbuntu`, acessível pelo backend em
  `localhost:6379`.
- Job de prova enfileirado e consumido por RQ com estado final `FINISHED`.
- Painel validado em navegador local na porta `3001`, sem erros ou avisos de
  console; build Next.js e TypeScript aprovados após a revisão do onboarding.
- Painel passou a filtrar auditoria por período/plataforma e editar o
  perfil-base criando uma nova versão; histórico isolado possui teste de API.
- Wizard abandonado pode ser localizado por perfil e retomado sem reter o
  arquivo bruto ou texto integral do currículo.
- As seis fontes passaram pelo contrato local de parsing, deduplicação,
  scoring, isolamento de configuração e saúde fail-closed.
- Pesquisa salarial simulada aceita somente duas fontes independentes com
  citações permitidas, rejeita páginas duplicadas do mesmo domínio e rejeita
  limites numéricos ausentes no conteúdo citado. Subdomínios do mesmo domínio
  registrável contam como uma fonte; ambas as fontes precisam sustentar um
  limite em trecho de contexto salarial preservado para revisão.
- Discovery repetido com o mesmo perfil/versão/vaga/hash reutiliza a avaliação
  e não duplica fila manual nem auditoria; conteúdo alterado atualiza a vaga e
  cria novo snapshot de avaliação.
- Duas sessões SQLite concorrentes para o mesmo snapshot produzem uma única
  avaliação e auditoria. Material de avaliação antiga é bloqueado quando o
  conteúdo atual da vaga diverge do hash avaliado.
- Duas conexões SQLite concorrendo pelo último slot diário produziram uma
  reserva, uma revisão manual e um único `SubmissionAttempt`.
- O arquivo de concorrência passou 50 execuções consecutivas sem falhas após
  configurar WAL uma única vez; workers duplicados produziram uma chamada
  externa, uma tentativa e um log de sucesso.
- O pacote foi instalado em modo editável e o bootstrap documentado inicia
  Redis, worker e cron; uma rodada imediata pode ser enfileirada via módulo
  Python sem depender do `PATH` de scripts do usuário.

## Guardrails verificados

- LinkedIn é aceito somente como vaga colada manualmente e não entra em
  submission.
- Gap confirmado interrompe scoring antes do score automático.
- Currículo usa uma versão confirmada do perfil e possui hash imutável.
- Submission reserva teto em transação, usa lease, não repete resultado
  ambíguo e isola perfil/plataforma.
- Claim de submission registra ownership; finalização duplicada, fora de
  `em_envio`, com lease vencido ou sobre `falha_ambigua` é recusada.
- O segundo desafio MFA/CAPTCHA bloqueia somente o perfil/plataforma do dia.
- `account_configured` só pode ser alterado pelo endpoint que grava no keyring.

## Bloqueios externos

- Faltam contas e credenciais dos seis portais para testar formulários reais.
- Falta integrar navegador visível e retomada segura da mesma sessão após o
  primeiro MFA/CAPTCHA.
- Faltam HTMLs reais autorizados para estabilizar os seletores de discovery.
- Faltam chaves DeepSeek/Tavily e currículos DOCX/PDF reais para validar o
  onboarding externo e a pesquisa salarial.
- Telegram continua posterior ao MVP e depende de token e `chat_id`.

O MVP não está validado ponta a ponta enquanto esses bloqueios permanecerem.

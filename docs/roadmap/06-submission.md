# Roadmap — Fase 6: Submission

Status: **Em andamento**

Contexto de domínio relevante: [docs/context/submission/context.md](../context/submission/context.md)

## Objetivo

Enviar candidaturas nas seis plataformas habilitadas, respeitando kill switch,
teto diário, modo do perfil e o protocolo humano para MFA/CAPTCHA.

## Tarefas

- [ ] Implementar um submitter Playwright por fonte: Gupy, Kenoby, InHire,
      Indeed, Catho e Vagas.com. Cada um usa credencial do keyring do perfil,
      preenche o formulário e envia a candidatura.
- [x] Checar kill switch e teto diário **do perfil da candidatura** antes de
      qualquer envio (via `core/safety.py`).
- [x] Validar a reserva do teto com duas sessões concorrentes em SQLite real
      (arquivo, WAL e `BEGIN IMMEDIATE`): no último slot, apenas uma candidatura
      recebe lease e `SubmissionAttempt`; a outra segue para revisão manual.
- [ ] Integrar navegador visível ao primeiro MFA/CAPTCHA; a contagem e o bloqueio
      do segundo desafio já estão implementados para
      perfil/plataforma/dia; no segundo, desabilitar automação e registrar
      revisão manual.
- [x] Registrar toda candidatura enviada em `LogAuditoria`.
- [ ] Validar cada fonte com uma vaga real somente após sua conta estar
      configurada; usar Playwright mockado/gravado em CI.

## Bloqueios e decisões pendentes

- Cada teste real depende de conta ativa e credencial salva no keyring para a
  combinação de perfil e plataforma.
- A reserva transacional, os estados ambíguos e a política de retry estão no
  [ADR 0007](../adr/0007-submission-idempotente.md).
- Dois workers podem observar o mesmo lease ativo antes de `mark_submitting`;
  a transação impede dois efeitos externos, mas o perdedor recebe conflito
  `409`. Transformar esse conflito seguro em no-op explícito é melhoria local
  pendente, sem autorização para repetir submission.

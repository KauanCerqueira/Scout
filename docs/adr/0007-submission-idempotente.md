# ADR 0007 — Submission idempotente e estados ambíguos

Status: Aceito

## Contexto

Redis/RQ pode entregar o mesmo trabalho mais de uma vez e uma queda após o
clique de envio pode deixar impossível saber se a plataforma recebeu a
candidatura. Repetir automaticamente pode enviar duas vezes.

## Decisão

SQLite mantém uma candidatura única por perfil e vaga. Antes de abrir o
navegador, o worker obtém uma reserva transacional de 15 minutos, que também
reserva uma vaga no teto diário. Antes do clique, revalida kill switch,
plataforma e lease. Após entrar em `em_envio`, resultados sem confirmação
inequívoca ficam em `falha_ambigua`, sem retry automático, e seguem para
revisão manual.

Retries automáticos são limitados a três e somente para falhas comprovadamente
anteriores ao efeito externo. CAPTCHA/MFA nunca é resolvido pelo sistema: o
primeiro desafio usa navegador visível; o segundo da mesma combinação
perfil/plataforma/dia desabilita a automação correspondente.

## Consequências

- O sistema oferece idempotência local, mas não promete exactly-once no site.
- RQ transporta apenas o `application_id`; credenciais e currículo não entram
  na fila.
- Testes reais continuam condicionados a contas e credenciais externas.

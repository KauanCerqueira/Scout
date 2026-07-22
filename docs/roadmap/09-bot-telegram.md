# Roadmap — Fase 9: Bot Telegram

Status: **Posterior ao MVP**

Contexto de domínio relevante: [docs/context/bot/context.md](../context/bot/context.md)

## Objetivo

Alertas de erro de crawler e digest diário de candidaturas enviadas, entregues
via Telegram, complementando a visão do painel web.

## Tarefas

- [ ] Usuário cria o bot via BotFather e gera o token (fora do sistema, ver
      bloqueio abaixo).
- [ ] Implementar envio de mensagem simples (alerta de crawler
      desativado/erro).
- [ ] Implementar envio do digest diário (consulta ao endpoint de digest da
      API).
- [ ] Configurar o `chat_id` de destino (conversa pessoal do usuário com o
      bot).
- [ ] Testes: mock da API do Telegram, sem enviar mensagens reais em CI.

## Pré-requisitos externos

- Exige que o usuário gere o token no BotFather e informe o `chat_id`. Isso
  não bloqueia API, painel, discovery ou submission do MVP.

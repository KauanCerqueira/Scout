# Contexto — Bot Telegram

## Propósito

Canal complementar ao painel web para alertas (crawler desativado por falha
repetida) e o digest diário de candidaturas enviadas automaticamente.

Este componente é posterior ao MVP. Painel e log de auditoria são os canais
operacionais iniciais.

## Escopo

- Envio de alerta pontual quando uma fonte de discovery é desativada
  automaticamente (ver [docs/context/safety/context.md](../safety/context.md)).
- Envio do digest diário (resumo do que foi enviado automaticamente no dia).
- Sem comandos interativos previstos por enquanto — é um canal de saída, não
  de controle (o controle fica no painel/CLI).

## Pré-requisito externo

O usuário precisa gerar um token no BotFather e informar o `chat_id` de
destino. Ver [roadmap/09-bot-telegram.md](../../roadmap/09-bot-telegram.md).

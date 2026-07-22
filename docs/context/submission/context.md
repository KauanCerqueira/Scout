# Contexto — Submission

## Propósito

Enviar a candidatura automaticamente nas plataformas habilitadas, para toda
vaga que passou no fit-score e não tem gap de fabricação — sempre em nome de
um perfil específico, com as credenciais e os controles de segurança
**daquele perfil** (ver
[docs/context/profile/context.md](../profile/context.md) e
[docs/context/safety/context.md](../safety/context.md)).

## Regra dura sobre CAPTCHA e MFA

O Scout nunca tenta contornar CAPTCHA, MFA ou outra verificação de bot. No
primeiro desafio do dia para uma combinação de perfil e plataforma, ele mostra
o navegador para a pessoa resolver e retoma a sessão. Se surgir um segundo
desafio nessa combinação no mesmo dia, desabilita a automação da plataforma
para o perfil e registra a candidatura para revisão manual.

## Checagens obrigatórias antes de qualquer envio

1. Kill switch **daquele perfil** não está ativo.
2. Teto diário **daquele perfil** no dia corrente não foi atingido.
3. Plataforma está habilitada em `ConfigSistema` **para aquele perfil**
   (conta daquele perfil naquela plataforma já existe e está configurada
   no keyring).

Se qualquer checagem falhar, a candidatura não é enviada e o motivo é
registrado (`kill_switch_ativo`, `teto_diario_atingido`,
`plataforma_desabilitada` ou `conta_nao_configurada`).

## Fora de escopo

Nenhuma automação de submission para LinkedIn — ver
[docs/context/discovery/context.md](../discovery/context.md).

## Notas por plataforma (preencher conforme implementado)

### Gupy / Kenoby / InHire / Indeed / Catho / Vagas.com
- Cada submitter usa Playwright, credencial isolada no keyring e o mesmo
  protocolo de controles de segurança. Particularidades de formulário e
  anti-bot serão documentadas por plataforma durante a implementação.

## Pontos em aberto

- Contas e credenciais de cada perfil/plataforma continuam sendo pré-requisito
  externo. Sem conta configurada, a vaga elegível entra em revisão manual.
- A candidatura usa reserva transacional de teto e lease de 15 minutos. Um
  resultado ambíguo depois do possível clique nunca recebe retry automático;
  fica em `falha_ambigua` e segue para revisão manual, conforme o
  [ADR 0007](../../adr/0007-submission-idempotente.md).
- A disputa pelo último slot foi validada com duas conexões SQLite reais: uma
  única reserva e tentativa são persistidas. Se dois workers observarem a
  mesma reserva antes do pré-clique, somente o adquirente pode mudar para
  `em_envio`; o outro encerra como no-op antes de qualquer chamada externa.
- A finalização exige estado `em_envio`, token correspondente e lease válido.
  Estados terminais invalidam o lease; `falha_ambigua` não pode voltar para
  envio automático. A retomada humana do primeiro desafio ainda depende de
  uma operação específica integrada à mesma sessão visível do navegador.

# Contexto — Safety (rede de segurança)

## Propósito

Camada transversal que impede o sistema de agir automaticamente além do que
foi autorizado. Consultada por scoring e submission antes de qualquer ação
automática. Controles de candidatura são isolados por perfil — ver
[docs/context/profile/context.md](../profile/context.md) para o contexto de
multi-perfil.

## Componentes

- **Log de auditoria** (`LogAuditoria`): toda candidatura enviada
  automaticamente registra perfil_id, vaga, score, versão do currículo usado,
  timestamp. Append-only — nunca editado ou apagado.
- **Teto diário**: valor configurável **por perfil** (padrão inicial: 10) de
  candidaturas automáticas enviadas por dia. Contado a partir do
  `LogAuditoria` do dia corrente, filtrado por `perfil_id`. Ao atingir o teto
  daquele perfil, o restante do lote do dia (daquele perfil) vai para
  `FilaRevisaoManual` com motivo `teto_diario_atingido`. Um perfil atingir o
  teto não afeta os demais perfis.
- **Kill switch**: flag em `ConfigSistema`, **uma por perfil_id** (não
  global). Quando ativo para um perfil, nenhuma candidatura automática
  daquele perfil é enviada, independente de score ou teto. Checado por
  `submission` antes de cada envio, sempre no escopo do perfil da
  candidatura.
- **Fila de revisão manual** (`FilaRevisaoManual`): destino de toda vaga que
  não pode ser processada automaticamente para um dado perfil. Motivos
  possíveis: `captcha_repetido`, `gap_fabricacao`,
  `score_baixo_mas_relevante`, `teto_diario_atingido`,
  `plataforma_desabilitada` e `conta_nao_configurada`. Sempre associada a um
  `perfil_id`.
- **Digest diário**: resumo do que foi enviado automaticamente no dia, **por
  perfil** (ou agregado com quebra por perfil), entregue via painel web e
  bot Telegram.

## Resiliência de crawler

Quando um crawler falha (ex: site mudou o HTML):
1. Retry com backoff (ex: 3 tentativas).
2. Se continuar falhando, marca a fonte como `inativa` em `ConfigSistema`.
   Como a fonte (ex: Gupy) é a mesma plataforma para todos os perfis, uma
   falha de parsing detectada processando o perfil A também deve marcar a
   fonte como inativa para os demais perfis — é uma falha da fonte, não do
   perfil.
3. Dispara alerta (painel + Telegram).
4. Próximas execuções pulam essa fonte até reativação manual pelo usuário.

Esse estado de saúde é global por plataforma. Não altera kill switch, teto ou
automação de outro perfil; esses controles continuam isolados por perfil.

## Credenciais

Armazenadas via `keyring` do Windows (Credential Manager), **uma entrada por
combinação perfil + plataforma** (ex: um perfil "Dev" e um perfil
"Advogado" podem ter contas Gupy diferentes). A chave do keyring usa o formato
`scout:<perfil_id>:<plataforma>`, evitando colisões por nome. Nunca em texto puro em arquivo
de config ou log.

## Desafios de autenticação

Quando MFA, CAPTCHA ou outra verificação aparece durante login ou envio, o
Scout abre a sessão do Playwright em navegador visível e pausa o fluxo para a
pessoa resolver o primeiro desafio. O Scout nunca tenta resolvê-lo ou
contorná-lo. Se houver um segundo desafio para a mesma combinação de perfil e
plataforma no mesmo dia, a automação dessa plataforma é desabilitada para o
perfil e a candidatura vai para `FilaRevisaoManual` com motivo
`captcha_repetido`.

## Regras confirmadas

- Formato da chave no keyring: `scout_<perfil_slug>_<plataforma>`.
- A desativação por falha de parsing é compartilhada entre perfis, pois é uma
  falha da fonte. A desativação por desafio repetido é por perfil e plataforma.

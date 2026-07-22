# Roadmap — Fase 3: Camada de segurança (safety)

Status: **Concluído**

Contexto de domínio relevante: [docs/context/safety/context.md](../context/safety/context.md)

## Objetivo

Ter kill switch, teto diário, log de auditoria e fila de revisão manual
funcionando — **tudo escopado por `perfil_id`** — antes de qualquer worker de
submission existir. Nenhuma candidatura automática pode ser enviada sem essa
camada checada antes, no contexto do perfil correto.

## Tarefas

- [x] Implementar `core/safety.py`: `esta_pausado(perfil_id)`,
      `pausar(perfil_id)`, `retomar(perfil_id)`.
- [x] Implementar contagem do teto diário a partir de `LogAuditoria`,
      filtrado por `perfil_id` (candidaturas daquele perfil enviadas no dia
      corrente).
- [x] Implementar `FilaRevisaoManual`: inserir, listar pendentes por
      `perfil_id`, aprovar, rejeitar.
- [x] Implementar `LogAuditoria`: registro append-only pela camada de serviço
      (perfil_id, vaga,
      score, versão do currículo, timestamp).
- [x] Implementar geração do digest diário, com quebra por `perfil_id`.
- [x] Implementar desativação de fonte por falha de crawler como evento
      compartilhado entre perfis (não duplicado por perfil) — ver
      [docs/context/safety/context.md](../context/safety/context.md).
- [x] Implementar contagem diária de desafios MFA/CAPTCHA por perfil e
      plataforma: registrar o primeiro desafio e desabilitar a automação no
      segundo. A abertura/retomada da mesma sessão visível pertence ao Loop 5
      e continua pendente.
- [x] Testes: kill switch de um perfil não afeta outro perfil; teto diário
      de um perfil estourar não afeta o teto de outro; teto diário estoura
      corretamente e direciona o excedente para revisão manual com o motivo
      certo, no perfil certo.

## Bloqueios e decisões pendentes

- Nenhum bloqueio de decisão do usuário nesta fase — as regras já foram
  fechadas na spec técnica (incluindo o isolamento por perfil, ver
  [docs/adr/0004-multi-perfil.md](../adr/0004-multi-perfil.md)). Depende
  apenas da Fase 1 (modelos de dados) já ter `perfil_id` em todas as
  entidades relevantes.

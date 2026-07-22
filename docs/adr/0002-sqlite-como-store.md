# ADR 0002 — SQLite como store principal

Status: Aceito

## Contexto

O projeto precisa persistir perfil, vagas, avaliações, candidaturas, log de
auditoria e configuração de sistema. Volume esperado: dezenas a centenas de
vagas por semana, uso individual.

## Decisão

SQLite como banco único, sem servidor separado. Sem purge automático de
dados — retenção indefinida.

## Alternativas consideradas

- PostgreSQL: mais robusto para concorrência e queries complexas, mas exige
  rodar um servidor de banco à parte — desnecessário para uso individual
  local.

## Consequências

- Backup é trivial (copiar o arquivo `.db`).
- Sem suporte nativo a múltiplos escritores concorrentes agressivos — não é
  um problema neste volume, mas vale revisitar se o projeto crescer muito
  além do uso pessoal.

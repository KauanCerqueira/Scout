# Roadmap — Fase 1: Camada de dados

Status: **Concluído**

Contexto de domínio relevante: [docs/context/profile/context.md](../context/profile/context.md),
[docs/context/architecture/context.md](../context/architecture/context.md)

## Objetivo

Ter o schema SQLite completo, os modelos Pydantic/SQLModel, e o versionamento de
perfil funcionando, antes de qualquer worker depender disso.

## Tarefas

- [x] Definir `core/models.py` com: `Perfil` (campos estruturados + bloco
      `atributos` livre chave-valor), `Vaga` (compartilhada entre perfis,
      deduplicada por fonte+URL, **incluindo a faixa salarial informada na
      vaga quando a plataforma divulgar** — alimenta a pesquisa salarial da
      Fase 11), `Avaliacao`, `Candidatura`, `LogAuditoria`,
      `FilaRevisaoManual`, `ConfigSistema` — as últimas 5 com `perfil_id`.
      `Perfil` inclui estado (`rascunho`/`ativo`), modo de candidatura,
      threshold padrão 70 e teto diário padrão 10.
      (ver [docs/adr/0004-multi-perfil.md](../adr/0004-multi-perfil.md)).
- [x] Definir `core/db.py` (engine SQLite, sessão, migrações Alembic e
      configuração SQLite de integridade/contenção).
- [x] Implementar versionamento de `Perfil` (nova edição cria nova versão, não
      sobrescreve — histórico de mudanças preservado, por perfil).
- [x] Testes: criação, leitura, versionamento de perfil, constraints básicas,
      e isolamento entre perfis (dados de um perfil não vazam para outro).
- [x] Migrações 0001–0007 validadas em banco vazio, em cada revisão anterior
      e com candidatura legada preservada durante o backfill.

## Bloqueios e decisões pendentes

- Decisão resolvida: SQLModel + Alembic, registrada no
  [ADR 0006](../adr/0006-sqlmodel-alembic-camada-de-dados.md).
- A validação dos currículos reais de Kauan e Bianca pertence ao Loop 2 e
  permanece como pré-requisito externo do onboarding, não da camada de dados.
- Observação para a macrofase SaaS: SQLite cumpriu o papel do MVP local, mas a
  evolução para produto hospedado passa a ser tratada na
  [Fase 12](12-saas-low-ticket.md), com PostgreSQL e isolamento por conta como
  nova linha de trabalho.

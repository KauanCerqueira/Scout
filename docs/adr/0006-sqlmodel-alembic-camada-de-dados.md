# ADR 0006 — SQLModel e Alembic na camada de dados

Status: Aceito

## Contexto

A Fase 1 precisava escolher entre SQLModel e SQLAlchemy Core com Pydantic
separado. O projeto usa FastAPI e requer modelos persistidos e contratos HTTP
consistentes, com migrações seguras para SQLite.

## Decisão

Usar SQLModel sobre SQLAlchemy para os modelos de domínio e Alembic para
migrações de schema. `create_all` pode ser usado apenas em testes isolados;
ambientes locais persistentes evoluem por migrações Alembic.

## Consequências

- Modelos persistidos e contratos Pydantic compartilham tipos quando isso não
  expõe dados indevidos.
- Mudanças no schema exigem uma revisão Alembic versionada.
- SQLite mantém `foreign_keys`, WAL e `busy_timeout` habilitados nas conexões.

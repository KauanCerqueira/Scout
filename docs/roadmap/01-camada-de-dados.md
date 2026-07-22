# Roadmap — Fase 1: Camada de dados

Status: **Em andamento**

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
- [ ] Validar o wizard com os currículos de Kauan (dev) e Bianca Luna
      (jurídico), dados extraídos em
      [docs/context/profile/perfil-kauan.md](../context/profile/perfil-kauan.md)
      e
      [docs/context/profile/perfil-bianca.md](../context/profile/perfil-bianca.md).
      Falta coletar, para os dois, faixa salarial, modelo de trabalho e
      gaps conhecidos antes da confirmação do perfil.
- [x] Testes: criação, leitura, versionamento de perfil, constraints básicas,
      e isolamento entre perfis (dados de um perfil não vazam para outro).

## Bloqueios e decisões pendentes

- Decisão resolvida: SQLModel + Alembic, registrada no
  [ADR 0006](../adr/0006-sqlmodel-alembic-camada-de-dados.md).

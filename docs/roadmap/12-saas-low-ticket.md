# Roadmap — Fase 12: Transição para SaaS low ticket

Status: **Não iniciado**

Contexto de domínio relevante: [docs/context/architecture/context.md](../context/architecture/context.md),
[docs/context/panel/context.md](../context/panel/context.md),
[docs/context/profile/context.md](../context/profile/context.md)

## Objetivo

Transformar o Scout de ferramenta local multi-perfil sem login em produto SaaS
low ticket, hospedado, com autenticação, isolamento por conta, billing simples
e base operacional segura.

## Princípios desta fase

- Manter as regras duras do produto: nunca fabricar experiência, nunca
  automatizar LinkedIn, nunca contornar CAPTCHA/MFA.
- Preservar o conceito de perfil como unidade de busca/candidatura, mas
  introduzir uma entidade de conta/tenant acima dele.
- Reduzir fricção comercial: onboarding self-serve, trial simples e cobrança
  recorrente fácil de entender.
- Proteger margem: limites de plano, observabilidade de consumo e controle de
  custos de IA/automação desde a primeira versão SaaS.

## Tarefas

- [ ] Fechar o mapa de telas do frontend web SaaS antes de editar o painel
      existente: landing pública, upload de currículo, processamento com
      cadastro, primeiro valor e shell mínimo pós-ativação.
- [ ] Definir a copy-base da landing e do onboarding para o Scout como
      copiloto de candidatura honesta e segura, evitando mensagem de bot
      genérico de candidatura em massa.
- [ ] Definir o critério de ativação do frontend: perfil entendido, cargos
      sugeridos, faixa salarial inicial e primeira vaga real avaliada.
- [ ] Criar ADR novo para registrar a mudança arquitetural de "instância local
      sem login" para "SaaS multi-tenant low ticket", incluindo impacto sobre
      banco, autenticação, credenciais, filas e operação.
- [ ] Definir o modelo de dados SaaS mínimo: `User`, `Account` (ou tenant),
      associação usuário-conta, convite, sessão, assinatura e vínculo de
      `Profile` à conta.
- [ ] Planejar a migração de persistência: PostgreSQL como store principal,
      estratégia de transição de `SCOUT_DATABASE_URL`, compatibilidade de
      migrações Alembic e remoção de premissas específicas de SQLite.
- [ ] Introduzir autenticação no backend e no painel: login, logout, sessão,
      recuperação de acesso e proteção de rotas/API.
- [ ] Revisar autorização: toda leitura/escrita precisa validar `account_id`
      além de `profile_id`, sem vazamento entre contas.
- [ ] Substituir o uso de `keyring` local por armazenamento seguro de
      credenciais compatível com ambiente hospedado.
- [ ] Definir billing inicial de low ticket: assinatura mensal simples com
      limites inclusos, trial, upgrade/downgrade, cancelamento e dunning.
- [ ] Definir a métrica de uso do produto para controle interno de custos
      (ex: avaliações, gerações, automações ou chamadas de IA), mesmo que não
      seja exposta como "créditos" no pricing principal.
- [ ] Criar limites de plano por conta: número de perfis, volume mensal de
      avaliações, gerações de material, automações e uso de IA.
- [ ] Revisar onboarding do painel para fluxo comercial self-serve: criação de
      conta, trial, primeiro perfil e primeira vaga avaliada com o menor número
      possível de passos.
- [ ] Adicionar observabilidade mínima para SaaS: logs estruturados, rastreio
      de erro, métricas de consumo, trilha de auditoria por conta e alertas de
      falha operacional.
- [ ] Definir requisitos de compliance operacional mínimos: retenção de dados,
      exclusão de conta, consentimento, política de credenciais e LGPD.
- [ ] Definir rollout em fases: ambiente interno, beta fechado, early access e
      abertura self-serve.

## Saída esperada

Arquitetura, roadmap técnico e critérios de aceite prontos para iniciar a
implementação do Scout SaaS sem ambiguidade sobre autenticação, billing,
isolamento, persistência e operação.

## Bloqueios e decisões pendentes

- Decidir o provedor inicial de billing da oferta brasileira.
- Decidir se o primeiro lançamento SaaS terá um único plano pago ou dois
  planos (`Starter` e `Pro`).
- Decidir se haverá trial por tempo, por volume incluído, ou combinação dos
  dois.
- Decidir onde as credenciais de plataformas serão armazenadas e como serão
  criptografadas no ambiente hospedado.

# Roadmap — Fase 12: Transição para SaaS low ticket

Status: **Em implementação**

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
- Manter o produto deliberadamente individual: uma conta (`User`) possui no
  máximo um `Profile`. Não existem tenant, workspace, convite ou troca de perfil.
- Reduzir fricção comercial: onboarding self-serve, trial simples e cobrança
  recorrente fácil de entender.
- Proteger margem: limites de plano, observabilidade de consumo e controle de
  custos de IA/automação desde a primeira versão SaaS.

## Tarefas

- [x] Fechar o mapa de telas do frontend web SaaS antes de editar o painel
      existente: landing pública, upload de currículo, processamento com
      cadastro, primeiro valor e shell mínimo pós-ativação.
- [x] Definir a copy-base da landing e do onboarding para o Scout como
      copiloto de candidatura honesta e segura, evitando mensagem de bot
      genérico de candidatura em massa.
- [x] Definir o critério de ativação do frontend: perfil entendido, cargos
      sugeridos, faixa salarial inicial e primeira vaga real avaliada.
- [x] Criar ADR novo para registrar a mudança arquitetural de "instância local
      sem login" para "SaaS multi-tenant low ticket", incluindo impacto sobre
      banco, autenticação, credenciais, filas e operação.
- [x] Definir o modelo SaaS mínimo: `User`, sessão, assinatura, uso e vínculo
      único de `Profile` ao usuário.
- [ ] Planejar a migração de persistência: PostgreSQL como store principal,
      estratégia de transição de `SCOUT_DATABASE_URL`, compatibilidade de
      migrações Alembic e remoção de premissas específicas de SQLite.
- [~] Introduzir autenticação no backend e no painel: cadastro, login, logout e
      sessão estão prontos; recuperação de acesso ainda depende do serviço de e-mail.
- [x] Revisar autorização: endpoints `/me` resolvem o perfil pela sessão e as
      rotas técnicas legadas por `profile_id` exigem o mesmo proprietário.
- [ ] Substituir o uso de `keyring` local por armazenamento seguro de
      credenciais compatível com ambiente hospedado.
- [~] Definir billing inicial de low ticket: assinatura mensal individual,
      estado de trial e ativação local estão modelados; checkout, webhook,
      cancelamento e dunning aguardam a escolha do provedor.
- [x] Definir a métrica de uso do produto para controle interno de custos
      (ex: avaliações, gerações, automações ou chamadas de IA), mesmo que não
      seja exposta como "créditos" no pricing principal.
- [~] Criar limites de plano: um perfil por usuário já é garantido no banco e
      no serviço; o trial limita oportunidades antes de novas buscas. Limites
      mensais pagos entram depois da instrumentação real de custo.
- [x] Revisar onboarding do painel para fluxo comercial self-serve: criação de
      conta, trial, primeiro perfil e primeira vaga avaliada com o menor número
      possível de passos.
- [ ] Adicionar observabilidade mínima para SaaS: logs estruturados, rastreio
      de erro, métricas de consumo, trilha de auditoria por conta e alertas de
      falha operacional.
- [~] Definir requisitos de compliance operacional mínimos: exclusão completa
      de conta foi implementada; retenção, consentimento formal e política de
      privacidade ainda precisam de revisão jurídica.
- [ ] Definir rollout em fases: ambiente interno, beta fechado, early access e
      abertura self-serve.

## Saída esperada

Arquitetura, roadmap técnico e critérios de aceite prontos para iniciar a
implementação do Scout SaaS sem ambiguidade sobre autenticação, billing,
isolamento, persistência e operação.

## Bloqueios e decisões pendentes

- Decidir o provedor inicial de billing da oferta brasileira.
- Primeiro lançamento definido com um único plano individual.
- Trial definido por valor entregue: até três oportunidades encontradas, sem
  contagem por horário ou prazo artificial.
- Decidir onde as credenciais de plataformas serão armazenadas e como serão
  criptografadas no ambiente hospedado.

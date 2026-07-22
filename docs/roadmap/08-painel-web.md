# Roadmap — Fase 8: Painel web (Next.js)

Status: **Em andamento**

Contexto de domínio relevante: [docs/context/panel/context.md](../context/panel/context.md)

## Objetivo

Interface visual para o dia a dia: revisar a fila manual, acionar o kill
switch, ver o log de auditoria, editar o perfil-base. Consome só a API —
nunca fala direto com o banco.

## Tarefas

- [x] Setup do projeto Next.js em `panel/` (App Router, TypeScript).
- [x] Seletor de perfil ativo (persistido localmente), presente em todas as
      telas — todo dado exibido/consultado é sempre filtrado pelo perfil
      selecionado.
- [x] Tela de fila de revisão manual: listar e aprovar/rejeitar, escopada ao
      perfil ativo. Detalhes expandidos seguem como melhoria visual.
- [x] Tela de log de auditoria: listar candidaturas enviadas, filtrar por
      data/plataforma.
- [x] Controle de kill switch: toggle visível, com confirmação antes de
      pausar/retomar.
- [x] Tela de configuração: teto diário, plataformas habilitadas.
- [x] Tela de perfil: editar perfil-base e critérios de busca, ver histórico
      de versões.
- [x] Finalizar o wizard de onboarding: upload DOCX/PDF, propostas, perguntas,
      decisão de gaps, fontes, edição da faixa, ativação e retomada do rascunho
      mais recente do perfil.
- [ ] Exibir navegador visível ou ação de retomada quando houver MFA/CAPTCHA
      que exija intervenção humana.
- [x] Tela de "colar vaga do LinkedIn": campo de texto, aciona scoring via
      API, mostra avaliação e material gerado.

## Bloqueios e decisões pendentes

- Nenhuma decisão pendente do usuário. Depende só da Fase 7 (API) estar
  minimamente pronta.

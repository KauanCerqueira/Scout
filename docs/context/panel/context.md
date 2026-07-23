# Contexto — Painel web

## Propósito

Interface para o dia a dia: revisar a fila de revisão manual, acionar o kill
switch, ver o log de auditoria, editar o perfil-base, colar vagas do LinkedIn
para scoring manual.

## Stack

Next.js (React), consumindo só a API (FastAPI) — nunca fala direto com o
SQLite. Escolhido pelo usuário por já ter domínio no stack e querer uma UI de
boa qualidade (ver [docs/context/architecture/context.md](../architecture/context.md)
para a nota sobre isso não conflitar com a decisão de usar Python no core).

## Telas previstas

- Fila de revisão manual (listar, ver detalhe, aprovar/rejeitar).
- Log de auditoria (listar, filtrar por data/plataforma).
- Kill switch (toggle com confirmação).
- Configuração (teto diário, plataformas habilitadas).
- Perfil (editar perfil-base e critérios de busca, ver histórico de
  versões).
- Onboarding de perfil (upload DOCX/PDF, perguntas, pesquisa salarial com
  fontes, edição da faixa e retomada de rascunho).
- Intervenção humana em navegador visível para o primeiro desafio de
  MFA/CAPTCHA por perfil e plataforma no dia.
- Colar vaga do LinkedIn (campo de texto → aciona scoring via API → mostra
  avaliação e material gerado).

## Operação

Roda somente em máquina Windows local, sob demanda, sem autenticação no painel
ou na API enquanto não houver exposição fora da máquina.

Editar o perfil-base sempre cria uma nova `ProfileVersion`; a versão anterior
permanece no histórico. Filtros de auditoria são enviados à API com o
`perfil_id` ativo, intervalo UTC derivado das datas locais e plataforma.

## Próxima macrofase: frontend web para SaaS low ticket

Na transição para SaaS, o frontend deixa de ser apenas um painel operacional
local e passa a ter duas responsabilidades distintas:

- converter visitante em cadastro;
- ativar o novo usuário até o primeiro valor real dentro do produto.

O fluxo inicial recomendado não começa pelo dashboard. Ele começa por uma
experiência web pública e orientada a ativação.

### Objetivo de negócio do frontend inicial

Levar visitantes frios a:

1. entender a proposta do Scout em poucos segundos;
2. enviar o currículo com baixa fricção;
3. criar conta quando já houver expectativa concreta de resultado;
4. experimentar valor real com perfil entendido, cargos sugeridos e uma vaga
   real avaliada;
5. só então entrar no shell mínimo do produto.

### Estrutura recomendada da experiência

- **Landing pública:** proposta de valor, guardrails, funcionamento, pricing
  leve e CTA principal `Testar com currículo`.
- **Upload de currículo:** fluxo enxuto com PDF/DOCX como primeiro compromisso.
- **Processamento + cadastro:** nome, email e senha entram no meio do fluxo,
  quando o usuário já iniciou a análise e quer liberar o resultado.
- **Primeiro valor:** perfil entendido, cargos sugeridos, faixa salarial
  inicial e primeira vaga real avaliada.
- **Shell mínimo pós-ativação:** visão resumida do perfil, status atual, próxima
  ação recomendada, uso do trial e navegação básica.

### Princípios de UX desta fase

- Não abrir em dashboard vazio.
- Não exigir configuração longa antes do primeiro valor.
- Não apresentar o Scout como bot agressivo de candidatura em massa.
- Reforçar linguagem de honestidade, segurança e revisão humana onde importa.
- Explicar pouco e demonstrar cedo.

### Sequência recomendada de implementação

1. Arquitetura de telas e copy principal.
2. Landing pública e CTA de entrada.
3. Fluxo de upload, processamento e cadastro.
4. Tela de primeiro valor com vaga real.
5. Shell mínimo autenticado.
6. Só depois expandir para áreas operacionais completas do painel.

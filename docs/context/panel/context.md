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

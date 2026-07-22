# ADR 0003 — Painel web em Next.js, separado do core em Python

Status: Aceito

## Contexto

O núcleo do sistema (discovery, scoring, generator, submission, safety) é em
Python — decisão deliberada do usuário para reforçar sua trilha de
certificações em ML/IA e sair do stack principal (C#/.NET, TypeScript/
React) no core do projeto. Ainda assim, era preciso decidir a stack do
painel de controle/visualização do dia a dia.

## Decisão

O painel web é uma aplicação Next.js (React) separada, que fala só com a API
FastAPI — nunca acessa o SQLite diretamente. Essa é uma exceção deliberada à
intenção de "sair do stack principal", justificada porque o usuário já tem
domínio forte em React/Next.js e quer uma UI de boa qualidade nesse
componente específico, que é só a camada de controle, não o núcleo do
sistema.

## Alternativas consideradas

- Streamlit: desenvolvimento mais rápido, mas menos controle de UI. Descartado
  em favor de uma interface mais polida.

## Consequências

- Dois ecossistemas de dependências no projeto (Python para o core, Node
  para o painel), rodando como processos separados na mesma máquina local.
- A API FastAPI vira uma fronteira obrigatória — qualquer dado que o painel
  precisa passa a exigir um endpoint.

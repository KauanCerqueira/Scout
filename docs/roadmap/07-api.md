# Roadmap — Fase 7: API (FastAPI)

Status: **Concluído**

Contexto de domínio relevante: [docs/context/architecture/context.md](../context/architecture/context.md)

## Objetivo

Expor o estado do sistema (filas, log de auditoria, kill switch, config de
perfil) para o painel Next.js e para o bot Telegram. Só depende da camada de
dados e da camada de segurança — pode começar em paralelo com discovery/
generator/submission.

## Tarefas

- [x] Configurar CORS somente para o painel local (`localhost`/`127.0.0.1`
      nas portas `3000` e `3001`; `3001` é o fallback do Next.js quando
      `3000` está ocupada).

- [x] Endpoint de leitura: fila de revisão manual (listar, filtrar por
      motivo).
- [x] Endpoint de ação: aprovar/rejeitar item da fila de revisão manual.
- [x] Endpoint de leitura: log de auditoria (com paginação/filtro por data).
- [x] Endpoint de kill switch: ler estado, pausar, retomar.
- [x] Endpoint de configuração: teto diário e plataformas habilitadas.
- [x] Endpoint de perfil: ler/editar perfil-base e critérios de busca
      (cria nova versão, não sobrescreve).
- [x] Endpoint de histórico de versões, sempre isolado pelo `perfil_id` da
      rota.
- [x] Endpoints do wizard: upload, extração local segura, perguntas, rascunho, pesquisa
      salarial e confirmação final do perfil.
- [x] Endpoint de vaga colada manualmente (fluxo do LinkedIn): recebe texto da
      vaga, aciona scoring, devolve avaliação + material gerado.
- [x] Endpoint de digest: consulta do resumo diário (usado pelo bot Telegram).

## Bloqueios e decisões pendentes

- Nenhuma decisão pendente do usuário. Autenticação da API é local (uso
  pessoal, máquina do próprio usuário) — sem necessidade de login na API por
  padrão, a menos que o painel seja exposto fora da máquina local no futuro.

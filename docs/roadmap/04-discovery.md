# Roadmap — Fase 4: Discovery (crawlers)

Status: **Em validação**

Contexto de domínio relevante: [docs/context/discovery/context.md](../context/discovery/context.md)

## Objetivo

Ter crawlers completos para Gupy, Kenoby, InHire, Indeed, Catho e Vagas.com,
com testes de parsing baseados em fixtures e execução diária por perfil ativo.

## Tarefas

- [ ] Finalizar e validar o conector Playwright específico por fonte: Gupy, Kenoby, InHire,
      Indeed, Catho e Vagas.com; cada um navega sua busca pública e extrai
      a lista de vagas. Existe um conector heurístico comum, ainda não validado
      nos seis HTMLs reais.
- [x] Ler critérios de busca (cargos, localização, remoto/híbrido/presencial)
      do perfil ativo no banco (identificado por `perfil_id`).
- [x] Gravar vaga bruta em `Vaga` e enfileirar para scoring.
- [x] Implementar retry com backoff e desativação automática da fonte após
      falhas repetidas (ver [docs/context/safety/context.md](../context/safety/context.md)).
- [ ] Substituir as fixtures contratuais por HTML real autorizado de cada
      fonte e testar parsing sem bater no site real em CI.

## Bloqueios e decisões pendentes

- Credenciais não são necessárias para discovery público, mas são pré-requisito
  externo para ativar submission por perfil/plataforma.

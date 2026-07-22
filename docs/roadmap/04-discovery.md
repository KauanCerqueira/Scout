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
- [x] Gravar vaga compartilhada em `Vaga`, deduplicar fonte+URL e avaliar com
      snapshot de conteúdo idempotente dentro do job RQ de discovery.
- [ ] Separar ingestão e scoring em jobs RQ independentes se a operação real
      demonstrar necessidade; a implementação atual executa scoring no mesmo
      job de discovery e não deve ser descrita como pipeline já separado.
- [x] Implementar retry com backoff e desativação automática da fonte após
      falhas repetidas (ver [docs/context/safety/context.md](../context/safety/context.md)).
- [x] Disponibilizar worker RQ e agendamento diário reproduzíveis no Windows,
      com Redis no WSL e script de bootstrap local.
- [ ] Substituir as fixtures contratuais por HTML real autorizado de cada
      fonte e testar parsing sem bater no site real em CI.

## Bloqueios e decisões pendentes

- Credenciais não são necessárias para discovery público, mas são pré-requisito
  externo para ativar submission por perfil/plataforma.

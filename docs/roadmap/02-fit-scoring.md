# Roadmap — Fase 2: Fit-scoring

Status: **Concluído**

Contexto de domínio relevante: [docs/context/scoring/context.md](../context/scoring/context.md)

## Objetivo

Ter o componente mais crítico do sistema pronto e testado: a lógica que decide
se uma vaga é candidata à automação, vai para revisão manual, ou é descartada.
Esta fase não depende de nenhum crawler real — usa vagas de teste.

## Tarefas

- [x] Implementar `fit_scorer.py` como função pura: recebe `Perfil` + `Vaga`,
      devolve `Avaliacao`.
- [x] Implementar a regra de gap de fabricação como primeira checagem, antes de
      qualquer cálculo de score (se disparar, `Avaliacao.decisao` já é
      `revisao_manual`, com motivo `gap_fabricacao`).
- [x] Implementar cálculo de score 0–100 para requisitos atendidos / parciais /
      não atendidos.
- [x] Implementar ajustes qualitativos: salário abaixo do mínimo e modelo de
      trabalho incompatível reduzem score; salário ausente é neutro.
- [x] Testes unitários, incluindo casos de borda da regra de gap de
      fabricação (este é o teste mais importante do projeto inteiro).

## Bloqueios e decisões pendentes

- Threshold padrão fechado em 70, configurável por perfil. Os pesos exatos das
  reduções qualitativas serão calibrados com vagas reais.

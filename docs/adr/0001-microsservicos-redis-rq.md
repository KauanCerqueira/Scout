# ADR 0001 — Microsserviços conectados por Redis + RQ

Status: Aceito

## Contexto

O sistema tem cinco responsabilidades claras em sequência: discovery,
scoring, generator, submission, safety. Era preciso decidir como esses
módulos se comunicam.

## Decisão

Cada módulo roda como um processo Python separado. A comunicação entre eles
usa filas Redis, com RQ como biblioteca de fila de tarefas. O SQLite continua
sendo o único lugar onde o estado de domínio (vagas, avaliações,
candidaturas) é lido e escrito — a fila só carrega sinais de "há trabalho
novo", não o dado em si.

## Alternativas consideradas

- Monólito modular (um único pacote Python, pipeline sequencial direto):
  mais simples de operar, mas o usuário optou pelo desacoplamento via fila.
- Celery: mais recursos (retries nativos, agendamento, monitoramento via
  Flower), mas mais complexo de configurar do que RQ para o volume do
  projeto.

## Consequências

- Precisa de Redis rodando no WSL quando usado localmente no Windows. Docker
  Desktop não é requisito.
- Cada módulo pode ser reiniciado/depurado independente dos outros.
- Adiciona uma peça de infraestrutura a mais do que um monólito teria.

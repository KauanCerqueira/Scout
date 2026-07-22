# Contexto — Arquitetura

## Visão geral

Cinco serviços Python, cada um um processo separado, comunicando via filas
Redis/RQ. SQLite como store compartilhado. Um serviço API (FastAPI) expõe o
estado do sistema para o painel Next.js e para o bot Telegram — nenhum dos
dois fala direto com o banco.

Diagrama completo e tabela de decisões: ver a spec técnica aprovada em
`C:\Users\conta\.claude\plans\prompt-de-kickoff-enchanted-parnas.md`.

## Por que microsserviços + fila (em vez de monólito)

O usuário escolheu essa opção explicitamente ao invés do monólito modular
mais simples, sugerido inicialmente. Motivo não detalhado na conversa —
registrar aqui como decisão do usuário, não como recomendação técnica
original. Ver ADR correspondente em `docs/adr/`.

## Por que Redis + RQ (em vez de Celery ou fila em SQLite)

Escolha do usuário entre as opções apresentadas. RQ é mais simples de operar
que Celery, mantendo o desacoplamento entre os workers.

## Por que SQLite (em vez de Postgres)

Volume pessoal (dezenas/centenas de vagas por semana) não justifica um
servidor de banco separado. Facilidade de backup (copiar um arquivo).

## Por que painel em Next.js (React) — exceção deliberada ao "fora do stack
principal"

O usuário escolheu Python deliberadamente para o núcleo do sistema (reforço
de trilha ML/IA, fora do stack principal em C#/.NET e TypeScript/React). O
painel web, no entanto, foi escolhido em React/Next.js porque o usuário quer
uma UI de boa qualidade e já tem domínio nesse stack — o painel é uma camada
de visualização/controle, não o núcleo do sistema, então não conflita com a
intenção original de sair do stack principal no core do projeto.

## Fronteira de comunicação

- `discovery` → fila `vagas_novas` → `scoring`
- `scoring` → fila `vagas_pontuadas` → `generator`
- `generator` → fila `material_pronto` → `submission`
- `submission` → `FilaRevisaoManual` (quando aplicável)
- `api` lê/escreve no banco diretamente e expõe HTTP para `panel` e o bot
  Telegram.

## Multi-perfil

O sistema suporta múltiplos perfis (qualquer profissão) na mesma instância,
operados por um único usuário, sem login. `Vaga` é a única entidade
compartilhada entre perfis; todo o resto (`Avaliacao`, `Candidatura`,
`LogAuditoria`, `FilaRevisaoManual`, `ConfigSistema`) é escopado por
`perfil_id`. Ver [docs/context/profile/context.md](../profile/context.md)
e [docs/adr/0004-multi-perfil.md](../../adr/0004-multi-perfil.md).

## Operação local

O MVP roda em uma máquina Windows local, sem expor o painel ou a API na rede.
Redis roda no WSL; Docker Desktop não é requisito. O discovery é executado
uma vez por dia para cada perfil ativo.

A instalação operacional validada usa Ubuntu 24.04 na distro `ScoutUbuntu`,
com `redis-server` habilitado via systemd e acesso do backend Windows por
`redis://localhost:6379/0`.

## Persistência

Os modelos usam SQLModel e o schema evolui por migrações Alembic. SQLite usa
foreign keys, WAL e `busy_timeout`; ver
[ADR 0006](../../adr/0006-sqlmodel-alembic-camada-de-dados.md).

# Documentação — Projeto Scout

Este projeto segue um fluxo spec-to-development: nada é implementado sem
antes passar por uma spec e um roadmap. Esta pasta é a fonte de verdade do
planejamento e das decisões de domínio.

## Onde encontrar o quê

- **Spec técnica aprovada** (documento de escopo completo, decisões e
  arquitetura): `C:\Users\conta\.claude\plans\prompt-de-kickoff-enchanted-parnas.md`
- **Roadmap** (`roadmap/`): loops de entrega e roadmaps por área, com tarefas
  em checklist e status. Comece por
  [roadmap/12-loops-de-entrega.md](roadmap/12-loops-de-entrega.md) e use
  [roadmap/00-visao-geral.md](roadmap/00-visao-geral.md) como índice.
- **Contexto de domínio** (`context/`): regras de negócio, decisões e pontos
  em aberto por área — o que o roadmap referencia em vez de duplicar. Uma
  pasta por domínio: `profile`, `scoring`, `discovery`, `generator`,
  `submission`, `safety`, `architecture`, `panel`, `bot`.
- **ADRs** (`adr/`): decisões arquiteturais importantes, com contexto,
  alternativas consideradas, e consequências.

## Convenção de atualização

- Ao concluir uma tarefa de uma fase, marque o checkbox no roadmap e atualize
  o status da fase.
- Ao tomar uma decisão de domínio nova (ex: regra de negócio que não estava
  clara), registre em `context/<área>/context.md`, não só no código.
- Decisão arquitetural nova ou revisitada → novo arquivo em `adr/`, nunca
  edite um ADR aceito — registre um novo ADR que o substitui, se necessário.
- Toda documentação em pt-BR, com linguagem controlada: frases curtas, uma
  ideia por frase, vocabulário consistente entre os documentos (adaptação do
  ASD-STE100, conforme decidido na spec técnica).

## Regras inegociáveis do projeto (repetidas aqui de propósito)

- Nunca fabricar ou inflar experiência/competência em material gerado.
- Nenhuma automação de login ou candidatura no LinkedIn.
- Nunca tentar contornar CAPTCHA ou verificação de bot. O primeiro desafio
  pode ser resolvido pela pessoa em navegador visível; uma repetição no mesmo
  perfil, plataforma e dia desabilita a automação e vai para revisão manual.
- Scout é multi-perfil desde o MVP (qualquer profissão, um único operador,
  sem login) e todo controle de segurança (kill switch, teto diário,
  credenciais) é isolado por perfil — ver
  [adr/0004-multi-perfil.md](adr/0004-multi-perfil.md).
- O MVP opera no mercado brasileiro (BRL), localmente em Windows, com Redis
  no WSL. Docker não é requisito.

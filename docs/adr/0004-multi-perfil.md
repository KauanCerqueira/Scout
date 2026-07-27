# ADR 0004 — Multi-perfil isolado, único operador

Status: Substituído pelo [ADR 0008](0008-user-profile-saas.md)

## Contexto

O escopo inicial do Scout era um único perfil (o do usuário, dev). O usuário
pediu para ampliar o escopo para suportar qualquer profissão (advogado,
enfermeira, etc.) desde o MVP, mantendo o projeto pessoal e local.

## Decisão

Scout suporta N perfis na mesma instância local, operados por uma única
pessoa — sem autenticação multi-usuário, sem tela de login. O usuário
alterna qual perfil está "ativo" no painel/CLI.

Isolamento total dos controles de segurança por perfil:
- Teto diário por `perfil_id`.
- Kill switch por `perfil_id`.
- Credenciais de plataforma por combinação perfil+plataforma no keyring.
- Log de auditoria e fila de revisão manual escopados por `perfil_id`.

`Vaga` continua compartilhada entre perfis (deduplicada por fonte+URL) — só
a avaliação (`Avaliacao`) é por perfil.

O schema de `Perfil` combina campos estruturados obrigatórios (gaps
conhecidos, faixa salarial, modelo de trabalho, cargos-alvo, localização —
iguais para qualquer profissão, porque scoring e safety dependem deles
diretamente) com um bloco livre chave-valor (`atributos`) para o que varia
por profissão (stack técnica, OAB, COREN, certificações, etc.).

Todo perfil começa pelo wizard em estado `rascunho`. Só se torna ativo depois
de a pessoa confirmar os campos estruturados. Durante o wizard, a pessoa
escolhe se o perfil usa revisão manual ou candidatura automática.

## Alternativas consideradas

- Multi-tenant real, com login por usuário: rejeitado — o projeto continua
  sendo de uso pessoal, um único operador; login e isolamento de acesso
  seriam complexidade sem benefício real agora.
- Schema de perfil totalmente livre (sem nenhum campo estruturado): rejeitado
  — gaps conhecidos, faixa salarial e restrições de modelo de trabalho
  precisam ser campos confiáveis e estruturados, porque a regra inegociável
  do projeto (nunca fabricar experiência) e o kill switch/teto diário
  dependem deles.

## Consequências

- `ConfigSistema`, `LogAuditoria`, `FilaRevisaoManual`, `Avaliacao` e
  `Candidatura` precisam de `perfil_id` desde o desenho inicial do schema
  (Fase 1 do roadmap) — não é algo para adicionar depois.
- O `fit_scorer` e o `resume_builder` precisam ler o bloco `atributos` de
  forma genérica (sem assumir chaves fixas tipo "stack_tecnica"), o que exige
  um pouco mais de cuidado na validação desses módulos.
- A desativação automática de uma fonte de discovery por falha de parsing
  (ex: Gupy mudou o HTML) é um evento da fonte, não do perfil — precisa ser
  compartilhada entre perfis, não duplicada.

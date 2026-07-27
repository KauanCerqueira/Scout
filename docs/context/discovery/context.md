# Contexto — Discovery (crawlers)

## Propósito

Descobrir vagas relevantes em páginas públicas de busca/listagem, sem
necessidade de login, nas fontes habilitadas.

## Fontes no escopo

- Gupy, Kenoby, InHire, Indeed, Catho e Vagas.com compõem o MVP.

Os seis conectores são implementados no mesmo escopo. Cada fonte é habilitada
por perfil somente quando a conta correspondente estiver configurada para
submission; o discovery público pode continuar alimentando vagas para scoring
e revisão manual.

## Fora de escopo (regra dura, não revisitar sem pedido explícito do usuário)

LinkedIn não tem crawler de discovery. A política da plataforma proíbe
automação e o risco de banimento de conta não vale a pena — é o canal ativo
de contato do usuário com recrutadores. Para LinkedIn, o fluxo é manual: o
usuário cola a vaga no painel, o sistema só pontua e gera material.

## Critérios de busca

Vêm do perfil ativo no banco (cargos-alvo, localização, modelo de trabalho) —
ver [docs/context/profile/context.md](../profile/context.md) para o modelo
multi-perfil. Cada worker de discovery lê os critérios do perfil que está
rodando antes de disparar a busca — não há configuração de busca separada do
perfil. Como `Vaga` é compartilhada entre perfis (deduplicada por
fonte+URL), rodar discovery para dois perfis com critérios parecidos não
duplica o registro da vaga — só gera uma `Avaliacao` por perfil.

## Resiliência

Ver [docs/context/safety/context.md](../safety/context.md) para o
comportamento de retry/desativação de fonte quando o HTML de um site muda.

## Notas por plataforma (preencher conforme implementado)

### Gupy / Kenoby / InHire / Indeed / Catho / Vagas.com
- Os conectores usam Playwright somente nas páginas públicas, sem login, e
  normalizam links de vaga para um contrato comum. Alteração que resulte em
  zero cards conta como falha de parsing.
- Três falhas consecutivas desabilitam globalmente apenas aquela fonte. As
  rodadas são iniciadas sob demanda pelo painel, sem horário fixo. No modo
  local, a API executa a rodada em segundo plano; Redis/RQ fica disponível
  como alternativa de execução distribuída.
- As fixtures atuais validam o contrato comum. A captura de HTML real e os
  seletores finais permanecem parte da validação controlada do Loop 6.

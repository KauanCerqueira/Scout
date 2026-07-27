# ADR 0008 — Conta individual com um perfil por usuário

Status: Aceito

## Contexto

O Scout deixou de ser uma instalação local operada por uma pessoa com vários
perfis. O produto passa a ser um SaaS individual low-ticket: cada pessoa entra
com sua própria conta, paga sua própria assinatura e possui um único perfil
profissional.

## Decisão

- `User` é identidade, autenticação, cobrança e propriedade.
- `Profile` é a configuração profissional e de busca.
- A relação é `User 1:1 Profile`, garantida por índice único.
- Não existe `Account`, organização, convite ou equipe no lançamento.
- `Subscription` e `UsageEvent` pertencem ao usuário.
- Vagas (`Job`) e saúde das fontes continuam globais; avaliações, materiais,
  candidaturas, credenciais e auditoria continuam pertencendo ao perfil.
- A API SaaS deriva o perfil da sessão autenticada. IDs de perfil não são
  aceitos como prova de propriedade.

## Transição

As rotas `/profiles/*` permanecem temporariamente para compatibilidade interna
e testes da aplicação local. O painel SaaS usa `/me/*`. Cada perfil já existente
é ligado a um usuário `legacy_unclaimed`, sem senha e sem acesso público, até
ser reivindicado ou removido.

## Consequências

- O seletor de perfil deixa de existir no painel.
- Autenticação e autorização passam a anteceder billing.
- O primeiro trial é controlado por valor consumido, não por um plano gratuito
  permanente.
- Um futuro produto para equipes exigirá um novo ADR e uma entidade de
  organização explícita; ela não será antecipada agora.

# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Cada perfil é operado pela própria pessoa, não só por quem administra a instância.
Dois perfis reais já confirmados: Kauan (desenvolvedor full stack) e Bianca Luna
(assistente jurídica). Mais perfis, de qualquer profissão, serão adicionados. Nem
todo mundo que usa o painel é técnico — a interface precisa ser compreensível para
quem nunca usou uma ferramenta de automação, não só para devs.

## Product Purpose

Automatizar a busca, avaliação de fit e geração de material de candidatura a vagas
de emprego (qualquer profissão), com envio automático quando fizer sentido — sem
nunca fabricar ou inflar experiência que a pessoa não tem. Sucesso é: candidaturas
enviadas de verdade, com material honesto, e nenhuma vaga arriscada passando batida
para automação sem revisão humana.

## Positioning

Diferente de um "bot de candidatura em massa" genérico, o Scout trava numa regra
inegociável: qualquer vaga que dependeria de a pessoa parecer ter uma competência
que ela não tem vai sempre para revisão manual, independente do score. Também é
multi-perfil desde a base — qualquer profissão, com segurança (teto diário, kill
switch, credenciais) isolada por pessoa, não um sistema pensado só para
desenvolvedores.

## Operating Context

Roda localmente numa máquina Windows, hospedado por uma única pessoa (Kauan), mas
cada perfil é usado diretamente pela pessoa dona dele (Kauan, Bianca, outras). O
painel (Next.js) fala só com uma API local (FastAPI); backend em Python com workers
RQ/Redis e automação de navegador via Playwright. Sem deploy em nuvem, sem
multi-tenant real, sem tela de login — cada pessoa acessa o painel na mesma rede
local confiável.

## Capabilities and Constraints

- Descoberta de vagas só em páginas públicas de busca (Gupy, Kenoby, InHire,
  Indeed, Catho, Vagas.com). LinkedIn é só colagem manual de vaga — nunca
  automatizado.
- Fit-scoring é determinístico; a regra de gap de fabricação sempre vence o score
  numérico.
- Geração de currículo (.docx ATS-safe) e respostas de triagem usa só dados do
  perfil confirmado pela pessoa.
- Submission respeita kill switch e teto diário por perfil; MFA/CAPTCHA sempre
  pausa para intervenção humana, nunca é contornado.
- Wizard de onboarding (DeepSeek) extrai currículo, faz perguntas, pesquisa faixa
  salarial (priorizando vagas reais já coletadas pelo próprio Scout, com busca web
  citada como fallback) — nada entra no perfil sem a pessoa confirmar.
- Banco SQLite local, sem autenticação (confiança vem de ser rede/máquina local).

## Brand Commitments

Nome do produto é "Scout" — mantém. Sem identidade visual a preservar; tema atual
(escuro genérico com verde) é aberto para redesenho total.

## Evidence on Hand

Dois perfis reais existem, extraídos de currículos verdadeiros: Kauan (dev) e
Bianca Luna (assistente jurídica). Ainda não há dados de produção de vagas
descobertas (discovery ainda não rodou contra HTML real das plataformas). Sem
depoimentos, clientes ou métricas fabricadas — é uma ferramenta interna, não um
produto público.

## Product Principles

1. Nunca apresentar experiência fabricada ou inflada como fato — a fila de revisão
   sempre vence a automação quando há dúvida.
2. Todo controle de segurança (kill switch, teto diário, credenciais) é isolado
   por pessoa/perfil, nunca compartilhado.
3. Clareza para quem não é técnico — qualquer pessoa deve conseguir revisar sua
   própria fila e entender seu próprio status sem entender a arquitetura por trás.
4. Confirmação humana em toda etapa irreversível ou que exige julgamento (gaps,
   faixa salarial, candidatura em caso de dúvida).
5. Local-first, hospedado por uma única pessoa — sem dependência de nuvem, sem
   conta externa além do que a própria pessoa configurar.

## Accessibility & Inclusion

Nenhum padrão formal exigido, mas como pessoas reais de perfis e conforto técnico
diferentes usam o painel diretamente, linguagem simples e navegação clara são
requisito funcional, não um "nice to have".

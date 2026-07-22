# Contexto — Perfil-base (multi-perfil)

## Propósito

O `Perfil` é a fonte de verdade sobre quem está se candidatando. Todo score,
todo currículo gerado, toda resposta de triagem vem daqui. Nada fora do
`Perfil` pode aparecer em material gerado.

## Multi-perfil

Scout suporta múltiplos perfis na mesma instância, para qualquer profissão
(dev, advogado, enfermeira, etc.), todos operados pela mesma pessoa. Não há
login nem multi-tenant — o usuário alterna qual perfil está "ativo" no
painel/CLI. Cada perfil é totalmente isolado nos controles de segurança
(teto diário, kill switch, credenciais por plataforma) — ver
[docs/context/safety/context.md](../safety/context.md).

`Vaga` é compartilhada entre perfis (deduplicada por fonte+URL). O que é
sempre por perfil é a `Avaliacao` — a mesma vaga pode ter avaliações
diferentes para perfis diferentes.

## Criação e estado

Todo perfil é criado pelo wizard de onboarding a partir de um currículo
`.docx` ou `.pdf`. Enquanto a pessoa não confirma os campos estruturados, o
perfil fica em estado `rascunho` e não participa de discovery, scoring ou
submission. No fim do wizard, a pessoa escolhe entre revisão manual e
candidatura automática para aquele perfil.

## Dois tipos de campo

### Estruturados e obrigatórios (iguais para qualquer profissão)

Esses campos existem como colunas fixas porque a lógica de safety e scoring
depende deles diretamente:

- **Gaps conhecidos**: lista explícita de competências que vagas podem pedir,
  mas que a pessoa não tem. Alimenta a regra inegociável do projeto — ver
  [docs/context/scoring/context.md](../scoring/context.md).
- Faixa salarial aceitável.
- Modelos de trabalho aceitos (remoto/híbrido/presencial).
- Cargos-alvo e localização (usados pelo discovery como critério de busca).
- Nome/rótulo do perfil e profissão/área (para exibição no painel/CLI ao
  alternar entre perfis).

### Livre, chave-valor (`atributos`)

Tudo que varia por profissão fica num bloco JSON livre, sem colunas fixas por
profissão — o `fit_scorer` e o `resume_builder` leem esse bloco de forma
genérica, sem saber de antemão quais chaves existem. Exemplos:

- Dev: stack técnica, certificações (ex: trilha ML/IA em Python), projetos
  pessoais, anos de experiência por tecnologia.
- Advogado: OAB, áreas de atuação, casos relevantes.
- Enfermeira: COREN, especializações, procedimentos/certificações.

Isso evita alterar o schema toda vez que um perfil de profissão nova é
criado, ao custo de menos validação automática sobre esse bloco — a
validação de conteúdo (ex: "isso é mesmo uma competência real") continua
sendo responsabilidade de quem preenche o perfil, nunca inferida pelo
sistema.

## Regra inegociável (repetida aqui de propósito)

Se uma vaga exigiria a pessoa parecer ter uma competência presente na lista
de gaps conhecidos daquele perfil para conseguir um score alto, essa vaga
nunca entra na fila de auto-candidatura daquele perfil. Vai sempre para
revisão manual, independente do score numérico. Vale para qualquer perfil,
sem exceção por profissão.

## Versionamento

Toda edição de um perfil cria uma nova versão daquele perfil — não
sobrescreve a anterior. Motivo: permite auditar, depois do fato, com qual
versão do perfil uma vaga foi avaliada (`Avaliacao.perfil_versao`).

## Perfis seed já levantados

Dois currículos de referência estão disponíveis para validar o wizard:

- **Kauan Cerqueira** (dev) — ver
  [perfil-kauan.md](perfil-kauan.md).
- **Bianca Luna** (jurídico — Assistente Jurídica/Legal Operations) — ver
  [perfil-bianca.md](perfil-bianca.md). Este é o perfil não-dev que valida o
  bloco `atributos` livre fora do caso tech.

Os dois trabalham na mesma empresa (Crespo e Caires), Kauan como
desenvolvedor interno e Bianca como assistente jurídica — não é coincidência
do sistema, é a realidade dos dois currículos fornecidos.

## Regras confirmadas

- Gaps conhecidos são somente os que a pessoa confirma explicitamente. A IA
  pode sugerir perguntas, mas nunca presume uma lacuna como fato.
- A faixa salarial é pesquisada e sugerida pelo wizard, mas o mínimo e o
  máximo salvos são sempre editados e confirmados pela pessoa.
- Kauan e Bianca usam todos os modelos de trabalho. Bianca é registrada sem
  OAB ativa; vagas que a exigirem não contam como requisito atendido.

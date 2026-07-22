# Contexto — Onboarding de perfil assistido por IA

## Propósito

Substituir o preenchimento manual de um novo `Perfil` por um wizard
conversacional: a pessoa sobe o currículo, a IA extrai o conteúdo, faz
perguntas personalizadas para preencher o que falta, e no fim apresenta uma
estimativa de faixa salarial de mercado para aquele perfil específico. Roda
no painel web (Next.js).

## Fluxo

1. **Upload do currículo** (.docx/.pdf) pelo painel — é o primeiro e único
   passo que a pessoa precisa fazer para começar; não há campo de nome ou
   profissão para preencher antes disso. Antes do envio, o painel mostra um
   aviso de que o arquivo será processado por DeepSeek e, se necessário,
   Tavily; não há checkbox de consentimento separado.
2. **Extração estruturada** via API do DeepSeek: lê o currículo inteiro e
   extrai `full_name` e `profession_headline` (nome e título profissional
   tais como escritos no currículo, nunca inferidos) além de mapear o
   conteúdo para os campos do `Perfil` — formação, experiência, idiomas,
   certificações, projetos, etc. — no bloco `atributos` livre (ver
   [docs/context/profile/context.md](../profile/context.md)) mais os campos
   estruturados que já constarem no documento (cargos-alvo aparente,
   localização). Nome e profissão extraídos vêm pré-preenchidos na tela de
   revisão, mas só são gravados no perfil quando a pessoa confirma (mesmo
   padrão usado para os gaps sugeridos).
3. **Sugestão de cargos/profissões** (opcional, sob demanda): a pessoa pode
   pedir ao DeepSeek uma lista curta (3 a 5) de cargos plausíveis com base
   apenas nos fatos já extraídos do currículo — nunca propondo um cargo que
   exigiria a pessoa parecer ter algo que não tem. Cada sugestão vem com uma
   razão citando um fato específico do currículo, e a mesma pesquisa salarial
   do passo 5 (histórico do Scout primeiro, Tavily como fallback) roda para
   cada cargo sugerido individualmente. A pessoa escolhe quais sugestões (se
   alguma) viram cargos-alvo — nada é adicionado automaticamente.
4. **Geração de perguntas personalizadas** (o número varia, algo entre 10 e
   50, conforme a área/nicho identificado): a IA pergunta o que não dá para
   inferir do currículo com segurança, cobrindo pelo menos:
   - Faixa salarial aceitável.
   - Modelo de trabalho aceito (remoto/híbrido/presencial).
   - Cargos-alvo, se não estiver óbvio no currículo.
   - **Gaps conhecidos**: a IA pode *sugerir* candidatos a gap (ex: "notei
     que vagas dessa área costumam pedir X e não vi isso no seu currículo —
     você tem essa competência?"), mas a pessoa sempre confirma ou corrige
     antes de qualquer gap entrar no perfil. A IA nunca decide sozinha o que
     é um gap — ver a regra inegociável em
     [docs/context/scoring/context.md](../scoring/context.md).
5. **Pesquisa de faixa salarial de mercado** (para os cargos-alvo escolhidos),
   em duas etapas, nesta ordem:
   1. **Primária: vagas reais já coletadas pelo próprio Scout.** Consulta o
      histórico de `Vaga` (de qualquer perfil, não só o que está sendo
      criado) filtrando por cargos/área comparáveis, usando a faixa
      salarial informada nas próprias vagas descobertas pelos crawlers.
      Zero custo extra, zero risco de alucinação, já é dado real do
      mercado. Funciona bem quando o discovery já rodou o suficiente para
      aquela área e as plataformas informam salário na vaga.
   2. **Fallback: Tavily com fontes citadas**, só quando o histórico
      de `Vaga` não tiver dado suficiente (perfil novo, área pouco coberta
      pelo discovery até então, ou plataformas que não divulgam salário na
      vaga). Usa Tavily para buscar fontes brasileiras (ex: Glassdoor, Catho
      Salário) e o DeepSeek sintetiza citando a fonte de cada número.
   A sugestão só é exibida quando houver pelo menos duas fontes independentes.
   Caso contrário, o wizard informa que não houve evidência suficiente e pede
   o preenchimento manual da faixa.
   A resposta ao usuário deixa claro qual das duas fontes gerou a
   estimativa (dado real do Scout vs. busca externa). Essa estimativa é
   informativa (ajuda a pessoa a calibrar a própria faixa salarial
   aceitável) — não é usada como fonte de verdade para nenhuma regra de
   scoring automaticamente; quem decide a faixa salarial aceitável do
   perfil continua sendo a própria pessoa, olhando a estimativa como
   referência.
6. A pessoa pode editar mínimo e máximo da faixa sugerida antes de confirmar.
   Ao final, o `Perfil` é salvo com os campos estruturados confirmados pela
   pessoa (não só sugeridos pela IA) e o bloco `atributos` extraído do
   currículo.

No painel, a proposta extraída e as perguntas ficam visíveis para revisão.
Cada gap sugerido recebe uma decisão explícita de confirmar ou rejeitar; gaps
conhecidos adicionais podem ser informados manualmente. A pesquisa salarial só
é iniciada depois dessa revisão, e a ativação só aparece após a pesquisa ou seu
fallback manual.

## Por que a pesquisa salarial precisa de fontes citadas (não é opcional)

A regra número um do projeto é nunca fabricar dado apresentado como fato. Um
número de faixa salarial "lembrado" pelo modelo, sem fonte, tem o mesmo
problema de uma competência fabricada: parece confiável e pode estar errado
ou desatualizado. Por isso a estimativa salarial só pode vir de uma busca
real, com link/fonte mostrado para a pessoa conferir — nunca de memória
paramétrica do modelo.

## Dependências técnicas

- **API do DeepSeek**: extração de currículo, geração de perguntas,
  eventualmente síntese da resposta de faixa salarial a partir dos
  resultados de busca (etapa de fallback).
- **Histórico de `Vaga` do próprio Scout**: fonte primária da estimativa
  salarial — exige que `Vaga` guarde a faixa salarial informada na vaga,
  quando a plataforma divulgar (ver Fase 1 do roadmap, modelo de dados).
- **Tavily**: usada como fallback, quando o histórico de `Vaga` não tiver dado
  suficiente. O DeepSeek, como a maioria das APIs de LLM puras, não navega a
  web sozinho — a busca real acontece nessa API separada; o DeepSeek só
  sintetiza e cita os resultados que essa API retornar. Como é fallback, não
  precisa estar configurada desde o dia 1.

## Escopo de segurança

As chaves de API (DeepSeek + busca) são credenciais do sistema Scout em si
(usadas para criar/analisar perfis), não credenciais por perfil — ficam no
keyring como uma entrada própria (ex: `scout_deepseek`, `scout_busca`),
separada das credenciais de plataforma de candidatura por perfil (ver
[docs/context/safety/context.md](../safety/context.md)).

## Rascunhos e ponto operacional

Se a pessoa abandonar o wizard, o perfil fica salvo como `rascunho` inativo e
pode ser retomado depois. A API lista as sessões somente dentro do perfil e o
painel restaura a sessão não confirmada mais recente, incluindo respostas,
decisões de gaps e pesquisa salarial. Custo por chamada de DeepSeek e Tavily
ainda precisa ser acompanhado durante a operação, para calibrar o limite
prático de perguntas.

O arquivo bruto e o texto integral extraído são descartados após a etapa de
extração. O rascunho retém somente hash, tamanho, quantidade de caracteres e
campos estruturados que ainda exigem revisão humana.

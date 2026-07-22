# Roadmap — Fase 11: Onboarding de perfil assistido por IA

Status: **Em andamento**

Contexto de domínio relevante: [docs/context/onboarding/context.md](../context/onboarding/context.md)

## Objetivo

Criar perfis pelo wizard no painel: upload de currículo DOCX/PDF (primeiro e
único passo pra começar, sem nome/profissão pedidos antes) → extração via
DeepSeek (inclui nome e profissão) → sugestão opcional de cargos com faixa
salarial → perguntas personalizadas → pesquisa de faixa salarial com fontes
citadas → perfil salvo.

## Tarefas

- [x] Implementar extração local DOCX/PDF com adaptador DeepSeek opcional
      para extrair conteúdo estruturado do currículo (.docx e .pdf) e
      mapear para os campos do `Perfil`, incluindo `full_name` e
      `profession_headline` (nome e profissão como escritos no currículo,
      nunca inferidos) — pré-preenchidos na revisão, confirmados pela pessoa
      antes de gravar.
- [x] Implementar sugestão de cargos/profissões: endpoint dedicado que pede
      ao DeepSeek 3-5 cargos plausíveis com base só nos fatos já extraídos
      (cada um com uma razão citando o currículo), roda a mesma pesquisa
      salarial para cada cargo sugerido, e cacheia o resultado na sessão
      (não recalcula em chamadas repetidas). A pessoa escolhe quais
      sugestões viram cargos-alvo.
- [x] Implementar gerador de perguntas com DeepSeek e fallback seguro
      perguntas personalizadas (faixa salarial, modelo de trabalho,
      cargos-alvo, sugestão de gaps para a pessoa confirmar) com base no
      currículo extraído e na área/nicho identificado.
- [x] Implementar pesquisa salarial em duas
      etapas:
      1. Consulta o histórico de `Vaga` (todas as fontes/perfis) por
         cargos/área comparáveis, usando a faixa salarial informada nas
         vagas já descobertas — fonte primária, sem custo de API externa.
      2. Só se o resultado da etapa 1 for insuficiente, cai para Tavily, com
         o DeepSeek sintetizando
         **e citando a fonte de cada número**.
      A resposta final indica qual das duas fontes foi usada e só sugere uma
      faixa quando houver duas fontes independentes.
- [x] Configurar Tavily como fallback de busca salarial.
- [x] Endpoint na API (FastAPI) para cada etapa do wizard (upload, próxima
      pergunta, salvar resposta, resultado final).
- [x] Tela no painel Next.js: aviso de processamento externo, upload de
      currículo, fluxo de perguntas uma a
      uma (ou em blocos), tela final com estimativa salarial e fontes,
      confirmação antes de salvar o `Perfil`.
      A revisão exibe os fatos extraídos, exige decisão individual para cada
      gap sugerido, mostra as evidências salariais e permite ajustar mínimo e
      máximo antes da ativação.
- [x] Salvar wizard abandonado como perfil `rascunho` inativo, sem discovery,
      scoring ou submission.
- [x] Garantir que nenhum gap conhecido entra no perfil sem confirmação
      explícita da pessoa (a IA só sugere, nunca decide).
- [ ] Testes: `resume_parser` e `question_generator` com currículos reais
      (os dois já disponíveis: Kauan e Bianca) como fixtures; mock da API de
      busca para `salary_researcher` em CI (sem custo real por teste).
      O fluxo de gaps sugeridos já possui teste de integração com adaptadores
      externos simulados. A resposta Tavily também está simulada em CI, com
      casos de duas fontes independentes e domínio duplicado; os currículos
      reais ainda pendem.

## Bloqueios e decisões pendentes

- Custo por onboarding (chamadas DeepSeek + Tavily) não avaliado — pode
  limitar quantas perguntas o wizard realmente faz na prática.
- Depende da Fase 1 (schema de `Perfil` e `Vaga`), da Fase 7 (API) e da Fase 8
  (painel). A ausência de histórico de vagas não bloqueia o wizard: Tavily é o
  fallback para a pesquisa salarial.

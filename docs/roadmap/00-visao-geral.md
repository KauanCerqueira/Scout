# Roadmap geral — Projeto Scout

Este arquivo é o board principal. Cada linha aponta para um roadmap detalhado.
Cada roadmap detalhado tem suas próprias tarefas, com status.

Convenção de status: `Não iniciado` / `Em andamento` / `Bloqueado` / `Concluído`.

## Roadmaps por área

| # | Fase | Roadmap | Status | Depende de |
|---|---|---|---|---|
| 1 | Camada de dados (models + db) | [01-camada-de-dados.md](01-camada-de-dados.md) | Concluído | — |
| 2 | Fit-scoring | [02-fit-scoring.md](02-fit-scoring.md) | Concluído | Camada de dados |
| 3 | Camada de segurança (safety) | [03-safety.md](03-safety.md) | Concluído | Camada de dados |
| 4 | Discovery (crawlers) | [04-discovery.md](04-discovery.md) | Em validação | Perfil ativo, safety |
| 5 | Generator (currículo + respostas) | [05-generator.md](05-generator.md) | Concluído | Camada de dados, fit-scoring |
| 6 | Submission | [06-submission.md](06-submission.md) | Em andamento | Safety, discovery, generator |
| 7 | API (FastAPI) | [07-api.md](07-api.md) | Concluído | Camada de dados, safety |
| 8 | Painel web (Next.js) | [08-painel-web.md](08-painel-web.md) | Em andamento | API |
| 9 | Bot Telegram (posterior ao MVP) | [09-bot-telegram.md](09-bot-telegram.md) | Posterior ao MVP | API |
| 10 | Validação multi-fonte | [10-expansao-multi-fonte.md](10-expansao-multi-fonte.md) | Aguardando contas/teste real | Discovery, submission |
| 11 | Onboarding de perfil assistido por IA | [11-onboarding-ia.md](11-onboarding-ia.md) | Em andamento | Camada de dados, API, painel |
| 12 | Transição para SaaS low ticket | [12-saas-low-ticket.md](12-saas-low-ticket.md) | Não iniciado | Loops 1–6 estabilizados, decisão de produto |

## Ordem de entrega

As áreas acima não são uma sequência rígida. A ordem de implementação e os
critérios de saída de cada loop estão em
[12-loops-de-entrega.md](12-loops-de-entrega.md). Um loop só avança quando
suas tarefas e seus testes estiverem concluídos.

## Marco de "primeira vaga automática ponta a ponta"

O critério de sucesso do MVP: uma vaga real de qualquer fonte habilitada
percorre discovery → scoring → generator → submission, respeitando kill
switch, modo de candidatura e teto diário **do perfil usado**, e aparece no
log de auditoria daquele perfil. O MVP suporta os seis conectores previstos
(Gupy, Kenoby, InHire, Indeed, Catho e Vagas.com); cada um só é ativado para
um perfil quando a respectiva conta estiver configurada. API e painel podem
começar em paralelo assim que a Fase 1 estiver de pé. O bot Telegram é
posterior ao MVP.

## Multi-perfil (decisão registrada, afeta todas as fases)

Scout suporta múltiplos perfis (qualquer profissão) numa única instância,
operados por um único usuário, sem login. Isso está fechado desde a Fase 1
(schema de dados com `perfil_id` em toda entidade relevante) e propagado por
todas as fases seguintes. Ver
[docs/adr/0004-multi-perfil.md](../adr/0004-multi-perfil.md) e
[docs/context/profile/context.md](../context/profile/context.md).

## IA no projeto

Além do fit-scoring (lógica determinística, ver
[docs/context/scoring/context.md](../context/scoring/context.md)), o projeto
usa a API do DeepSeek para o wizard de onboarding de perfil (Fase 11) —
extração de currículo, geração de perguntas personalizadas, e síntese de
pesquisa salarial. A pesquisa salarial prioriza o histórico real de `Vaga`
já coletado pelo próprio Scout (sem custo, sem risco de alucinação) e só cai
para busca na web com fontes citadas quando não houver dado suficiente. Ver
[docs/context/onboarding/context.md](../context/onboarding/context.md) e
[docs/adr/0005-onboarding-ia-deepseek.md](../adr/0005-onboarding-ia-deepseek.md).
Nenhuma estimativa (salarial ou de gap) gerada por IA entra no perfil sem
confirmação explícita da pessoa.

## Operação do MVP

- Mercado-alvo: Brasil, com valores monetários em BRL.
- Discovery: uma execução diária por perfil ativo.
- Ambiente: máquina Windows local; Redis executa no WSL. Docker não é
  necessário.
- Controles padrão por perfil: score de automação `70/100` e teto de 10
  candidaturas automáticas por dia. Ambos podem ser alterados no perfil.

## Fora de escopo (registrado para não esquecer, não para fazer)

- Qualquer automação de login ou candidatura no LinkedIn.
- Qualquer tentativa de contornar CAPTCHA ou verificação de bot.
- Fabricar ou inflar experiência/competência em qualquer material gerado.

## Próxima macrofase: SaaS low ticket

Depois da base local do MVP, o próximo ciclo do produto deixa de assumir uma
única máquina confiável e passa a tratar Scout como software hospedado,
multi-tenant e self-serve. Essa macrofase não substitui as regras duras do
produto; ela muda empacotamento, operação e persistência.

Direção aprovada para planejamento:

- Autenticação passa a ser requisito. O modelo "sem login" valeu só para a
  operação local do MVP.
- PostgreSQL substitui SQLite como store principal da oferta SaaS.
- Isolamento deixa de ser apenas por `perfil_id` e passa a incluir
  `account_id` ou tenant equivalente em toda entidade sensível.
- Billing inicial deve priorizar assinatura mensal simples com limites
  inclusos; créditos podem existir como métrica interna de consumo ou add-on,
  não como narrativa principal da oferta.
- Credenciais de plataforma deixam de depender de `keyring` local e passam a
  exigir armazenamento seguro compatível com ambiente hospedado.
- Observabilidade, rate limiting, trilha de auditoria por conta e política de
  retenção/LGPD passam a ser partes do escopo, não detalhes operacionais.

## Como usar este board

1. Ao começar um loop, atualize seu status em `12-loops-de-entrega.md`.
2. Cada roadmap detalhado tem uma lista de tarefas com checkbox. Marque ao
   concluir.
3. Pontos em aberto/decisões pendentes de uma área ficam registrados no próprio
   roadmap da fase, na seção "Bloqueios e decisões pendentes".
4. Contexto de domínio (regras de negócio, detalhes por plataforma, etc.) não
   fica aqui — fica em `docs/context/`. O roadmap referencia o contexto, não o
   duplica.

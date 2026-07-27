# Roadmap — Redesign do painel para clareza e ativação

Status: **Implementado — Parte 2 orientada a discovery sob demanda**

Contexto relacionado:

- [docs/context/panel/context.md](../context/panel/context.md)
- [docs/context/panel/frontend-saas-low-ticket.md](../context/panel/frontend-saas-low-ticket.md)
- [docs/roadmap/08-painel-web.md](08-painel-web.md)
- [docs/roadmap/12-saas-low-ticket.md](12-saas-low-ticket.md)

## Decisão de produto — Parte 2

A primeira versão deste roadmap tratava a análise manual de uma vaga como ação
principal. Essa direção foi substituída após revisão do produto.

O centro do Scout agora é:

> iniciar uma rodada de busca, avaliar as vagas encontradas e apresentar as
> oportunidades que merecem o tempo do usuário.

A análise de uma vaga encontrada no LinkedIn continua disponível, mas como
fluxo secundário dentro de `Oportunidades`. Não existe busca agendada por
horário: cada rodada é iniciada explicitamente pelo botão `Buscar vagas agora`.

Arquitetura implementada:

- `Hoje`: estado e comando da busca, resumo e pendências;
- `Oportunidades`: vagas encontradas e priorizadas;
- detalhe da oportunidade: decisão, evidências e próximo passo;
- `Candidaturas`: acompanhamento por estado e fila de decisões;
- `Perfil de busca`: critérios usados pelo discovery;
- `Configurações`: permissões, fontes, segurança e atividade técnica.

Em caso de conflito, esta seção substitui as decisões da versão inicial abaixo.

## Objetivo

Transformar o painel atual de um conjunto de módulos operacionais em uma
experiência que conduz cada pessoa à próxima ação de maior valor.

O painel deve responder, em poucos segundos:

1. o que precisa da minha atenção;
2. qual é a melhor ação agora;
3. como essa ação aproxima minha candidatura de um resultado útil.

O principal comportamento de ativação será:

> executar a primeira busca e abrir uma oportunidade avaliada pelo Scout.

## Resultado esperado

Ao abrir o produto com um perfil ativo, a pessoa não deve encontrar um formulário
de configuração como destino padrão. Ela deve encontrar uma tela `Hoje` com uma
ação dominante, contexto suficiente e um caminho curto até o primeiro valor.

O redesign será considerado bem-sucedido quando:

- a ação principal estiver disponível no primeiro viewport;
- não for necessário trocar de aba para iniciar a análise de uma vaga;
- configurações e telemetria não competirem com a tarefa principal;
- estados de atenção vierem acompanhados de uma ação de resolução;
- o primeiro resultado conduzir naturalmente à geração de material;
- pessoas não técnicas entenderem o próximo passo sem conhecer a arquitetura do
  Scout.

## Diagnóstico da tela atual

### 1. O destino padrão contradiz o valor central

O painel abre em `Identidade`, embora a própria interface recomende analisar uma
vaga real. Esse default posiciona o Scout como editor de perfil, não como copiloto
de candidatura.

### 2. A ação principal é apenas um atalho para outra área

O card `Próxima ação` identifica corretamente o comportamento desejado, mas exige
um clique para trocar de seção antes de o trabalho começar. A pessoa ainda precisa
entender a navegação, encontrar os campos e iniciar a avaliação.

### 3. A hierarquia organiza módulos, mas não dirige comportamento

Quatro indicadores, dois cards de resumo, cinco abas, criação de perfil e edição
completa de identidade aparecem simultaneamente. Funções de valor, manutenção e
auditoria recebem peso visual semelhante.

### 4. O status mostra dados sem dizer o que fazer

`0 de 10`, `0 pendentes` e `Automação ativa` ocupam a área mais valiosa mesmo
quando não exigem decisão. Quando tudo está normal, a interface deveria comprimir
essa informação. Quando algo exige atenção, deveria mostrar a ação corretiva ao
lado.

### 5. O progresso do teste não é perceptível

`Teste inicial em andamento` descreve um estado, mas não mostra o que já foi
concluído, o que falta ou qual resultado encerra o teste.

### 6. A criação de outro perfil compete com o uso diário

O bloco permanente `Novo perfil por currículo` ocupa grande parte da lateral
mesmo quando um perfil já está ativo. É uma ação ocasional com destaque contínuo.

### 7. O cabeçalho usa espaço para contexto interno

`Painel web · candidaturas com mais clareza` e `Ver landing` não ajudam a pessoa
a concluir uma candidatura. O cabeçalho deve identificar o perfil, o contexto
atual e ações globais úteis.

### 8. O resumo do perfil replica dados, mas oferece pouco insight

Nome, cargos-alvo, faixa salarial e plano aparecem em um card grande. Esses dados
são importantes como contexto, mas não justificam competir com a análise da vaga.

## Princípios RCD aplicados

### Neutralidade é omissão

Uma interface que não escolhe a direção transfere a decisão para o usuário. A
home deve ter uma ação dominante, não um conjunto neutro de caminhos equivalentes.

Fonte: [The 9 principles of Revenue-Centric Design](https://x.com/richardrx/status/2051672248348479691).

### O default é uma decisão do produto

O destino inicial deverá ser `Hoje`, e não `Identidade`. Configurações continuam
acessíveis, mas deixam de definir a primeira impressão do produto.

### Valor antes de configuração

A pessoa deve iniciar uma análise antes de lidar novamente com detalhes do perfil,
plataformas ou automação, exceto quando algum desses itens bloquear o resultado.

### Time to Value

O caminho entre abrir o painel e iniciar uma avaliação deve ser reduzido por
reordenação e remoção de etapas, sem depender inicialmente de novas capacidades
do motor.

Fonte: [Cut time-to-value by reorder and removal](https://x.com/richardrx/status/2037583944283996418).

### Hierarquia de atenção

A funcionalidade que entrega e demonstra valor deve receber maior peso visual.
Recursos de retenção e segurança aparecem quando forem relevantes; manutenção
fica em segundo plano.

Fonte: [Design the attention hierarchy to direct behavior](https://x.com/richardrx/status/2039399756452057159).

### Teste do “e daí?”

Cada número ou estado exibido deve responder:

- o que isso significa para mim;
- preciso agir;
- qual ação resolve ou avança esse estado.

Fonte: [Make the dashboard answer “what do I do now?”](https://x.com/richardrx/status/2022255404743381289).

### Efeito Zeigarnik e progresso iniciado

O trial deve ser apresentado como uma sequência curta e fechável:

1. perfil entendido;
2. primeira vaga analisada;
3. primeiro material gerado.

O primeiro passo já aparece concluído quando o perfil foi confirmado.

Fonte: [Design onboarding as a behavioral trigger](https://x.com/richardrx/status/2053878928494690414).

### Peak-end rule

A primeira avaliação concluída deve ser tratada como momento de ativação. O
produto deve demonstrar progresso e oferecer uma continuação inequívoca, não
apenas imprimir uma pontuação.

Fonte: [Celebrate the activation moment](https://x.com/richardrx/status/2040415841628651689).

### Swiss Knife filter

Toda área existente continua disponível, mas não precisa permanecer visível na
home. Perfil, plataformas, segurança e auditoria devem pagar o custo cognitivo de
ocupar navegação primária.

Fonte: [Compute your Swiss Knife Index](https://x.com/richardrx/status/2057124008445796659).

## Visão da experiência-alvo

### Proposta da tela `Hoje`

A home será uma superfície de ação, não um inventário do sistema.

Ordem de leitura:

1. saudação e contexto do perfil;
2. ação principal para analisar uma vaga;
3. progresso da primeira experiência;
4. itens que exigem atenção;
5. trabalho recente ou continuidade, quando houver;
6. estado operacional compacto.

### Wireframe conceitual

```text
┌──────────────────────────────────────────────────────────────────┐
│ Scout       Hoje   Vagas   Candidaturas            Kauan ▾       │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│ Bom dia, Kauan.                                                  │
│ Descubra se esta vaga vale o seu tempo.                          │
│                                                                  │
│ ┌──────────────────────────────────────────────────────────────┐ │
│ │ Título da vaga                                              │ │
│ │ Descrição da vaga                                           │ │
│ │                                        Analisar esta vaga → │ │
│ └──────────────────────────────────────────────────────────────┘ │
│                                                                  │
│ Seu primeiro resultado                                          │
│ ✓ Perfil criado  →  ○ Analisar vaga  →  ○ Gerar material        │
│                                                                  │
│ Precisa da sua atenção                                          │
│ Somente itens acionáveis; seção ausente quando não houver itens. │
│                                                                  │
│ Scout operando normalmente · Automação ativa                    │
└──────────────────────────────────────────────────────────────────┘
```

O wireframe representa hierarquia e fluxo. Não fixa ainda layout final, estilo,
grid, iconografia ou motion.

## Arquitetura de informação proposta

### Navegação primária

1. **Hoje**
   - próxima ação;
   - progresso do primeiro valor;
   - pendências acionáveis;
   - continuidade do trabalho recente.
2. **Vagas**
   - analisar vaga;
   - avaliações recentes;
   - materiais vinculados à vaga.
3. **Candidaturas**
   - fila manual;
   - envios;
   - estados e intervenções necessárias.
4. **Configurações**
   - perfil;
   - segurança e automação;
   - plataformas;
   - plano e uso;
   - auditoria.

### Regra de visibilidade

- Navegação primária terá no máximo quatro destinos.
- `Auditoria` não será destino primário.
- `Adicionar perfil` ficará no seletor de perfil ou menu da conta.
- `Ver landing` sairá do cabeçalho autenticado.
- Alertas poderão abrir diretamente a configuração ou decisão correspondente.

### Limitação técnica conhecida

O backend atual não oferece uma listagem dedicada de avaliações/vagas recentes
nem uma visão consolidada de candidaturas.

Portanto:

- a primeira entrega de `Hoje` pode usar apenas a avaliação presente na sessão;
- histórico persistente de vagas e uma área completa de `Candidaturas` exigem
  endpoints e modelos adicionais;
- esses incrementos não devem ser apresentados como prontos durante a
  reformulação visual inicial.

## Estados obrigatórios da tela `Hoje`

### Estado A — Perfil confirmado, nenhuma vaga analisada

Objetivo: iniciar a primeira avaliação.

Elementos:

- título orientado a resultado;
- campos de título e descrição da vaga;
- CTA único `Analisar esta vaga`;
- progresso `Perfil criado` concluído;
- nenhuma telemetria vazia em destaque.

### Estado B — Avaliação em andamento

Objetivo: preservar confiança durante processamento.

Elementos:

- confirmação de que a vaga foi recebida;
- indicador de progresso;
- explicação curta do que está sendo analisado;
- preservação do texto enviado;
- prevenção de envio duplicado.

### Estado C — Primeira avaliação concluída

Objetivo: entregar o aha moment e avançar para material.

Ordem:

1. classificação verbal do fit;
2. pontuação como apoio;
3. oportunidades principais;
4. riscos e gaps;
5. o que melhorar;
6. CTA `Gerar meus materiais para esta vaga`.

### Estado D — Material gerado

Objetivo: celebrar ativação e oferecer continuidade.

Elementos:

- confirmação proporcional ao esforço;
- indicação clara do que foi criado;
- ações para visualizar ou baixar;
- próximo passo para revisar ou seguir com a candidatura;
- progresso inicial concluído.

### Estado E — Usuário recorrente

Objetivo: retomar trabalho sem reconstruir contexto.

Elementos:

- vaga atual ou última ação relevante;
- pendências acionáveis;
- acesso rápido a nova análise;
- status operacional comprimido.

### Estado F — Automação pausada, fila pendente ou erro operacional

Objetivo: permitir diagnóstico e resolução.

Elementos:

- linguagem humana;
- impacto concreto;
- CTA ao lado do estado;
- acesso a detalhe sob demanda;
- prioridade acima de telemetria informativa.

## Direção visual

### Conceito

`Instrumento pessoal premium`: calmo, preciso e humano.

### Características

- visual claro e quente;
- geometria coerente com a marca Scout;
- hierarquia por escala, posição e espaço;
- poucas superfícies concorrentes;
- indigo reservado para ação e seleção;
- verde reservado para confirmação;
- amber reservado para atenção humana;
- status operacionais progressivamente revelados;
- motion curto e funcional no momento de resultado;
- linguagem prática, acolhedora e sem jargão técnico.

### O que remover da home

- formulário completo de identidade;
- upload permanente para criar outro perfil;
- quatro métricas com o mesmo peso;
- cinco abas horizontais equivalentes;
- `Ver landing`;
- plano e consumo em card de destaque;
- cards sem decisão ou insight associado.

## Roadmap de implementação

### Fase 0 — Aprovação da direção

Status: **Atual**

- [ ] Revisar este diagnóstico.
- [ ] Aprovar a ação dominante da home.
- [ ] Aprovar a arquitetura de informação proposta.
- [ ] Aprovar a direção visual.
- [ ] Decidir o escopo inicial de histórico de vagas e candidaturas.
- [ ] Congelar a implementação até essas decisões estarem registradas.

Saída:

- roadmap aprovado;
- decisões abertas encerradas;
- escopo v1 fechado.

### Fase 1 — Contrato da experiência

- [ ] Definir o evento de ativação:
      `primeira vaga avaliada + primeiro material gerado`.
- [ ] Definir a jornada principal em estados, do perfil confirmado ao material.
- [ ] Fechar a copy dos estados A–F.
- [ ] Definir quais informações permanecem na home e quais migram para
      configurações.
- [ ] Definir comportamento quando não houver perfil, API ou dados suficientes.
- [ ] Definir responsividade antes da composição visual final.

Critério de aceite:

- cada estado tem uma ação primária;
- nenhuma ação primária depende de descobrir uma aba;
- nenhuma copy promete capacidade inexistente.

### Fase 2 — Novo shell e navegação

- [ ] Substituir o contexto `Painel web · candidaturas com mais clareza` por
      contexto do perfil e da tarefa.
- [ ] Remover `Ver landing` do shell de produto.
- [ ] Criar navegação com no máximo quatro destinos.
- [ ] Mover criação de perfil para o seletor de perfil.
- [ ] Agrupar perfil, segurança, plataformas, plano e auditoria em
      `Configurações`.
- [ ] Preservar deep links ou estado de navegação quando aplicável.

Critério de aceite:

- o shell comunica produto, perfil e localização atual;
- configurações continuam encontráveis;
- nenhuma ação ocasional compete permanentemente com a ação principal.

### Fase 3 — Home `Hoje`

- [ ] Criar `Hoje` como destino padrão de perfil ativo.
- [ ] Incorporar título e descrição da vaga na primeira superfície.
- [ ] Permitir iniciar a análise sem trocar de seção.
- [ ] Criar progresso de ativação em três passos.
- [ ] Criar região condicional `Precisa da sua atenção`.
- [ ] Comprimir status normal em uma única linha.
- [ ] Criar estados de carregamento, vazio, sucesso e erro.

Critério de aceite:

- `Analisar esta vaga` está visível no primeiro viewport em desktop;
- a pessoa inicia a avaliação em uma única decisão principal;
- fila vazia e contadores zerados não ocupam blocos de destaque;
- ações de atenção levam diretamente à resolução.

### Fase 4 — Resultado e momento de ativação

- [ ] Reordenar o resultado para classificação, oportunidades, riscos e ação.
- [ ] Manter score numérico como evidência secundária.
- [ ] Destacar o CTA `Gerar meus materiais para esta vaga`.
- [ ] Criar transição visual curta para a conclusão da primeira análise.
- [ ] Criar estado de material gerado com ações concretas.
- [ ] Atualizar o progresso de ativação sem recarregar o contexto.

Critério de aceite:

- o resultado responde `vale seguir?`, `por quê?` e `o que faço agora?`;
- oportunidades e riscos são compreensíveis sem interpretar códigos internos;
- a geração de material é a continuação visualmente dominante.

### Fase 5 — Áreas secundárias e estados operacionais

- [ ] Reestruturar fila manual como área de ação, não tabela passiva.
- [ ] Mostrar automação, teto e plataformas somente no contexto apropriado.
- [ ] Levar alertas da home ao controle correspondente.
- [ ] Mover auditoria para configuração ou detalhe avançado.
- [ ] Preservar confirmações para ações irreversíveis.
- [ ] Revisar empty states para sempre incluir direção.

Critério de aceite:

- cada estado anormal oferece recuperação;
- configurações não roubam atenção da home;
- recursos existentes permanecem acessíveis.

### Fase 6 — Persistência e histórico

Esta fase depende de decisão de escopo.

- [ ] Definir se avaliações manuais serão persistidas como coleção navegável.
- [ ] Criar endpoint para listar vagas/avaliações por perfil, se aprovado.
- [ ] Definir vínculo entre avaliação, materiais e candidatura.
- [ ] Criar endpoint ou projeção consolidada de candidaturas, se aprovado.
- [ ] Implementar `Vagas recentes` somente após existir fonte persistente.
- [ ] Implementar retomada confiável após reload.

Critério de aceite:

- nenhum histórico é simulado no frontend;
- toda continuidade exibida sobrevive a reload;
- dados permanecem isolados por perfil.

### Fase 7 — Responsividade, acessibilidade e robustez

- [ ] Validar desktop, tablet e mobile.
- [ ] Garantir ordem de foco coerente com a hierarquia visual.
- [ ] Garantir labels persistentes e estados anunciados.
- [ ] Garantir targets de toque adequados.
- [ ] Preservar formulários e resultados após erros recuperáveis.
- [ ] Validar textos longos, profissões extensas e múltiplos cargos-alvo.
- [ ] Validar contraste e estados que não dependam apenas de cor.

Critério de aceite:

- o fluxo principal pode ser concluído por teclado;
- a ação principal continua visível e compreensível em viewport estreito;
- textos reais dos perfis Kauan e Bianca não quebram a composição.

### Fase 8 — Validação orientada a comportamento

- [ ] Registrar eventos mínimos do funil.
- [ ] Executar testes qualitativos com os perfis reais.
- [ ] Comparar jornada prevista com jornada observada.
- [ ] Priorizar correções por abandono e hesitação, não preferência estética.
- [ ] Só expandir o redesign após validar o primeiro fluxo.

Sem volume suficiente, não executar A/B test subdimensionado. Preferir observação
qualitativa e comparação antes/depois com tarefas idênticas.

Fonte: [Don’t bet your product on an underpowered A/B test](https://x.com/richardrx/status/2061463480868229189).

## Métricas

### Métrica principal

**Taxa de ativação**

```text
perfis que geraram o primeiro material para uma vaga
÷
perfis que concluíram o onboarding
```

### Métricas de suporte

- tempo entre abrir `Hoje` e iniciar a primeira análise;
- tempo entre concluir perfil e receber a primeira avaliação;
- conversão de avaliação concluída para geração de material;
- abandono antes de iniciar a avaliação;
- retorno D1 e D7 após a primeira avaliação;
- quantidade de cliques até iniciar análise;
- taxa de resolução de itens em `Precisa da sua atenção`;
- uso das áreas secundárias por perfil.

### Eventos mínimos propostos

- `workspace_today_viewed`;
- `job_analysis_started`;
- `job_analysis_completed`;
- `materials_generation_started`;
- `materials_generation_completed`;
- `attention_item_opened`;
- `attention_item_resolved`;
- `settings_opened`.

Para a instalação local, esses eventos podem começar como auditoria interna sem
serviço externo. A estratégia de analytics hospedada pertence à transição SaaS.

## Hipóteses de validação

### H1 — Ação direta reduz TTV

Se os campos de vaga estiverem na home, então o tempo e os cliques até a primeira
avaliação serão menores do que no fluxo por abas.

### H2 — Status condicional reduz carga cognitiva

Se estados normais forem comprimidos e apenas pendências ganharem destaque, então
a pessoa identificará mais rapidamente o que exige ação.

### H3 — Progresso aumenta conclusão

Se o perfil confirmado aparecer como etapa já concluída e a jornada terminar em
material gerado, então mais pessoas completarão o primeiro valor.

### H4 — Configurações agrupadas aumentam clareza sem perder encontrabilidade

Se identidade, plataformas, segurança e auditoria forem agrupadas, então a ação
principal ganhará destaque sem impedir manutenção do perfil.

## Impacto técnico previsto

### Frontend

Arquivos provavelmente afetados:

- `panel/app/page.tsx`;
- `panel/app/globals.css`;
- `panel/app/components/Sidebar.tsx`;
- `panel/app/components/StatusStrip.tsx`;
- `panel/app/components/ManualJobCard.tsx`;
- novos componentes para `Hoje`, navegação e progresso;
- testes de interação do painel.

Direção de refatoração:

- reduzir responsabilidade concentrada em `page.tsx`;
- modelar estados da home explicitamente;
- separar navegação, atenção, análise e resultado;
- reutilizar serviços e regras atuais sem duplicar lógica.

### Backend

Não é necessário para a primeira reorganização:

- usar título e descrição da vaga;
- avaliar vaga;
- gerar material;
- consultar segurança e fila manual.

Será necessário para continuidade persistente:

- listar avaliações/vagas por perfil;
- recuperar materiais por avaliação;
- consolidar candidaturas e seus estados;
- retomar contexto após reload.

## Fora de escopo da primeira entrega

- parsing automático de link de vaga sem suporte confirmado;
- automação de LinkedIn;
- billing completo;
- autenticação SaaS real;
- histórico fictício no frontend;
- novos gráficos sem decisão associada;
- redesign da landing pública;
- alteração das regras de scoring ou segurança.

## Riscos

### Reaprender navegação

Usuários atuais podem estranhar a mudança. Mitigação: preservar nomes claros,
manter configurações encontráveis e validar com Kauan e Bianca.

### Prometer mais do que a API entrega

Vagas recentes e candidaturas consolidadas dependem de persistência adicional.
Mitigação: separar explicitamente Fase 3 de Fase 6.

### Transformar progresso em burocracia

O checklist pode virar mais uma obrigação. Mitigação: limitar a três etapas que
entregam valor e nunca incluir tarefas administrativas.

### Exagerar celebração

Motion excessivo pode reduzir confiança. Mitigação: usar uma transição curta,
proporcional ao esforço e respeitar redução de movimento.

### Redesign cosmético sem mudança de comportamento

Uma nova aparência pode preservar o mesmo fluxo disperso. Mitigação: aprovar
primeiro arquitetura, estados, ação dominante e métricas; estilização vem depois.

## Decisões para aprovação

### D1 — Ação dominante

Recomendação:

> `Analisar esta vaga` com título e descrição diretamente em `Hoje`.

Alternativa:

- manter card que direciona para `Vagas`, com menor ganho de TTV.

### D2 — Navegação

Recomendação:

> `Hoje`, `Vagas`, `Candidaturas`, `Configurações`.

Alternativa enxuta para a primeira entrega:

> `Hoje`, `Vaga`, `Configurações`, mantendo candidaturas dentro de `Hoje`.

### D3 — Histórico persistente

Recomendação:

> implementar após validar a nova home com o fluxo atual.

Alternativa:

- incluir endpoints de histórico na primeira entrega, aumentando escopo.

### D4 — Direção visual

Recomendação:

> instrumento pessoal premium: calmo, claro, preciso e humano.

Alternativas:

- mais editorial e expressivo;
- mais operacional e denso.

### D5 — Status operacional

Recomendação:

> uma linha compacta quando tudo estiver normal; card acionável quando houver
> pendência.

Alternativa:

- manter os quatro indicadores permanentes.

## Ordem recomendada para aprovação

1. D1 — ação dominante;
2. D2 — navegação;
3. D5 — status;
4. D4 — direção visual;
5. D3 — histórico persistente.

Depois dessas decisões, a implementação pode começar pelas Fases 1–4, mantendo
Fases 5–8 como expansão e validação.

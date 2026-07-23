# Frontend web — transição do Scout para SaaS low ticket

Status: **Direção aprovada para planejamento**

## Propósito deste documento

Registrar a estrutura do frontend web inicial do Scout SaaS antes da
implementação visual e técnica. Este documento existe para alinhar conversão,
ativação e UX do produto.

## Tese principal

O Scout não deve abrir a experiência SaaS como "painel com login". O frontend
inicial deve ser um funil web:

1. convencer;
2. capturar intenção com o currículo;
3. pedir cadastro no momento de maior motivação;
4. entregar valor real rapidamente;
5. só então abrir o produto.

## Posicionamento recomendado

Promessa-base a iterar:

> Encontre vagas com mais fit e gere candidaturas melhores, sem inventar
> experiência.

Leitura operacional dessa promessa:

- Scout não compete como bot genérico de candidatura em massa.
- Scout compete como copiloto de candidatura honesta e segura.
- O diferencial precisa aparecer antes da pessoa entender a arquitetura do
  sistema.

## ICP inicial

Profissionais em busca de emprego, de múltiplos nichos, desde que atuem dentro
das plataformas suportadas pelo Scout no MVP e na expansão imediata do produto.

Consequências para o frontend:

- evitar linguagem focada só em tecnologia;
- evitar exemplos que pareçam exclusivos para desenvolvedores;
- priorizar clareza de benefício e segurança sobre jargão.

## Objetivo principal do frontend fase 1

Converter visitante em cadastro e levar esse novo usuário até um momento de
valor real perceptível.

## Aha moment recomendado

O usuário percebe que:

- o Scout entendeu seu perfil;
- sugeriu cargos coerentes;
- mostrou uma primeira leitura útil de faixa salarial;
- avaliou uma vaga real com honestidade;
- pode ajudá-lo sem inventar experiência ou perder controle.

## Arquitetura de telas recomendada

### 1. Landing pública

Objetivo:

- passar no teste de 5 segundos;
- gerar confiança;
- mover o visitante para o envio do currículo.

Blocos recomendados:

- hero com dor + resultado;
- CTA principal `Testar com currículo`;
- explicação curta de como funciona em 3 etapas logo após a hero;
- prova visual do resultado antes de aprofundar dores e objeções;
- seção de guardrails e honestidade;
- pricing simples antes do FAQ;
- FAQ curta para objeções.

### 2. Upload de currículo

Objetivo:

- remover fricção administrativa;
- iniciar a experiência com o menor esforço possível.

Decisão já tomada:

- pedir apenas o currículo nesta etapa;
- não pedir vaga, nome ou cadastro antes do upload.

### 3. Processamento e captura de cadastro

Objetivo:

- transformar interesse em comprometimento.

Decisão já tomada:

- nome, email e senha entram depois do envio do currículo;
- o framing deve ser "crie sua conta para liberar sua análise e salvar seu
  perfil", nunca uma barreira fria de autenticação.

Requisito de UX:

- o usuário precisa perceber que a análise está em progresso real;
- o cadastro não pode parecer isca para captura de lead.

### 4. Primeiro valor

Objetivo:

- entregar o aha moment rápido.

Conteúdo mínimo recomendado:

- perfil entendido;
- cargos sugeridos;
- faixa salarial inicial;
- primeira vaga real avaliada;
- recomendação clara de próximo passo.

Decisão já tomada:

- a primeira experiência deve usar uma vaga real, não uma vaga exemplo.

### 5. Shell mínimo pós-ativação

Objetivo:

- manter momentum depois do primeiro valor.

Conteúdo inicial recomendado:

- vaga atual analisada como primeiro bloco;
- próximo CTA principal ligado a essa vaga;
- status resumido do perfil;
- progresso do trial por uso em modo discreto;
- acesso básico a perfil, vagas, materiais e plano/uso.

Anti-meta:

- não abrir com dashboard vazio;
- não despejar módulos operacionais secundários logo após o cadastro.

## Trial e monetização no frontend

Direção aprovada:

- landing com pricing visível, leve e simples;
- trial por uso inicial, não por tempo;
- comunicação de valor antes de plano avançado.

Recomendação atual:

- testar um plano principal simples antes de introduzir múltiplos tiers;
- evitar freemium aberto;
- usar o trial para liberar a primeira experiência de valor sem obrigar compra
  imediata.

### Decisões finais orientadas por RCD

Com base nos princípios de Revenue-Centric Design, o frontend inicial deve
assumir:

- **headline clara antes de criativa:** clareza vence ambição literária para
  tráfego amplo e frio;
- **copy curta em "Como funciona":** escaneável, sem parágrafos longos;
- **honestidade como pilar principal de guardrail:** segurança entra junto, mas
  a promessa central é não inventar experiência nem empurrar candidatura ruim;
- **pricing simples com um plano principal:** usar o rótulo funcional
  `Plano mensal` no início, sem forçar arquitetura Good-Better-Best antes de
  validar uso e ICP pagante;
- **trial por uso, não por calendário:** a cobrança deve acontecer depois da
  primeira experiência real de valor, não por contagem arbitrária de dias;
- **sem freemium aberto:** o custo operacional e de IA torna freemium frágil
  cedo demais para o contexto atual do Scout;
- **plano e consumo discretos no shell:** monetização aparece, mas não rouba a
  atenção da ativação;
- **FAQ abrindo pela objeção de confiança:** "o Scout inventa experiência ou
  altera meu currículo?" deve vir antes de preço e detalhes operacionais.

## Estrutura final recomendada da landing

1. Hero clara com dor principal, subheadline, CTA principal e CTA secundário.
2. Como funciona em 3 passos, com copy curta.
3. Prova visual do resultado: uma vaga em foco, outras ao fundo.
4. Guardrails: honestidade e segurança.
5. Pricing simples com trial por uso e plano mensal.
6. FAQ começando pela objeção de confiança.

## Estrutura final recomendada da tela de primeiro valor

1. Fit da vaga com nota numérica + classificação verbal.
2. Faixa salarial inicial.
3. Oportunidades principais da vaga para aquele perfil.
4. Riscos, gaps ou alertas relevantes.
5. O que melhorar para esta vaga.
6. CTA principal: gerar materiais ou continuar com esta vaga.

## Conteúdo recomendado do FAQ inicial

Ordem sugerida:

1. O Scout inventa experiência ou altera meu currículo?
2. Como o Scout decide se uma vaga faz sentido para mim?
3. O Scout envia candidatura automaticamente?
4. O que está incluído no teste inicial?
5. Quanto custa depois do teste?

## Decisões já tomadas

- Haverá landing pública.
- O CTA principal será `Testar com currículo`.
- O currículo entra antes do cadastro.
- O cadastro ocorre no meio do fluxo, não na entrada.
- O cadastro pedirá nome, email e senha.
- O pricing será mostrado antes, mas de forma leve.
- O trial será por uso inicial.
- O primeiro valor deve envolver uma vaga real.

## Sequência recomendada de trabalho

1. Fechar mapa de telas.
2. Fechar copy principal da landing e do onboarding.
3. Definir o estado exato da tela de primeiro valor.
4. Só depois partir para redesign e implementação visual.

## Questões ainda abertas

- Qual deve ser a primeira fonte de prova pública do produto sem fabricar
  validação?
- O trial por uso inicial deve liberar só uma vaga avaliada ou uma pequena
  sequência guiada até material pronto?
- O shell mínimo deve mostrar só a vaga atual ou já uma pequena fila das
  próximas oportunidades?

## Decisões adicionais de copy e ativação

### Dores prioritárias para a landing

O frontend deve explorar, em linguagem simples, três dores reais do mercado de
vagas no Brasil:

- a pessoa não sabe quanto pode pedir ou aceitar;
- a pessoa não sabe se o currículo está ajudando ou atrapalhando;
- a pessoa não sabe em quais vagas realmente vale a pena se candidatar.

Consequência para a hero:

- não abrir com arquitetura, IA ou automação;
- abrir com clareza de decisão, qualidade de candidatura e segurança.

### Dor principal da hero

Direção aprovada:

- a dor principal da hero deve ser: a pessoa não sabe em quais vagas realmente
  vale a pena se candidatar.

Consequência de copy:

- as outras duas dores entram como desdobramento dessa decisão principal:
  currículo e faixa salarial ajudam a responder se a vaga faz sentido.

### Forma da hero

Direção aprovada:

- hero curta e direta;
- com apoio visual forte já no primeiro viewport.
- headline priorizando clareza acima de efeito publicitário.

Consequência de UX:

- evitar bloco inicial longo ou excessivamente explicativo;
- o visual deve demonstrar resultado, não ornamentar a página.

### Escopo do teste inicial

Direção aprovada:

- o teste inicial deve liberar não só a análise, mas também a primeira geração
  de material.

Consequência de UX:

- a primeira experiência precisa terminar com algo concreto e aproveitável, não
  apenas com score ou diagnóstico.

### CTA da tela de primeiro valor

Direção aprovada:

- CTA principal recomendado: `Gerar meus materiais para esta vaga` ou, quando o
  material já estiver pronto no mesmo fluxo, `Continuar com esta vaga`.

### Linguagem principal do fluxo

Direção aprovada:

- usar `currículo` e `perfil`, nessa ordem lógica;
- o currículo entra como matéria-prima;
- o Scout transforma esse currículo em entendimento de perfil.

### Ordem do primeiro valor

Direção aprovada:

- mostrar primeiro o fit da vaga;
- mostrar depois o que melhorar na candidatura;
- manter o tom prático e acolhedor, com predominância do lado prático.

### Apoio visual da landing

Direção aprovada:

- a landing deve mostrar uma prévia do resultado, não o dashboard completo.
- a prévia deve destacar uma única vaga em foco, com indicação visual sutil de
  que existem outras oportunidades ao redor.

Elementos preferidos para essa prévia:

- fit da vaga;
- pontos do currículo/perfil;
- faixa salarial inicial;
- indicação de melhoria ou risco relevante.

### Forma de apresentar o fit

Direção aprovada:

- combinar pontuação numérica com classificação verbal;
- exibir oportunidades primeiro e riscos/gaps logo depois.

### Estrutura aprovada de "Como funciona"

Sequência-base aprovada:

1. Envie seu currículo.
2. Veja seu perfil e o fit da vaga.
3. Gere materiais melhores para se candidatar.

### Estrutura aprovada da tela de primeiro valor

Ordem-base aprovada:

1. fit da vaga;
2. oportunidades primeiro e riscos/gaps em seguida;
3. o que melhorar para esta vaga;
4. CTA principal para continuar ou gerar material.

### Exibição de plano e consumo

Direção aprovada:

- o shell mínimo deve mostrar plano e consumo de modo discreto, sem competir
  com o fluxo de ativação.

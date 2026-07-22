# ADR 0005 — Onboarding de perfil assistido por IA (DeepSeek + busca web)

Status: Aceito

## Contexto

Criar um `Perfil` manualmente (preencher gaps conhecidos, faixa salarial,
modelo de trabalho, mapear o currículo para o bloco `atributos`) é
trabalhoso e repetitivo, principalmente pensando em multi-perfil (qualquer
pessoa, qualquer profissão, ver
[docs/adr/0004-multi-perfil.md](0004-multi-perfil.md)). O usuário propôs um
wizard assistido por IA: sobe o currículo, a IA extrai e faz perguntas, e no
fim mostra uma estimativa de faixa salarial de mercado.

## Decisão

O onboarding de um novo perfil passa a ser um fluxo no painel web:
1. Upload do currículo `.docx` ou `.pdf`, após aviso visível de que o arquivo
   será processado pelas APIs externas do sistema.
2. Extração estruturada via API do DeepSeek.
3. Perguntas personalizadas geradas pelo DeepSeek para preencher o que o
   currículo não cobre (faixa salarial, modelo de trabalho, cargos-alvo,
   sugestão de gaps).
4. Pesquisa de faixa salarial em duas etapas: primeiro consulta o histórico
   de `Vaga` já coletado pelo próprio Scout (dado real, sem custo de API
   externa); só cai para a API Tavily quando
   esse histórico não tiver dado suficiente, com o DeepSeek sintetizando e
   **citando a fonte de cada número** nesse caso. A recomendação só existe
   quando houver pelo menos duas fontes independentes; caso contrário, o
   sistema pede o preenchimento manual da faixa.
5. A pessoa edita e confirma a faixa salarial recomendada antes do perfil ser
   salvo — a IA nunca decide
   sozinha um gap conhecido nem qualquer campo estruturado crítico para
   safety/scoring.

## Alternativas consideradas

- Estimativa salarial vindo só do conhecimento paramétrico do DeepSeek (sem
  busca real): rejeitado — viola a regra número um do projeto (nunca
  apresentar dado fabricado como fato). Um número de salário "lembrado" pelo
  modelo, sem fonte, é tão arriscado quanto uma competência fabricada.
- Estimativa salarial vindo só de busca na web (sem usar o histórico de
  `Vaga` do próprio Scout primeiro): descartado — ignoraria dado real e
  gratuito que o sistema já coleta, e adicionaria uma dependência externa
  paga logo no primeiro uso. A busca na web vira fallback, não caminho
  primário.
- Onboarding via CLI: descartado por ora — um questionário de até 50
  perguntas é mais confortável num fluxo visual no painel.

## Consequências

- Nova dependência externa: API do DeepSeek (custo por chamada).
- `Vaga` precisa guardar a faixa salarial informada na vaga (quando a
  plataforma divulgar), desde o schema da Fase 1 — é o que alimenta a fonte
  primária da pesquisa salarial.
- Dependência externa condicional: API Tavily, necessária só como fallback,
  porque o DeepSeek não navega a web sozinho e o histórico de `Vaga` pode
  não ter dado suficiente para perfis/áreas novas.
- As chaves dessas duas APIs são credenciais do sistema Scout (não por
  perfil), armazenadas no keyring separadas das credenciais de plataforma de
  candidatura.
- O wizard mantém perfis abandonados como `rascunho` inativo. Eles não entram
  em discovery, scoring ou submission até a confirmação final.

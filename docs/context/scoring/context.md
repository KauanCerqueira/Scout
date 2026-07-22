# Contexto — Fit-scoring

## Propósito

Decidir, para cada vaga descoberta, se ela é candidata à automação, deve ir
para revisão manual, ou deve ser descartada — **sempre em relação a um
perfil específico** (`perfil_id`). Uma mesma vaga pode ter avaliações
diferentes para perfis diferentes (ver
[docs/context/profile/context.md](../profile/context.md)). É o componente
mais sensível do projeto: erra aqui e o sistema fabrica experiência ou some
com uma vaga boa.

## Ordem de avaliação (importante, não trocar)

1. **Checagem de gap de fabricação primeiro.** Antes de calcular qualquer
   score, verificar se a vaga pede alguma competência da lista de gaps
   conhecidos daquele perfil de um jeito que exigiria a pessoa parecer
   tê-la. Se sim: `Avaliacao.decisao = revisao_manual`, motivo
   `gap_fabricacao`, **sem** calcular score de auto-candidatura. Esta
   checagem nunca é contornada por um score alto, em nenhum perfil.
2. **Cálculo do score 0–100**, com base em requisitos atendidos / atendidos
   parcialmente / não atendidos, comparando `Vaga` com os campos
   estruturados e o bloco `atributos` livre daquele perfil.
3. **Ajustes qualitativos de score**, lidos do mesmo perfil. Salário divulgado
   abaixo do mínimo aceito e modelo de trabalho incompatível reduzem o score;
   não desqualificam sozinhos. Salário ausente é neutro.

## Threshold de auto-candidatura

Score numérico configurável **por perfil** (padrão inicial: 70) e nenhum gap
de fabricação. A vaga só segue para envio automático quando o perfil estiver
no modo de candidatura automática; no modo manual, segue para revisão.

## Pontos em aberto

- O peso exato das reduções por salário e modelo de trabalho será calibrado
  com vagas reais, sem mudar as regras de decisão acima.

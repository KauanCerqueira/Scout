# Contexto — Generator (currículo e respostas de triagem)

## Propósito

Gerar, para vagas acima do threshold, um currículo .docx adaptado à vaga
específica e rascunhos de respostas para perguntas comuns de triagem. Usa
sempre dados reais do `Perfil` — nunca inventa nada.

## Regras de geração de currículo

- Formato `.docx`, via `python-docx`.
- Estrutura ATS-safe: coluna única, sem tabelas de layout, bullets com
  métrica real.
- Adaptação por vaga = reordenar/priorizar experiências e palavras-chave
  relevantes para aquela vaga específica — nunca adicionar competência ou
  experiência que não exista no `Perfil`.
- Reaproveitar as diretrizes do skill `curriculo-ats` já disponível no
  ambiente, em vez de redefinir regras de ATS do zero.

## Respostas de triagem

Rascunhos para perguntas comuns (pretensão salarial, disponibilidade, etc.),
gerados a partir de campos do `Perfil` (faixa salarial aceitável, etc.).
São em português, concisos e profissionais, com no máximo dois parágrafos
curtos.

## Versionamento

Cada currículo gerado é salvo com hash e associado à `Avaliacao`/
`Candidatura` correspondente, para rastreabilidade no log de auditoria.

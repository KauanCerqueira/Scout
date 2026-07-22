# Roadmap — Fase 5: Generator (currículo + respostas de triagem)

Status: **Concluído**

Contexto de domínio relevante: [docs/context/generator/context.md](../context/generator/context.md)

## Objetivo

Gerar, para vagas acima do threshold, um currículo .docx ATS-safe e rascunhos
de respostas de triagem, usando só dados reais do perfil.

## Tarefas

- [x] Implementar geração com `python-docx`: coluna única, sem tabelas
      de layout, bullets com métrica real.
- [x] Adaptar o conteúdo do currículo à vaga específica (reordenar/priorizar
      experiências relevantes, sem inventar nada fora do `Perfil`).
- [x] Implementar geração de rascunhos de resposta a perguntas comuns de
      triagem (pretensão salarial, disponibilidade), em português, concisos
      e profissionais, com até dois parágrafos curtos.
- [x] Versionar cada currículo gerado (arquivo + hash) e associar à
      `Avaliacao`/`Candidatura` correspondente.
- [x] Testes: garantir que nenhum dado fora do `Perfil` aparece no .docx
      gerado; validar estrutura ATS-safe.

## Bloqueios e decisões pendentes

- O skill `curriculo-ats` citado originalmente não está disponível neste
  ambiente. Foram aplicados diretamente os critérios ATS documentados e
  verificáveis: coluna única, texto selecionável e ausência de tabelas.

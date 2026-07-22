# Roadmap — Fase 10: Validação multi-fonte

Status: **Em validação externa**

Contexto de domínio relevante: [docs/context/discovery/context.md](../context/discovery/context.md),
[docs/context/submission/context.md](../context/submission/context.md)

## Objetivo

Validar e estabilizar os conectores de discovery e submission já criados nas
Fases 4 e 6 para Gupy, Kenoby, InHire, Indeed, Catho e Vagas.com. Todos fazem
parte do MVP e podem ser habilitados individualmente por perfil e plataforma.

## Tarefas

- [x] Verificar contrato comum, deduplicação, retry, safety e fixtures de cada
      conector: Gupy, Kenoby, InHire, Indeed, Catho e Vagas.com.
      Validado localmente com fixtures contratuais sintéticas; os HTMLs reais
      autorizados continuam pendentes na Fase 4.
- [ ] Executar validação manual controlada por fonte que tenha uma conta de
      perfil configurada, sem bloquear as demais fontes.
- [ ] Para cada fonte e perfil: confirmar a conta; se não existir, marcar a
      plataforma como pendente e enviar vagas elegíveis para revisão manual.

## Bloqueios e decisões pendentes

- Cada plataforma pode ter particularidades de formulário/anti-bot diferentes
  da Gupy — documentar em
  [docs/context/submission/context.md](../context/submission/context.md)
  conforme forem descobertas.

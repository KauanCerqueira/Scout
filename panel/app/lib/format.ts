import type { Question, SalaryResearch } from "./types";

function comparisonKey(value: string): string {
  return value
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .trim()
    .toLocaleLowerCase("pt-BR");
}

export const split = (value: string) => {
  const seen = new Set<string>();
  return value
    .split(",")
    .map((item) => item.trim())
    .filter((item) => {
      const key = comparisonKey(item);
      if (!key || seen.has(key)) return false;
      seen.add(key);
      return true;
    });
};

export function isWorkModel(value: string): boolean {
  return ["remoto", "hibrido", "presencial"].includes(comparisonKey(value));
}

export const stringList = (value: unknown): string[] => Array.isArray(value) ? value.filter((item): item is string => typeof item === "string") : [];

function flattenAttributes(attributes: unknown): string[] {
  if (Array.isArray(attributes)) return attributes.filter((item): item is string => typeof item === "string");
  if (attributes && typeof attributes === "object") {
    return Object.entries(attributes as Record<string, unknown>).flatMap(([key, value]) => {
      if (Array.isArray(value)) return value.map((item) => `${key}: ${item}`);
      if (value === null || value === undefined || value === "") return [];
      return [`${key}: ${value}`];
    });
  }
  return [];
}

export function attributeChips(attributes: unknown): string[] {
  return flattenAttributes(attributes);
}

const FACT_CHIP_MAX_LENGTH = 48;

/** Fatos curtos (skills, ferramentas) viram chip; fatos longos (experiências,
 * formação, conquistas) viram lista legível — misturar os dois formatos no
 * mesmo chip deixa frases longas ilegíveis dentro de uma pílula. */
export function splitFactsBySize(attributes: unknown): { chips: string[]; notes: string[] } {
  const facts = flattenAttributes(attributes);
  return {
    chips: facts.filter((fact) => fact.length <= FACT_CHIP_MAX_LENGTH),
    notes: facts.filter((fact) => fact.length > FACT_CHIP_MAX_LENGTH),
  };
}

export function normalizeAttributes(attributes: unknown): Record<string, unknown> {
  if (Array.isArray(attributes)) return { fatos_extraidos: attributes };
  if (attributes && typeof attributes === "object") return attributes as Record<string, unknown>;
  return {};
}

export function questionKey(question: Question, index: number): string {
  return question.id ?? `question-${index}`;
}

export function salaryOrigin(sr: SalaryResearch): { label: string; pill: string } {
  if (sr.unverified) return { label: "Estimativa da IA — sem fonte confirmada", pill: "pill-attention" };
  if (sr.origin === "historico_scout") return { label: "Vagas reais do Scout", pill: "pill-safe" };
  if (sr.origin === "busca_externa") return { label: "Busca externa com fontes citadas", pill: "pill-safe" };
  return { label: "Sem dado suficiente", pill: "pill-neutral" };
}

const humanize = (value: string) => value.replace(/_/g, " ");

const AUDIT_EVENT_LABELS: Record<string, string> = {
  plataforma_configurada: "Configuração de plataforma atualizada",
  credencial_plataforma_configurada: "Credencial de plataforma configurada",
  onboarding_confirmado: "Perfil confirmado e ativado",
  kill_switch_alterado: "Automação pausada ou retomada",
  teto_diario_alterado: "Teto diário de envios alterado",
  fila_manual_criada: "Item adicionado à fila de revisão",
  fila_manual_decidida: "Item da fila de revisão decidido",
  candidatura_automatica_enviada: "Candidatura automática enviada",
  perfil_versionado: "Nova versão do perfil salva",
  configuracao_perfil_alterada: "Configuração do perfil alterada",
  vaga_avaliada: "Vaga avaliada",
  materiais_gerados: "Currículo e respostas gerados",
};

export function auditEventLabel(eventType: string): string {
  return AUDIT_EVENT_LABELS[eventType] ?? humanize(eventType);
}

const REVIEW_REASON_LABELS: Record<string, string> = {
  gap_fabricacao: "A vaga pede uma competência que não está confirmada no seu perfil",
  score_baixo_mas_relevante: "Compatibilidade abaixo do limiar, mas a vaga parece relevante",
  teto_diario_atingido: "Teto diário de envios automáticos atingido",
  plataforma_desabilitada: "Envio desabilitado nesta plataforma",
  conta_nao_configurada: "Conta da plataforma não configurada",
  captcha_repetido: "CAPTCHA repetido — o Scout pausou para você intervir",
  submissao_status_desconhecido: "Não foi possível confirmar o status de um envio",
  fonte_inativa: "Fonte de vagas inativa",
  kill_switch_ativo: "Automação pausada pelo kill switch",
  perfil_manual: "Perfil em modo de revisão manual",
  submissao_falhou: "Uma tentativa de envio falhou",
};

export function reviewReasonLabel(reason: string): string {
  return REVIEW_REASON_LABELS[reason] ?? humanize(reason);
}

export function decisionPill(decision: string): { label: string; pill: string } {
  if (decision === "automatico") return { label: "Aprovada para envio automático", pill: "pill-safe" };
  if (decision === "revisao_manual") return { label: "Vai para revisão manual", pill: "pill-attention" };
  return { label: humanize(decision), pill: "pill-neutral" };
}

const EVALUATION_REASON_LABELS: Record<string, string> = {
  gap_fabricacao: "A vaga menciona uma competência que não está confirmada no seu perfil — nesse caso o Scout nunca envia automaticamente.",
  perfil_nao_ativo: "O perfil ainda não está ativo, então toda vaga vai para revisão.",
};

export function evaluationReasonLabel(reason: string | null): string | null {
  if (!reason) return null;
  return EVALUATION_REASON_LABELS[reason] ?? humanize(reason);
}

export function fitBand(score: number | null): string {
  if (score === null) return "Revisão necessária";
  if (score >= 80) return "Forte oportunidade";
  if (score >= 60) return "Bom potencial";
  return "Baixa compatibilidade";
}

export function formatRelativeDate(value: string | null | undefined): string {
  if (!value) return "Data não informada";
  const timestamp = new Date(value).getTime();
  if (Number.isNaN(timestamp)) return "Data não informada";
  const minutes = Math.max(0, Math.round((Date.now() - timestamp) / 60_000));
  if (minutes < 1) return "Agora";
  if (minutes < 60) return `Há ${minutes} min`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `Há ${hours} h`;
  const days = Math.round(hours / 24);
  return `Há ${days} ${days === 1 ? "dia" : "dias"}`;
}

export function evaluationHighlights(breakdown: Record<string, unknown>): {
  opportunities: string[];
  attention: string[];
  improvements: string[];
} {
  const matchedTerms = Array.isArray(breakdown.matched_terms)
    ? breakdown.matched_terms.filter((item): item is string => typeof item === "string")
    : [];
  const consideredTerms = Array.isArray(breakdown.considered_terms)
    ? breakdown.considered_terms.filter((item): item is string => typeof item === "string")
    : [];
  const matchedGaps = Array.isArray(breakdown.matched_gaps)
    ? breakdown.matched_gaps.filter((item): item is string => typeof item === "string")
    : [];
  const penalty = typeof breakdown.penalty === "number" ? breakdown.penalty : 0;

  const unmatchedTerms = consideredTerms.filter((term) => !matchedTerms.includes(term));

  const opportunities = matchedTerms.length
    ? matchedTerms.slice(0, 4).map((term) => `Seu perfil conversa com "${term}".`)
    : ["O Scout encontrou aderencia inicial suficiente para continuar a analise desta vaga."];

  const attention = [
    ...matchedGaps.slice(0, 2).map((gap) => `A vaga menciona "${gap}", que hoje nao esta confirmado no seu perfil.`),
    ...(penalty > 0 ? ["Alguns criterios da vaga pedem mais cautela antes de seguir automaticamente."] : []),
    ...unmatchedTerms.slice(0, 2).map((term) => `Vale revisar melhor como voce se apresenta em relacao a "${term}".`),
  ].slice(0, 3);

  const improvements = unmatchedTerms.length
    ? unmatchedTerms.slice(0, 3).map((term) => `Se essa vaga faz sentido para voce, reforce no material qualquer experiencia real ligada a "${term}".`)
    : ["O proximo passo mais util agora e gerar material sob medida para esta vaga."];

  return {
    opportunities,
    attention: attention.length ? attention : ["Nenhum alerta critico apareceu nessa primeira leitura."],
    improvements,
  };
}

export const PLATFORM_FIELD_LABELS: Record<"discovery_enabled" | "submission_enabled", string> = {
  discovery_enabled: "Descoberta de vagas",
  submission_enabled: "Envio de candidaturas",
};

export function profileStatusLabel(status: string): string {
  if (status === "ativo") return "ativo";
  if (status === "rascunho") return "em preparação";
  return humanize(status);
}

export const formatBrl = (value: number | null | undefined) => typeof value === "number" ? value.toLocaleString("pt-BR") : null;

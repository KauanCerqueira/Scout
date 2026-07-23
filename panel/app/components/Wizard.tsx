import { FormEvent, useState } from "react";
import type { Wizard } from "../lib/types";
import { formatBrl, questionKey, salaryOrigin, splitFactsBySize, stringList } from "../lib/format";
import { SalaryRangeSlider } from "./SalaryRangeSlider";
import { TagInput } from "./TagInput";

const WORK_MODEL_PRESETS = ["remoto", "híbrido", "presencial"];

export type WizardForm = {
  label: string;
  profession: string;
  roles: string;
  locations: string;
  workModels: string;
  knownGaps: string;
  salaryMin: string;
  salaryMax: string;
  applicationMode: string;
};

export function WizardPanel({ wizard, form, onFormChange, gapDecisions, onGapDecision, questionAnswers, onQuestionAnswer, suggestingCareers, researchingSalary, confirming, reviewError, onSuggestCareers, onUseSuggestedRole, onResearchSalary, onConfirm, discardingDraft, onDiscardDraft }: {
  wizard: Wizard;
  form: WizardForm;
  onFormChange: (field: keyof WizardForm, value: string) => void;
  gapDecisions: Record<string, "confirmado" | "rejeitado">;
  onGapDecision: (gapId: string, decision: "confirmado" | "rejeitado") => void;
  questionAnswers: Record<string, string>;
  onQuestionAnswer: (key: string, value: string) => void;
  suggestingCareers: boolean;
  researchingSalary: boolean;
  confirming: boolean;
  reviewError: string;
  onSuggestCareers: () => void;
  onUseSuggestedRole: (role: string) => void;
  onResearchSalary: (event: FormEvent) => void;
  onConfirm: (event: FormEvent) => void;
  discardingDraft: boolean;
  onDiscardDraft: () => void;
}) {
  const [reviewTab, setReviewTab] = useState<"revisao" | "cargos" | "detalhes">("revisao");
  const reviewTabs: { key: typeof reviewTab; label: string }[] = [
    { key: "revisao", label: "Revisão do currículo" },
    { key: "cargos", label: "Cargos sugeridos" },
    { key: "detalhes", label: "Cargos-alvo e gaps" },
  ];

  const proposedGaps = wizard.extracted_proposal.proposed_gaps ?? [];
  const salaryInvalid = form.salaryMin !== "" && form.salaryMax !== "" && Number(form.salaryMin) > Number(form.salaryMax);

  const step = wizard.stage === "upload" ? 1 : wizard.stage === "pronto" ? 3 : 2;
  const steps = ["Currículo", "Revisão", "Confirmação"];

  const suggestedRoles = Array.from(new Set([
    ...stringList(wizard.extracted_proposal.target_roles_suggested),
    ...(wizard.extracted_proposal.career_suggestions?.map((suggestion) => suggestion.role) ?? []),
  ]));
  const suggestedLocations = stringList(wizard.extracted_proposal.locations_suggested);
  const { chips: factChips, notes: factNotes } = splitFactsBySize(wizard.extracted_proposal.attributes);
  const [factsExpanded, setFactsExpanded] = useState(false);
  const CHIP_PREVIEW_COUNT = 8;
  const NOTE_PREVIEW_COUNT = 3;
  const visibleChips = factsExpanded ? factChips : factChips.slice(0, CHIP_PREVIEW_COUNT);
  const visibleNotes = factsExpanded ? factNotes : factNotes.slice(0, NOTE_PREVIEW_COUNT);
  const hiddenFactsCount = (factChips.length - visibleChips.length) + (factNotes.length - visibleNotes.length);

  return (
    <div className="wizard-panel">
      <div className="wizard-panel-header">
        <ol className="stepper" aria-label="Etapas do cadastro">
          {steps.map((labelText, index) => {
            const number = index + 1;
            const state = number < step ? "done" : number === step ? "active" : "";
            return (
              <li key={labelText} className="stepper-item">
                <span className={`step ${state}`} aria-current={number === step ? "step" : undefined}>
                  <span className="dot" aria-hidden="true">{number < step ? "✓" : number}</span>{labelText}
                </span>
                {index < steps.length - 1 && <span className="rule" aria-hidden="true" />}
              </li>
            );
          })}
        </ol>
        <button type="button" className="ghost danger" disabled={discardingDraft} onClick={onDiscardDraft}>
          {discardingDraft && <span className="spinner" />}{discardingDraft ? "Descartando…" : "Descartar rascunho"}
        </button>
      </div>

      {wizard.stage === "upload" && (
        <article className="card">
          <span className="title">Aguardando currículo</span>
          <p className="hint">Envie o arquivo pela barra lateral para continuar este rascunho. A extração usa IA e pode levar até um minuto.</p>
        </article>
      )}

      {["perguntas", "salario"].includes(wizard.stage) && <>
        <div className="section-tabs" role="tablist" aria-label="Etapas da revisão">
          {reviewTabs.map((tab) => (
            <button
              key={tab.key}
              type="button"
              role="tab"
              aria-selected={reviewTab === tab.key}
              className={`section-tab${reviewTab === tab.key ? " active" : ""}`}
              onClick={() => setReviewTab(tab.key)}
            >
              {tab.label}
            </button>
          ))}
        </div>
        {reviewError && <p className="field-error" role="alert">{reviewError}</p>}

        {reviewTab === "revisao" && <article className="card wizard-card">
          <span className="title">Revisão do currículo</span>
          <p className="notice">Origem: {wizard.extracted_proposal.source ?? "extração local"}. Nada abaixo entra no perfil sem sua confirmação.</p>
          <div className="field-row">
            <label>Nome<input required value={form.label} onChange={(event) => onFormChange("label", event.target.value)} placeholder="Nome extraído do currículo" /></label>
            <label>Profissão<input required value={form.profession} onChange={(event) => onFormChange("profession", event.target.value)} placeholder="Profissão extraída do currículo" /></label>
          </div>
          {(factChips.length > 0 || factNotes.length > 0) && (
            <details open>
              <summary>Fatos extraídos para revisão</summary>
              {visibleChips.length > 0 && (
                <div className="chip-list" style={{ marginTop: "var(--space-sm)" }}>
                  {visibleChips.map((fact, index) => <span className="chip" key={`${fact}-${index}`}>{fact}</span>)}
                </div>
              )}
              {visibleNotes.length > 0 && (
                <ul className="fact-list">
                  {visibleNotes.map((fact, index) => <li key={`${fact}-${index}`}>{fact}</li>)}
                </ul>
              )}
              {hiddenFactsCount > 0 && <button type="button" className="link" onClick={() => setFactsExpanded(true)}>Mostrar mais {hiddenFactsCount}</button>}
              {factsExpanded && (factChips.length > CHIP_PREVIEW_COUNT || factNotes.length > NOTE_PREVIEW_COUNT) && (
                <button type="button" className="link" onClick={() => setFactsExpanded(false)}>Mostrar menos</button>
              )}
            </details>
          )}
          {wizard.questions.length > 0 && (
            <div className="question-list">
              <span className="title">Perguntas da IA</span>
              {wizard.questions.map((question, index) => {
                const key = questionKey(question, index);
                const missing = Boolean(reviewError) && Boolean(question.required) && !questionAnswers[key]?.trim();
                return (
                  <div className="question-item" key={key}>
                    <label className="prompt" htmlFor={`question-${key}`}>{question.prompt ?? question.id}{question.required && <span className="required-mark" aria-label="obrigatória">*</span>}</label>
                    <input id={`question-${key}`} className={missing ? "input-error" : undefined} value={questionAnswers[key] ?? ""} onChange={(event) => onQuestionAnswer(key, event.target.value)} placeholder="Sua resposta" />
                    {missing && <span className="field-error">Esta pergunta é obrigatória.</span>}
                  </div>
                );
              })}
            </div>
          )}
        </article>}

        {reviewTab === "cargos" && <article className="card wizard-card">
          <span className="title">Cargos sugeridos</span>
          {suggestingCareers ? <div className="skeleton-grid"><div className="skeleton-card" /><div className="skeleton-card" /><div className="skeleton-card" /></div>
            : !wizard.extracted_proposal.career_suggestions ? <button type="button" className="secondary" onClick={onSuggestCareers}>Sugerir cargos e faixa salarial</button>
            : wizard.extracted_proposal.career_suggestions.length === 0 ? <p className="hint">Nenhuma sugestão disponível (configure DeepSeek). Informe os cargos manualmente abaixo.</p>
            : <div className="suggestion-grid">{wizard.extracted_proposal.career_suggestions.map((suggestion, index) => {
              const sr = suggestion.salary_research;
              const badge = sr ? salaryOrigin(sr) : null;
              return (
                <div className="suggestion-card" key={`${suggestion.role}-${index}`}>
                  <span className="role">{suggestion.role}</span>
                  {suggestion.reason && <p className="hint">{suggestion.reason}</p>}
                  {sr?.manual_salary_required ? <p className="hint">Sem faixa confiável ainda para este cargo.</p>
                    : <p className="salary-line">R$ {formatBrl(sr?.suggested_min_brl)} – {formatBrl(sr?.suggested_max_brl)}</p>}
                  {badge && !sr?.manual_salary_required && <span className={`pill ${badge.pill}`}>{badge.label}</span>}
                  <button type="button" className="secondary" onClick={() => onUseSuggestedRole(suggestion.role)}>Usar este cargo</button>
                </div>
              );
            })}</div>}
        </article>}

        {reviewTab === "detalhes" && <article className="card wizard-card">
          <span className="title">Cargos-alvo, gaps e modelo de trabalho</span>
          <form onSubmit={onResearchSalary}>
            <div className="field-row">
              <label>Cargos-alvo
                <TagInput
                  value={form.roles}
                  onChange={(v) => onFormChange("roles", v)}
                  placeholder="Digite um cargo e pressione Enter"
                  suggestions={suggestedRoles}
                  invalid={Boolean(reviewError) && form.roles.trim() === ""}
                />
                <span className="hint">{suggestedRoles.length > 0 ? "Clique numa sugestão da IA ou digite a sua." : "Pressione Enter ou vírgula para adicionar cada cargo."}</span>
              </label>
              <label>Localidades
                <TagInput
                  value={form.locations}
                  onChange={(v) => onFormChange("locations", v)}
                  placeholder="Ex.: Brasil, São Paulo"
                  suggestions={suggestedLocations}
                  invalid={Boolean(reviewError) && form.locations.trim() === ""}
                />
                <span className="hint">Pressione Enter ou vírgula para adicionar.</span>
              </label>
            </div>
            <label>Modelos de trabalho
              <TagInput
                value={form.workModels}
                onChange={(v) => onFormChange("workModels", v)}
                placeholder="Ex.: remoto"
                suggestions={WORK_MODEL_PRESETS}
                invalid={Boolean(reviewError) && form.workModels.trim() === ""}
              />
              <span className="hint">Clique numa sugestão ou digite a sua.</span>
            </label>

            <span className="title">Gaps sugeridos</span>
            <p className="notice">Um <strong>gap</strong> é algo que uma vaga pode exigir e que ainda não consta no seu perfil. Confirmar um gap é uma proteção: vagas que exigirem essa competência <strong>nunca</strong> serão enviadas automaticamente — elas sempre vão para a sua fila de revisão.</p>
            {proposedGaps.length === 0 ? <p className="hint">Nenhum gap foi sugerido. Confirme eventuais gaps próprios abaixo.</p> : proposedGaps.map((gap) => {
              const missing = Boolean(reviewError) && !gapDecisions[gap.id];
              return (
                <fieldset className={`gap-choice${missing ? " gap-missing" : ""}`} key={gap.id}>
                  <legend>{gap.label}</legend>
                  {gap.reason && <span className="hint">{gap.reason}</span>}
                  <div className="toggle-row">
                    <label><input type="radio" name={`gap-${gap.id}`} checked={gapDecisions[gap.id] === "confirmado"} onChange={() => onGapDecision(gap.id, "confirmado")} /> É um gap</label>
                    <label><input type="radio" name={`gap-${gap.id}`} checked={gapDecisions[gap.id] === "rejeitado"} onChange={() => onGapDecision(gap.id, "rejeitado")} /> Não é</label>
                  </div>
                  {missing && <span className="field-error">Confirme ou rejeite este gap para continuar.</span>}
                </fieldset>
              );
            })}
            <label>Outros gaps que você reconhece
              <TagInput value={form.knownGaps} onChange={(v) => onFormChange("knownGaps", v)} placeholder="Ex.: inglês fluente" />
              <span className="hint">Opcional. Pressione Enter ou vírgula para adicionar.</span>
            </label>
            <button disabled={researchingSalary}>{researchingSalary && <span className="spinner" />}{researchingSalary ? "Pesquisando salário…" : "Salvar revisão e pesquisar salário"}</button>
          </form>
        </article>}
      </>}

      {wizard.stage === "pronto" && (
        <article className="card wizard-card">
          <span className="title">Faixa salarial e confirmação</span>
          <div className="salary-result">
            <span className={`pill ${salaryOrigin(wizard.salary_research).pill}`}>{wizard.salary_research.manual_salary_required ? "Preenchimento manual" : salaryOrigin(wizard.salary_research).label}</span>
            {wizard.salary_research.manual_salary_required ? <p>Sem duas fontes independentes nem estimativa disponível; preencha a faixa manualmente.</p>
              : wizard.salary_research.unverified ? <p>A IA estimou R$ {formatBrl(wizard.salary_research.suggested_min_brl)} a R$ {formatBrl(wizard.salary_research.suggested_max_brl)} sem busca real — revise e ajuste com cuidado antes de confirmar.</p>
              : <p>Sugestão: R$ {formatBrl(wizard.salary_research.suggested_min_brl)} a R$ {formatBrl(wizard.salary_research.suggested_max_brl)}</p>}
            {wizard.salary_research.evidence?.map((item, index) => (
              <p key={`${item.url ?? item.source}-${index}`} className="hint">
                {item.url ? <a href={item.url} target="_blank" rel="noreferrer">{item.title || item.source || item.url}</a> : <span>{item.title || item.source || "Fonte"}</span>}
                {typeof item.min_brl === "number" && typeof item.max_brl === "number" && ` · R$ ${item.min_brl.toLocaleString("pt-BR")}–${item.max_brl.toLocaleString("pt-BR")}`}
              </p>
            ))}
          </div>
          <form onSubmit={onConfirm}>
            <SalaryRangeSlider
              valueMin={Number(form.salaryMin) || 0}
              valueMax={Number(form.salaryMax) || Math.max((Number(form.salaryMin) || 0) + 1000, 3000)}
              suggestedMin={wizard.salary_research.suggested_min_brl}
              suggestedMax={wizard.salary_research.suggested_max_brl}
              onChange={(next) => { onFormChange("salaryMin", String(next.min)); onFormChange("salaryMax", String(next.max)); }}
            />
            <div className="field-row">
              <label>Salário mínimo (R$)<input required type="number" min="0" value={form.salaryMin} onChange={(event) => onFormChange("salaryMin", event.target.value)} placeholder="Ex.: 3500" /></label>
              <label>Salário máximo (R$)<input required type="number" min="0" value={form.salaryMax} onChange={(event) => onFormChange("salaryMax", event.target.value)} placeholder="Ex.: 5500" /></label>
            </div>
            {salaryInvalid && <p className="field-error" role="alert">O salário mínimo não pode ser maior que o máximo.</p>}

            <fieldset className="mode-choice">
              <legend>Como o Scout deve candidatar você?</legend>
              <div className="choice-grid">
                <label className="choice-card">
                  <input type="radio" name="application-mode" value="manual" checked={form.applicationMode === "manual"} onChange={() => onFormChange("applicationMode", "manual")} />
                  <span className="choice-title">Revisão manual <span className="pill pill-neutral">Recomendado</span></span>
                  <span className="choice-desc">Você aprova cada candidatura na fila antes de qualquer envio. Nada sai sem o seu ok.</span>
                </label>
                <label className="choice-card">
                  <input type="radio" name="application-mode" value="automatico" checked={form.applicationMode === "automatico"} onChange={() => onFormChange("applicationMode", "automatico")} />
                  <span className="choice-title">Automático</span>
                  <span className="choice-desc">O Scout envia candidaturas sem revisão uma a uma, até o teto diário. Vagas com gap confirmado sempre vão para revisão.</span>
                </label>
              </div>
            </fieldset>

            <button disabled={confirming || salaryInvalid}>{confirming && <span className="spinner" />}{confirming ? "Confirmando…" : "Confirmar faixa e ativar perfil"}</button>
          </form>
        </article>
      )}
    </div>
  );
}

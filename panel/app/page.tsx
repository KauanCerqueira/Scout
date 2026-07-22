"use client";

import { FormEvent, useEffect, useState } from "react";
import Image from "next/image";

const api = process.env.NEXT_PUBLIC_SCOUT_API_URL ?? "http://127.0.0.1:8000";

type Profile = { id: string; label: string; profession: string; status: string; current_version_id: string | null; version_number: number };
type ProfileVersion = { id: string; profile_id: string; number: number; label: string; profession: string; target_roles: string[]; locations: string[]; work_models: string[]; known_gaps: string[]; salary_min_brl: number | null; salary_max_brl: number | null; attributes: Record<string, unknown>; confirmed_at: string | null; created_at: string };
type Safety = { kill_switch_enabled: boolean; daily_submission_limit: number; automatic_submissions_today: number; remaining_submissions_today: number };
type Review = { id: string; reason: string; status: string; created_at: string };
type Audit = { id: string; event_type: string; occurred_at: string; payload: Record<string, unknown> };
type Platform = { id: string; platform: string; discovery_enabled: boolean; submission_enabled: boolean; account_configured: boolean; automation_block_reason: string | null };
type ProposedGap = { id: string; label: string; reason?: string };
type Evidence = { source?: string; title?: string; url?: string; min_brl?: number; max_brl?: number; origin?: string };
type SalaryResearch = { origin?: string; evidence?: Evidence[]; suggested_min_brl?: number | null; suggested_max_brl?: number | null; manual_salary_required?: boolean; message?: string };
type CareerSuggestion = { role: string; reason?: string; salary_research?: SalaryResearch };
type Wizard = {
  id: string;
  profile_id: string;
  stage: string;
  extracted_proposal: { source?: string; full_name?: string | null; profession_headline?: string | null; attributes?: Record<string, unknown>; target_roles_suggested?: unknown; locations_suggested?: unknown; proposed_gaps?: ProposedGap[]; missing_fields?: unknown; career_suggestions?: CareerSuggestion[] };
  questions: { id?: string; prompt?: string; required?: boolean }[];
  answers: Record<string, unknown>;
  salary_research: SalaryResearch;
  last_error?: string | null;
};
type Evaluation = { id: string; score: number | null; decision: string; reason: string | null };
type Materials = { resume: { id: string }; answers: { question: string; answer: string }[] };

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const isForm = init?.body instanceof FormData;
  const response = await fetch(`${api}${path}`, { ...init, headers: isForm ? init?.headers : { "Content-Type": "application/json", ...init?.headers } });
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(body?.detail ?? "Não foi possível comunicar com a API local.");
  }
  return response.json() as Promise<T>;
}

export default function Home() {
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [safety, setSafety] = useState<Safety | null>(null);
  const [dailyLimit, setDailyLimit] = useState("10");
  const [reviews, setReviews] = useState<Review[]>([]);
  const [audit, setAudit] = useState<Audit[]>([]);
  const [auditFrom, setAuditFrom] = useState("");
  const [auditTo, setAuditTo] = useState("");
  const [auditPlatform, setAuditPlatform] = useState("");
  const [platforms, setPlatforms] = useState<Platform[]>([]);
  const [versions, setVersions] = useState<ProfileVersion[]>([]);
  const [currentVersion, setCurrentVersion] = useState<ProfileVersion | null>(null);
  const [editLabel, setEditLabel] = useState("");
  const [editProfession, setEditProfession] = useState("");
  const [editRoles, setEditRoles] = useState("");
  const [editLocations, setEditLocations] = useState("");
  const [editWorkModels, setEditWorkModels] = useState("");
  const [editGaps, setEditGaps] = useState("");
  const [editSalaryMin, setEditSalaryMin] = useState("");
  const [editSalaryMax, setEditSalaryMax] = useState("");
  const [label, setLabel] = useState("");
  const [profession, setProfession] = useState("");
  const [wizard, setWizard] = useState<Wizard | null>(null);
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [roles, setRoles] = useState("");
  const [locations, setLocations] = useState("Brasil");
  const [workModels, setWorkModels] = useState("remoto,híbrido,presencial");
  const [salaryMin, setSalaryMin] = useState("");
  const [salaryMax, setSalaryMax] = useState("");
  const [applicationMode, setApplicationMode] = useState("manual");
  const [knownGaps, setKnownGaps] = useState("");
  const [gapDecisions, setGapDecisions] = useState<Record<string, "confirmado" | "rejeitado">>({});
  const [jobTitle, setJobTitle] = useState("");
  const [jobText, setJobText] = useState("");
  const [evaluation, setEvaluation] = useState<Evaluation | null>(null);
  const [materials, setMaterials] = useState<Materials | null>(null);
  const [message, setMessage] = useState("");

  const split = (value: string) => value.split(",").map((item) => item.trim()).filter(Boolean);
  const stringList = (value: unknown) => Array.isArray(value) ? value.filter((item): item is string => typeof item === "string") : [];
  const proposedGaps = wizard?.extracted_proposal.proposed_gaps ?? [];

  async function loadProfiles(preferred?: string) {
    const data = await request<Profile[]>("/profiles");
    setProfiles(data);
    const saved = preferred ?? window.localStorage.getItem("scout.activeProfile");
    setSelectedId(data.find((profile) => profile.id === saved)?.id ?? data[0]?.id ?? "");
  }

  async function loadProfileData(profileId: string) {
    if (!profileId) return;
    const [nextSafety, nextReviews, nextAudit, nextPlatforms, nextVersions, nextWizards] = await Promise.all([
      request<Safety>(`/profiles/${profileId}/safety`),
      request<Review[]>(`/profiles/${profileId}/manual-review`),
      request<Audit[]>(`/profiles/${profileId}/audit-logs`),
      request<Platform[]>(`/profiles/${profileId}/platforms`),
      request<ProfileVersion[]>(`/profiles/${profileId}/versions`),
      request<Wizard[]>(`/profiles/${profileId}/onboarding`),
    ]);
    const profile = profiles.find((item) => item.id === profileId);
    const activeVersion = nextVersions.find((version) => version.id === profile?.current_version_id) ?? nextVersions[0] ?? null;
    setSafety(nextSafety); setDailyLimit(String(nextSafety.daily_submission_limit)); setReviews(nextReviews); setAudit(nextAudit); setPlatforms(nextPlatforms); setVersions(nextVersions); setCurrentVersion(activeVersion);
    if (activeVersion) {
      setEditLabel(activeVersion.label); setEditProfession(activeVersion.profession); setEditRoles(activeVersion.target_roles.join(", ")); setEditLocations(activeVersion.locations.join(", ")); setEditWorkModels(activeVersion.work_models.join(", ")); setEditGaps(activeVersion.known_gaps.join(", ")); setEditSalaryMin(activeVersion.salary_min_brl === null ? "" : String(activeVersion.salary_min_brl)); setEditSalaryMax(activeVersion.salary_max_brl === null ? "" : String(activeVersion.salary_max_brl));
    }
    const resumable = profile?.status === "rascunho" ? nextWizards.find((item) => item.stage !== "confirmado") ?? null : null;
    setWizard(resumable);
    if (resumable) {
      setLabel(typeof resumable.extracted_proposal.full_name === "string" ? resumable.extracted_proposal.full_name ?? "" : "");
      setProfession(typeof resumable.extracted_proposal.profession_headline === "string" ? resumable.extracted_proposal.profession_headline ?? "" : "");
      setRoles((stringList(resumable.answers.target_roles).length ? stringList(resumable.answers.target_roles) : stringList(resumable.extracted_proposal.target_roles_suggested)).join(", "));
      setLocations((stringList(resumable.answers.locations).length ? stringList(resumable.answers.locations) : stringList(resumable.extracted_proposal.locations_suggested)).join(", ") || "Brasil");
      setWorkModels(stringList(resumable.answers.work_models).join(", ") || "remoto, híbrido, presencial");
      setKnownGaps(stringList(resumable.answers.known_gaps).join(", "));
      setGapDecisions(Object.fromEntries([
        ...stringList(resumable.answers.confirmed_gap_ids).map((id) => [id, "confirmado"] as const),
        ...stringList(resumable.answers.rejected_gap_ids).map((id) => [id, "rejeitado"] as const),
      ]));
      if (typeof resumable.salary_research.suggested_min_brl === "number") setSalaryMin(String(resumable.salary_research.suggested_min_brl));
      if (typeof resumable.salary_research.suggested_max_brl === "number") setSalaryMax(String(resumable.salary_research.suggested_max_brl));
    }
  }

  async function filterAudit(event: FormEvent) {
    event.preventDefault();
    if (!selectedId) return;
    const params = new URLSearchParams();
    if (auditFrom) params.set("date_from", new Date(`${auditFrom}T00:00:00`).toISOString());
    if (auditTo) params.set("date_to", new Date(`${auditTo}T23:59:59.999`).toISOString());
    if (auditPlatform) params.set("platform", auditPlatform);
    setAudit(await request<Audit[]>(`/profiles/${selectedId}/audit-logs?${params.toString()}`));
  }

  async function saveProfile(event: FormEvent) {
    event.preventDefault();
    if (!selectedId || !currentVersion) return;
    try {
      await request<Profile>(`/profiles/${selectedId}`, { method: "PUT", body: JSON.stringify({ label: editLabel, profession: editProfession, target_roles: split(editRoles), locations: split(editLocations), work_models: split(editWorkModels), known_gaps: split(editGaps), salary_min_brl: editSalaryMin === "" ? null : Number(editSalaryMin), salary_max_brl: editSalaryMax === "" ? null : Number(editSalaryMax), attributes: currentVersion.attributes }) });
      await loadProfiles(selectedId); await loadProfileData(selectedId); setMessage("Nova versão do perfil salva; o histórico anterior foi preservado.");
    } catch (error) { setMessage((error as Error).message); }
  }

  useEffect(() => { loadProfiles().catch((error) => setMessage(error.message)); }, []);
  useEffect(() => { if (selectedId) { window.localStorage.setItem("scout.activeProfile", selectedId); loadProfileData(selectedId).catch((error) => setMessage(error.message)); } }, [selectedId]);

  async function processResumeUpload(target: Wizard, file: File) {
    const form = new FormData(); form.append("file", file);
    const next = await request<Wizard>(`/profiles/${target.profile_id}/onboarding/${target.id}/resume`, { method: "POST", body: form });
    setWizard(next);
    setLabel(typeof next.extracted_proposal.full_name === "string" ? next.extracted_proposal.full_name ?? "" : "");
    setProfession(typeof next.extracted_proposal.profession_headline === "string" ? next.extracted_proposal.profession_headline ?? "" : "");
    const suggestedRoles = stringList(next.extracted_proposal.target_roles_suggested);
    const suggestedLocations = stringList(next.extracted_proposal.locations_suggested);
    if (suggestedRoles.length) setRoles(suggestedRoles.join(", "));
    if (suggestedLocations.length) setLocations(suggestedLocations.join(", "));
    setGapDecisions({});
    setResumeFile(null);
    setMessage("Currículo extraído. Confirme nome e profissão, decida cada gap e veja os cargos sugeridos antes da pesquisa salarial.");
  }

  async function sendResume(event: FormEvent) {
    event.preventDefault();
    if (!resumeFile) return;
    try {
      if (wizard && wizard.stage === "upload") {
        await processResumeUpload(wizard, resumeFile);
        return;
      }
      const created = await request<Wizard>("/profiles/onboarding", { method: "POST", body: JSON.stringify({ external_processing_notice_shown: true }) });
      await loadProfiles(created.profile_id);
      await processResumeUpload(created, resumeFile);
    } catch (error) { setMessage((error as Error).message); }
  }

  async function suggestCareers() {
    if (!wizard) return;
    try {
      setWizard(await request<Wizard>(`/profiles/${wizard.profile_id}/onboarding/${wizard.id}/career-suggestions`, { method: "POST" }));
    } catch (error) { setMessage((error as Error).message); }
  }

  function useSuggestedRole(role: string) {
    const current = split(roles);
    if (!current.includes(role)) setRoles([...current, role].join(", "));
  }

  async function researchSalary(event: FormEvent) {
    event.preventDefault();
    if (!wizard || !roles) return;
    const undecided = proposedGaps.filter((gap) => !gapDecisions[gap.id]);
    if (undecided.length) { setMessage("Confirme ou rejeite cada gap sugerido antes de continuar."); return; }
    const confirmedGapIds = proposedGaps.filter((gap) => gapDecisions[gap.id] === "confirmado").map((gap) => gap.id);
    const rejectedGapIds = proposedGaps.filter((gap) => gapDecisions[gap.id] === "rejeitado").map((gap) => gap.id);
    try {
      await request<Wizard>(`/profiles/${wizard.profile_id}/onboarding/${wizard.id}/answers`, { method: "PUT", body: JSON.stringify({ answers: { target_roles: split(roles), locations: split(locations), work_models: split(workModels) }, confirmed_gap_ids: confirmedGapIds, rejected_gap_ids: rejectedGapIds, confirmed_known_gaps: split(knownGaps) }) });
      const researched = await request<Wizard>(`/profiles/${wizard.profile_id}/onboarding/${wizard.id}/salary-research`, { method: "POST", body: JSON.stringify({ target_role: split(roles)[0], location: split(locations)[0] }) });
      setWizard(researched);
      if (typeof researched.salary_research.suggested_min_brl === "number") setSalaryMin(String(researched.salary_research.suggested_min_brl));
      if (typeof researched.salary_research.suggested_max_brl === "number") setSalaryMax(String(researched.salary_research.suggested_max_brl));
      setMessage(researched.salary_research.manual_salary_required ? "Não houve duas fontes independentes. Informe a faixa manualmente." : "Faixa pesquisada. Revise as fontes e ajuste os valores se necessário.");
    } catch (error) { setMessage((error as Error).message); }
  }

  async function confirmOnboarding(event: FormEvent) {
    event.preventDefault();
    if (!wizard || wizard.stage !== "pronto" || !roles || !salaryMin || !salaryMax) return;
    const confirmedGapIds = proposedGaps.filter((gap) => gapDecisions[gap.id] === "confirmado").map((gap) => gap.id);
    try {
      const confirmed = await request<Wizard>(`/profiles/${wizard.profile_id}/onboarding/${wizard.id}/confirm`, { method: "POST", body: JSON.stringify({ label, profession, target_roles: split(roles), locations: split(locations), work_models: split(workModels), salary_min_brl: Number(salaryMin), salary_max_brl: Number(salaryMax), application_mode: applicationMode, confirmed_gap_ids: confirmedGapIds, attributes: wizard.extracted_proposal.attributes ?? {} }) });
      setWizard(confirmed); await loadProfiles(confirmed.profile_id); await loadProfileData(confirmed.profile_id); setMessage("Perfil confirmado e ativado.");
    } catch (error) { setMessage((error as Error).message); }
  }

  async function toggleKillSwitch() {
    if (!selectedId || !safety) return;
    if (!window.confirm(`Confirma ${safety.kill_switch_enabled ? "retomar" : "pausar"} a automação deste perfil?`)) return;
    setSafety(await request<Safety>(`/profiles/${selectedId}/safety/kill-switch`, { method: "PUT", body: JSON.stringify({ enabled: !safety.kill_switch_enabled }) }));
    await loadProfileData(selectedId);
  }

  async function saveDailyLimit(event: FormEvent) {
    event.preventDefault();
    const limit = Number(dailyLimit);
    if (!selectedId || !Number.isInteger(limit) || limit < 0) return;
    await request(`/profiles/${selectedId}/safety/daily-limit`, { method: "PUT", body: JSON.stringify({ limit }) }); await loadProfileData(selectedId);
  }

  async function decideReview(review: Review, approved: boolean) {
    if (!selectedId || !window.confirm(`Confirma ${approved ? "aprovar" : "rejeitar"} este item?`)) return;
    await request(`/profiles/${selectedId}/manual-review/${review.id}/${approved ? "approve" : "reject"}`, { method: "POST" }); await loadProfileData(selectedId);
  }

  async function updatePlatform(platform: Platform, field: "discovery_enabled" | "submission_enabled") {
    if (!selectedId) return;
    await request(`/profiles/${selectedId}/platforms/${platform.platform}`, { method: "PATCH", body: JSON.stringify({ [field]: !platform[field] }) }); await loadProfileData(selectedId);
  }

  async function evaluateManualJob(event: FormEvent) {
    event.preventDefault(); if (!selectedId) return;
    try {
      const result = await request<Evaluation>(`/profiles/${selectedId}/evaluations`, { method: "POST", body: JSON.stringify({ job: { source: "linkedin_manual", url: `manual://linkedin/${Date.now()}`, title: jobTitle, description: jobText } }) });
      setEvaluation(result); setMaterials(null); setMessage("Vaga avaliada. LinkedIn permanece sem automação.");
    } catch (error) { setMessage((error as Error).message); }
  }

  async function generateMaterials() {
    if (!selectedId || !evaluation) return;
    try { setMaterials(await request<Materials>(`/profiles/${selectedId}/evaluations/${evaluation.id}/materials`, { method: "POST", body: JSON.stringify({ screening_questions: ["Qual sua pretensão salarial?", "Qual sua disponibilidade?"] }) })); }
    catch (error) { setMessage((error as Error).message); }
  }

  const pendingReviewCount = reviews.filter((review) => review.status === "pendente").length;

  return <div className="shell">
    <header className="topbar">
      <div className="brand-lockup">
        <Image className="brand-logo" src="/brand/scout-logo.png" alt="Scout" width={1444} height={469} priority />
        <span className="brand-context">Painel local · candidaturas seguras</span>
      </div>
    </header>

    <aside className="sidebar">
      <div className="card profile-picker">
        <span className="label">Perfil ativo</span>
        <select value={selectedId} onChange={(event) => setSelectedId(event.target.value)}>
          <option value="">Selecione</option>
          {profiles.map((profile) => <option key={profile.id} value={profile.id}>{profile.label} · {profile.status}</option>)}
        </select>
      </div>

      <div className="card">
        <span className="title">Novo perfil por currículo</span>
        <p className="notice">Envie o currículo — o Scout extrai nome, profissão e sugere cargos e faixa salarial. Nada é gravado sem sua confirmação.</p>
        <form onSubmit={sendResume} className="upload-drop">
          <input required type="file" accept=".pdf,.docx" onChange={(event) => setResumeFile(event.target.files?.[0] ?? null)} />
          <button>Enviar currículo</button>
        </form>
      </div>
    </aside>

    <main className="main">
      {message && <p className="message">{message}</p>}

      {wizard && wizard.stage !== "confirmado" ? <div className="wizard-panel">
        <div className="stepper">
          <div className={`step ${wizard.stage === "upload" ? "active" : "done"}`}><span className="dot">1</span>Currículo</div>
          <div className="rule" />
          <div className={`step ${["perguntas", "salario"].includes(wizard.stage) ? "active" : wizard.stage === "pronto" ? "done" : ""}`}><span className="dot">2</span>Revisão</div>
          <div className="rule" />
          <div className={`step ${wizard.stage === "pronto" ? "active" : ""}`}><span className="dot">3</span>Confirmação</div>
        </div>

        {wizard.stage === "upload" && <article className="card">
          <span className="title">Aguardando currículo</span>
          <p className="hint">Envie o arquivo pela barra lateral para continuar este rascunho.</p>
        </article>}

        {["perguntas", "salario"].includes(wizard.stage) && <>
          <article className="card wizard-card">
            <span className="title">Revisão do currículo</span>
            <p className="notice">Origem: {wizard.extracted_proposal.source ?? "extração local"}. Nada abaixo entra no perfil sem sua confirmação.</p>
            <div className="field-row">
              <label>Nome<input required value={label} onChange={(event) => setLabel(event.target.value)} placeholder="Nome extraído do currículo" /></label>
              <label>Profissão<input required value={profession} onChange={(event) => setProfession(event.target.value)} placeholder="Profissão extraída do currículo" /></label>
            </div>
            {wizard.extracted_proposal.attributes && Object.keys(wizard.extracted_proposal.attributes).length > 0 && <details><summary>Fatos extraídos para revisão</summary><pre>{JSON.stringify(wizard.extracted_proposal.attributes, null, 2)}</pre></details>}
            {wizard.questions.length > 0 && <details><summary>Perguntas geradas</summary><ul>{wizard.questions.map((question, index) => <li key={question.id ?? index}>{question.prompt ?? question.id}{question.required && " *"}</li>)}</ul></details>}
          </article>

          <article className="card wizard-card">
            <span className="title">Cargos sugeridos</span>
            {!wizard.extracted_proposal.career_suggestions ? <button type="button" className="secondary" onClick={suggestCareers}>Sugerir cargos e faixa salarial</button>
              : wizard.extracted_proposal.career_suggestions.length === 0 ? <p className="hint">Nenhuma sugestão disponível (configure DeepSeek). Informe os cargos manualmente abaixo.</p>
              : <div className="suggestion-grid">{wizard.extracted_proposal.career_suggestions.map((suggestion, index) => <div className="suggestion-card" key={`${suggestion.role}-${index}`}>
                <span className="role">{suggestion.role}</span>
                {suggestion.reason && <p className="hint">{suggestion.reason}</p>}
                {suggestion.salary_research?.manual_salary_required ? <p className="hint">Sem faixa confiável ainda para este cargo.</p>
                  : <p className="salary-line">R$ {suggestion.salary_research?.suggested_min_brl?.toLocaleString("pt-BR")} – {suggestion.salary_research?.suggested_max_brl?.toLocaleString("pt-BR")}<br /><span className="hint">{suggestion.salary_research?.origin === "historico_scout" ? "vagas reais do Scout" : "busca externa"}</span></p>}
                <button type="button" className="secondary" onClick={() => useSuggestedRole(suggestion.role)}>Usar este cargo</button>
              </div>)}</div>}
          </article>

          <article className="card wizard-card">
            <span className="title">Cargos-alvo, gaps e modelo de trabalho</span>
            <form onSubmit={researchSalary}>
              <div className="field-row">
                <input required value={roles} onChange={(event) => setRoles(event.target.value)} placeholder="Cargos, separados por vírgula" />
                <input required value={locations} onChange={(event) => setLocations(event.target.value)} placeholder="Localidades" />
              </div>
              <input required value={workModels} onChange={(event) => setWorkModels(event.target.value)} placeholder="Modelos de trabalho" />
              <span className="title">Gaps sugeridos</span>
              {proposedGaps.length === 0 ? <p className="hint">Nenhum gap foi sugerido. Confirme eventuais gaps próprios abaixo.</p> : proposedGaps.map((gap) => <fieldset className="gap-choice" key={gap.id}>
                <legend>{gap.label}</legend>
                {gap.reason && <span className="hint">{gap.reason}</span>}
                <div className="toggle-row">
                  <label><input type="radio" name={`gap-${gap.id}`} checked={gapDecisions[gap.id] === "confirmado"} onChange={() => setGapDecisions((current) => ({ ...current, [gap.id]: "confirmado" }))} /> É um gap</label>
                  <label><input type="radio" name={`gap-${gap.id}`} checked={gapDecisions[gap.id] === "rejeitado"} onChange={() => setGapDecisions((current) => ({ ...current, [gap.id]: "rejeitado" }))} /> Não é</label>
                </div>
              </fieldset>)}
              <input value={knownGaps} onChange={(event) => setKnownGaps(event.target.value)} placeholder="Outros gaps confirmados, separados por vírgula" />
              <button>Salvar revisão e pesquisar salário</button>
            </form>
          </article>
        </>}

        {wizard.stage === "pronto" && <article className="card wizard-card">
          <span className="title">Faixa salarial e confirmação</span>
          <div className="salary-result">
            {wizard.salary_research.manual_salary_required ? <p>Sem duas fontes independentes; preencha a faixa manualmente.</p> : <p>Sugestão: R$ {wizard.salary_research.suggested_min_brl?.toLocaleString("pt-BR")} a R$ {wizard.salary_research.suggested_max_brl?.toLocaleString("pt-BR")}</p>}
            <p className="hint">Origem: {wizard.salary_research.origin ?? "não informada"}</p>
            {wizard.salary_research.evidence?.map((item, index) => <p key={`${item.url ?? item.source}-${index}`} className="hint">
              {item.url ? <a href={item.url} target="_blank" rel="noreferrer">{item.title || item.source || item.url}</a> : <span>{item.title || item.source || "Fonte"}</span>}
              {typeof item.min_brl === "number" && typeof item.max_brl === "number" && ` · R$ ${item.min_brl.toLocaleString("pt-BR")}–${item.max_brl.toLocaleString("pt-BR")}`}
            </p>)}
          </div>
          <form onSubmit={confirmOnboarding}>
            <div className="field-row">
              <input required type="number" min="0" value={salaryMin} onChange={(event) => setSalaryMin(event.target.value)} placeholder="Salário mínimo BRL" />
              <input required type="number" min="0" value={salaryMax} onChange={(event) => setSalaryMax(event.target.value)} placeholder="Salário máximo BRL" />
            </div>
            <select value={applicationMode} onChange={(event) => setApplicationMode(event.target.value)}><option value="manual">Revisão manual</option><option value="automatico">Automático</option></select>
            <button>Confirmar faixa e ativar perfil</button>
          </form>
        </article>}
      </div> : selectedId && safety ? <>
        <div className="status-strip">
          <div className="status-cell">
            <span className="label">Automação</span>
            <span className={`pill ${safety.kill_switch_enabled ? "pill-attention" : "pill-safe"}`}>{safety.kill_switch_enabled ? "Pausada" : "Ativa"}</span>
          </div>
          <div className="status-cell">
            <span className="label">Envios hoje</span>
            <span className="status-value">{safety.automatic_submissions_today}<span className="unit">de {safety.daily_submission_limit} · restam {safety.remaining_submissions_today}</span></span>
          </div>
          <div className="status-cell">
            <span className="label">Fila manual</span>
            <span className="status-value">{pendingReviewCount}<span className="unit">pendente{pendingReviewCount === 1 ? "" : "s"}</span></span>
          </div>
        </div>

        {currentVersion && <article className="card">
          <span className="title">Perfil-base</span>
          <form onSubmit={saveProfile}>
            <input required value={editLabel} onChange={(event) => setEditLabel(event.target.value)} placeholder="Nome" />
            <input required value={editProfession} onChange={(event) => setEditProfession(event.target.value)} placeholder="Profissão" />
            <input value={editRoles} onChange={(event) => setEditRoles(event.target.value)} placeholder="Cargos-alvo" />
            <input value={editLocations} onChange={(event) => setEditLocations(event.target.value)} placeholder="Localidades" />
            <input value={editWorkModels} onChange={(event) => setEditWorkModels(event.target.value)} placeholder="Modelos de trabalho" />
            <input value={editGaps} onChange={(event) => setEditGaps(event.target.value)} placeholder="Gaps confirmados" />
            <div className="grid-2">
              <input type="number" min="0" value={editSalaryMin} onChange={(event) => setEditSalaryMin(event.target.value)} placeholder="Salário mínimo BRL" />
              <input type="number" min="0" value={editSalaryMax} onChange={(event) => setEditSalaryMax(event.target.value)} placeholder="Salário máximo BRL" />
            </div>
            <button>Salvar nova versão</button>
          </form>
          <details>
            <summary>Histórico de versões ({versions.length})</summary>
            {versions.map((version) => <p key={version.id} className="hint" style={{ marginTop: "var(--space-xs)" }}><strong>v{version.number} · {version.label}</strong><br />{new Date(version.created_at).toLocaleString("pt-BR")} · {version.target_roles.join(", ") || "sem cargos"}</p>)}
          </details>
        </article>}

        <div className="grid-2">
          <article className="card">
            <span className="title">Safety</span>
            <button className={safety.kill_switch_enabled ? undefined : "danger"} onClick={toggleKillSwitch}>{safety.kill_switch_enabled ? "Retomar automação" : "Pausar automação"}</button>
            <form onSubmit={saveDailyLimit}>
              <label>Teto diário<input type="number" min="0" value={dailyLimit} onChange={(event) => setDailyLimit(event.target.value)} /></label>
              <button className="secondary">Salvar teto</button>
            </form>
          </article>

          <article className="card">
            <span className="title">Fila manual</span>
            {reviews.length ? <div className="review-list">{reviews.map((review) => <div className="review-item" key={review.id}>
              <div>
                <p>{review.reason}</p>
                <span className={`pill ${review.status === "pendente" ? "pill-attention" : "pill-neutral"}`}>{review.status}</span>
              </div>
              {review.status === "pendente" && <div className="actions"><button className="secondary" onClick={() => decideReview(review, true)}>Aprovar</button><button className="danger" onClick={() => decideReview(review, false)}>Rejeitar</button></div>}
            </div>)}</div> : <p className="hint">Fila vazia.</p>}
          </article>
        </div>

        <article className="card">
          <span className="title">Plataformas</span>
          <div className="platform-grid">{platforms.map((platform) => <div className="platform" key={platform.id}>
            <strong>{platform.platform}</strong>
            <label><input type="checkbox" checked={platform.discovery_enabled} onChange={() => updatePlatform(platform, "discovery_enabled")} /> Discovery</label>
            <label><input type="checkbox" checked={platform.submission_enabled} onChange={() => updatePlatform(platform, "submission_enabled")} /> Submission</label>
            <span className={`pill ${platform.account_configured ? "pill-safe" : "pill-neutral"}`}>{platform.account_configured ? "conta configurada" : "sem conta"}</span>
            {platform.automation_block_reason && <span className="hint">{platform.automation_block_reason}</span>}
          </div>)}</div>
        </article>

        <article className="card">
          <span className="title">Vaga manual (LinkedIn)</span>
          <p className="hint">O Scout apenas avalia e gera material; nunca acessa ou automatiza o LinkedIn.</p>
          <form onSubmit={evaluateManualJob}>
            <input required value={jobTitle} onChange={(event) => setJobTitle(event.target.value)} placeholder="Título da vaga" />
            <textarea required value={jobText} onChange={(event) => setJobText(event.target.value)} placeholder="Cole a descrição completa da vaga" />
            <button>Avaliar vaga</button>
          </form>
          {evaluation && <div className="salary-result">
            <p>Score: {evaluation.score ?? "não calculado"} · {evaluation.decision}{evaluation.reason && ` · ${evaluation.reason}`}</p>
            {evaluation.score !== null && <button className="secondary" onClick={generateMaterials}>Gerar currículo e respostas</button>}
          </div>}
          {materials && <div className="salary-result">
            <a className="download" href={`${api}/profiles/${selectedId}/resumes/${materials.resume.id}/download`}>Baixar currículo DOCX</a>
            {materials.answers.map((answer) => <p key={answer.question}><strong>{answer.question}</strong><br />{answer.answer}</p>)}
          </div>}
        </article>

        <article className="card">
          <span className="title">Auditoria</span>
          <form className="audit-filters" onSubmit={filterAudit}>
            <label>De<input type="date" value={auditFrom} onChange={(event) => setAuditFrom(event.target.value)} /></label>
            <label>Até<input type="date" value={auditTo} onChange={(event) => setAuditTo(event.target.value)} /></label>
            <label>Plataforma<select value={auditPlatform} onChange={(event) => setAuditPlatform(event.target.value)}><option value="">Todas</option>{platforms.map((platform) => <option key={platform.platform} value={platform.platform}>{platform.platform}</option>)}</select></label>
            <button className="secondary">Filtrar auditoria</button>
          </form>
          {audit.length ? <div className="audit-list">{audit.slice(0, 50).map((event) => <div className="audit-row" key={event.id}>
            <span>{event.event_type}{typeof event.payload.platform === "string" && ` · ${event.payload.platform}`}</span>
            <span className="timestamp">{new Date(event.occurred_at).toLocaleString("pt-BR")}</span>
          </div>)}</div> : <p className="hint">Nenhum evento para os filtros.</p>}
        </article>
      </> : <article className="card empty-state">
        <span className="title">Comece por um perfil</span>
        <p className="hint">Crie ou selecione um perfil na barra lateral.</p>
      </article>}
    </main>
  </div>;
}

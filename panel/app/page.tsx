"use client";

import { FormEvent, useEffect, useState } from "react";
import Image from "next/image";
import { api, request } from "./lib/api";
import type { Audit, Evaluation, Materials, Notice, Platform, PlatformField, Profile, ProfileSettings, ProfileVersion, Review, Safety, Wizard } from "./lib/types";
import { normalizeAttributes, questionKey, split, stringList } from "./lib/format";
import { Feedback } from "./components/Feedback";
import { ConfirmDialog, type ConfirmRequest } from "./components/ConfirmDialog";
import { StatusStrip } from "./components/StatusStrip";
import { Sidebar } from "./components/Sidebar";
import { WizardPanel, type WizardForm } from "./components/Wizard";
import { ProfileBaseCard, type ProfileForm } from "./components/ProfileBaseCard";
import { SafetyCard } from "./components/SafetyCard";
import { ReviewQueueCard } from "./components/ReviewQueueCard";
import { PlatformsCard } from "./components/PlatformsCard";
import { ManualJobCard } from "./components/ManualJobCard";
import { AuditCard } from "./components/AuditCard";

export default function Home() {
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [booting, setBooting] = useState(true);
  const [bootError, setBootError] = useState("");
  const [safety, setSafety] = useState<Safety | null>(null);
  const [settings, setSettings] = useState<ProfileSettings | null>(null);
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
  const [questionAnswers, setQuestionAnswers] = useState<Record<string, string>>({});
  const [uploading, setUploading] = useState(false);
  const [suggestingCareers, setSuggestingCareers] = useState(false);
  const [researchingSalary, setResearchingSalary] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [savingProfile, setSavingProfile] = useState(false);
  const [evaluating, setEvaluating] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [modePending, setModePending] = useState(false);
  const [platformPending, setPlatformPending] = useState<string | null>(null);
  const [jobTitle, setJobTitle] = useState("");
  const [jobText, setJobText] = useState("");
  const [evaluation, setEvaluation] = useState<Evaluation | null>(null);
  const [materials, setMaterials] = useState<Materials | null>(null);
  const [notice, setNotice] = useState<Notice | null>(null);
  const [reviewError, setReviewError] = useState("");
  const [dialog, setDialog] = useState<ConfirmRequest | null>(null);

  const proposedGaps = wizard?.extracted_proposal.proposed_gaps ?? [];
  const notify = (kind: Notice["kind"], text: string) => setNotice({ kind, text });
  const askConfirm = (config: ConfirmRequest) => setDialog(config);

  async function loadProfiles(preferred?: string) {
    const data = await request<Profile[]>("/profiles");
    setProfiles(data);
    const saved = preferred ?? window.localStorage.getItem("scout.activeProfile");
    setSelectedId(data.find((profile) => profile.id === saved)?.id ?? data[0]?.id ?? "");
  }

  async function loadProfileData(profileId: string) {
    if (!profileId) return;
    setEvaluation(null);
    setMaterials(null);
    setReviewError("");
    const [nextSafety, nextReviews, nextAudit, nextPlatforms, nextVersions, nextWizards, nextSettings] = await Promise.all([
      request<Safety>(`/profiles/${profileId}/safety`),
      request<Review[]>(`/profiles/${profileId}/manual-review`),
      request<Audit[]>(`/profiles/${profileId}/audit-logs`),
      request<Platform[]>(`/profiles/${profileId}/platforms`),
      request<ProfileVersion[]>(`/profiles/${profileId}/versions`),
      request<Wizard[]>(`/profiles/${profileId}/onboarding`),
      request<ProfileSettings>(`/profiles/${profileId}/settings`).catch(() => null),
    ]);
    const profile = profiles.find((item) => item.id === profileId);
    const activeVersion = nextVersions.find((version) => version.id === profile?.current_version_id) ?? nextVersions[0] ?? null;
    setSafety(nextSafety); setSettings(nextSettings); setDailyLimit(String(nextSafety.daily_submission_limit)); setReviews(nextReviews); setAudit(nextAudit); setPlatforms(nextPlatforms); setVersions(nextVersions); setCurrentVersion(activeVersion);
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

  function selectProfile(id: string) {
    setSelectedId(id);
    setNotice(null);
    setEvaluation(null);
    setMaterials(null);
  }

  async function boot() {
    setBooting(true); setBootError("");
    try { await loadProfiles(); }
    catch (error) { setBootError((error as Error).message); }
    finally { setBooting(false); }
  }

  useEffect(() => { boot(); }, []);
  useEffect(() => { if (selectedId) { window.localStorage.setItem("scout.activeProfile", selectedId); loadProfileData(selectedId).catch((error) => notify("error", error.message)); } }, [selectedId]);

  async function filterAudit(event: FormEvent) {
    event.preventDefault();
    if (!selectedId) return;
    try {
      const params = new URLSearchParams();
      if (auditFrom) params.set("date_from", new Date(`${auditFrom}T00:00:00`).toISOString());
      if (auditTo) params.set("date_to", new Date(`${auditTo}T23:59:59.999`).toISOString());
      if (auditPlatform) params.set("platform", auditPlatform);
      setAudit(await request<Audit[]>(`/profiles/${selectedId}/audit-logs?${params.toString()}`));
    } catch (error) { notify("error", (error as Error).message); }
  }

  async function clearAuditFilters() {
    setAuditFrom(""); setAuditTo(""); setAuditPlatform("");
    if (!selectedId) return;
    try { setAudit(await request<Audit[]>(`/profiles/${selectedId}/audit-logs`)); }
    catch (error) { notify("error", (error as Error).message); }
  }

  const profileForm: ProfileForm = { editLabel, editProfession, editRoles, editLocations, editWorkModels, editGaps, editSalaryMin, editSalaryMax };
  const updateProfileForm = (field: keyof ProfileForm, value: string) => {
    const setters: Record<keyof ProfileForm, (v: string) => void> = { editLabel: setEditLabel, editProfession: setEditProfession, editRoles: setEditRoles, editLocations: setEditLocations, editWorkModels: setEditWorkModels, editGaps: setEditGaps, editSalaryMin: setEditSalaryMin, editSalaryMax: setEditSalaryMax };
    setters[field](value);
  };

  const wizardForm: WizardForm = { label, profession, roles, locations, workModels, knownGaps, salaryMin, salaryMax, applicationMode };
  const updateWizardForm = (field: keyof WizardForm, value: string) => {
    const setters: Record<keyof WizardForm, (v: string) => void> = { label: setLabel, profession: setProfession, roles: setRoles, locations: setLocations, workModels: setWorkModels, knownGaps: setKnownGaps, salaryMin: setSalaryMin, salaryMax: setSalaryMax, applicationMode: setApplicationMode };
    setters[field](value);
  };

  async function saveProfile(event: FormEvent) {
    event.preventDefault();
    if (!selectedId || !currentVersion) return;
    if (editSalaryMin !== "" && editSalaryMax !== "" && Number(editSalaryMin) > Number(editSalaryMax)) return;
    setSavingProfile(true);
    try {
      await request<Profile>(`/profiles/${selectedId}`, { method: "PUT", body: JSON.stringify({ label: editLabel, profession: editProfession, target_roles: split(editRoles), locations: split(editLocations), work_models: split(editWorkModels), known_gaps: split(editGaps), salary_min_brl: editSalaryMin === "" ? null : Number(editSalaryMin), salary_max_brl: editSalaryMax === "" ? null : Number(editSalaryMax), attributes: currentVersion.attributes }) });
      await loadProfiles(selectedId); await loadProfileData(selectedId);
      notify("success", "Nova versão do perfil salva; o histórico anterior foi preservado.");
    } catch (error) { notify("error", (error as Error).message); }
    finally { setSavingProfile(false); }
  }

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
    setQuestionAnswers({});
    setReviewError("");
    setResumeFile(null);
    notify("success", "Currículo extraído. Confirme nome e profissão, decida cada gap e veja os cargos sugeridos antes da pesquisa salarial.");
  }

  async function sendResume(event: FormEvent) {
    event.preventDefault();
    if (!resumeFile) return;
    setUploading(true);
    try {
      if (wizard && wizard.stage === "upload") {
        await processResumeUpload(wizard, resumeFile);
        return;
      }
      const created = await request<Wizard>("/profiles/onboarding", { method: "POST", body: JSON.stringify({ external_processing_notice_shown: true }) });
      await loadProfiles(created.profile_id);
      await processResumeUpload(created, resumeFile);
    } catch (error) { notify("error", (error as Error).message); }
    finally { setUploading(false); }
  }

  async function suggestCareers() {
    if (!wizard) return;
    setSuggestingCareers(true);
    try {
      setWizard(await request<Wizard>(`/profiles/${wizard.profile_id}/onboarding/${wizard.id}/career-suggestions`, { method: "POST" }));
      notify("success", "Sugestões de cargos prontas. Use as que fizerem sentido.");
    } catch (error) { notify("error", (error as Error).message); }
    finally { setSuggestingCareers(false); }
  }

  function useSuggestedRole(role: string) {
    const current = split(roles);
    if (!current.includes(role)) setRoles([...current, role].join(", "));
  }

  function handleGapDecision(gapId: string, decision: "confirmado" | "rejeitado") {
    setReviewError("");
    setGapDecisions((current) => ({ ...current, [gapId]: decision }));
  }

  function handleQuestionAnswer(key: string, value: string) {
    setReviewError("");
    setQuestionAnswers((current) => ({ ...current, [key]: value }));
  }

  async function researchSalary(event: FormEvent) {
    event.preventDefault();
    if (!wizard || !roles) return;
    const undecided = proposedGaps.filter((gap) => !gapDecisions[gap.id]);
    if (undecided.length) { setReviewError(`Falta decidir ${undecided.length === 1 ? "1 gap" : `${undecided.length} gaps`} — confirme ou rejeite cada um acima.`); return; }
    const unanswered = wizard.questions.filter((question, index) => question.required && !questionAnswers[questionKey(question, index)]?.trim());
    if (unanswered.length) { setReviewError(unanswered.length === 1 ? "Responda a pergunta obrigatória marcada com * no card “Revisão do currículo”." : `Responda as ${unanswered.length} perguntas obrigatórias marcadas com * no card “Revisão do currículo”.`); return; }
    const confirmedGapIds = proposedGaps.filter((gap) => gapDecisions[gap.id] === "confirmado").map((gap) => gap.id);
    const rejectedGapIds = proposedGaps.filter((gap) => gapDecisions[gap.id] === "rejeitado").map((gap) => gap.id);
    setResearchingSalary(true);
    try {
      await request<Wizard>(`/profiles/${wizard.profile_id}/onboarding/${wizard.id}/answers`, { method: "PUT", body: JSON.stringify({ answers: { target_roles: split(roles), locations: split(locations), work_models: split(workModels), ...questionAnswers }, confirmed_gap_ids: confirmedGapIds, rejected_gap_ids: rejectedGapIds, confirmed_known_gaps: split(knownGaps) }) });
      const researched = await request<Wizard>(`/profiles/${wizard.profile_id}/onboarding/${wizard.id}/salary-research`, { method: "POST", body: JSON.stringify({ target_role: split(roles)[0], location: split(locations)[0] }) });
      setWizard(researched);
      if (typeof researched.salary_research.suggested_min_brl === "number") setSalaryMin(String(researched.salary_research.suggested_min_brl));
      if (typeof researched.salary_research.suggested_max_brl === "number") setSalaryMax(String(researched.salary_research.suggested_max_brl));
      if (researched.salary_research.manual_salary_required) notify("warning", "Não houve duas fontes independentes. Informe a faixa manualmente.");
      else if (researched.salary_research.unverified) notify("warning", "Sem fonte confiável — a IA gerou uma estimativa. Revise antes de confirmar.");
      else notify("success", "Faixa pesquisada. Revise as fontes e ajuste os valores se necessário.");
    } catch (error) { notify("error", (error as Error).message); }
    finally { setResearchingSalary(false); }
  }

  async function confirmOnboarding(event: FormEvent) {
    event.preventDefault();
    if (!wizard || wizard.stage !== "pronto" || !roles || !salaryMin || !salaryMax) return;
    if (Number(salaryMin) > Number(salaryMax)) return;
    if (applicationMode === "automatico") {
      askConfirm({
        title: "Ativar perfil em modo automático?",
        body: "Depois de ativado, o Scout enviará candidaturas sem você revisar uma a uma, até o teto diário. Vagas com gap confirmado sempre vão para revisão. Você pode mudar o modo depois no card Safety.",
        confirmLabel: "Ativar em modo automático",
        action: runConfirmOnboarding,
      });
      return;
    }
    await runConfirmOnboarding();
  }

  async function runConfirmOnboarding() {
    if (!wizard) return;
    const confirmedGapIds = proposedGaps.filter((gap) => gapDecisions[gap.id] === "confirmado").map((gap) => gap.id);
    setConfirming(true);
    try {
      const confirmed = await request<Wizard>(`/profiles/${wizard.profile_id}/onboarding/${wizard.id}/confirm`, { method: "POST", body: JSON.stringify({ label, profession, target_roles: split(roles), locations: split(locations), work_models: split(workModels), salary_min_brl: Number(salaryMin), salary_max_brl: Number(salaryMax), application_mode: applicationMode, confirmed_gap_ids: confirmedGapIds, attributes: normalizeAttributes(wizard.extracted_proposal.attributes) }) });
      setWizard(confirmed); await loadProfiles(confirmed.profile_id); await loadProfileData(confirmed.profile_id);
      notify("success", applicationMode === "automatico" ? "Perfil confirmado e ativado em modo automático — o Scout enviará até o teto diário." : "Perfil confirmado e ativado em modo de revisão manual — você aprova cada envio.");
    } catch (error) { notify("error", (error as Error).message); }
    finally { setConfirming(false); }
  }

  function requestKillSwitchToggle() {
    if (!selectedId || !safety) return;
    const pausing = !safety.kill_switch_enabled;
    askConfirm({
      title: pausing ? "Pausar automação?" : "Retomar automação?",
      body: pausing
        ? "Nenhuma candidatura será enviada enquanto a automação estiver pausada. A descoberta de vagas continua, e você pode retomar quando quiser."
        : "O Scout volta a operar conforme o modo do perfil e o teto diário de envios.",
      confirmLabel: pausing ? "Pausar automação" : "Retomar automação",
      tone: pausing ? "danger" : "primary",
      action: async () => {
        try {
          await request<Safety>(`/profiles/${selectedId}/safety/kill-switch`, { method: "PUT", body: JSON.stringify({ enabled: pausing }) });
          await loadProfileData(selectedId);
          notify(pausing ? "warning" : "success", pausing ? "Automação pausada — nenhum envio até você retomar." : "Automação retomada.");
        } catch (error) { notify("error", (error as Error).message); }
      },
    });
  }

  async function saveDailyLimit(event: FormEvent) {
    event.preventDefault();
    const limit = Number(dailyLimit);
    if (!selectedId || !Number.isInteger(limit) || limit < 0) return;
    try {
      await request(`/profiles/${selectedId}/safety/daily-limit`, { method: "PUT", body: JSON.stringify({ limit }) });
      await loadProfileData(selectedId);
      notify("success", `Teto diário atualizado para ${limit} envio${limit === 1 ? "" : "s"}.`);
    } catch (error) { notify("error", (error as Error).message); }
  }

  function requestModeChange(nextMode: string) {
    if (!selectedId || !settings || nextMode === settings.application_mode) return;
    if (nextMode === "automatico") {
      askConfirm({
        title: "Ativar modo automático?",
        body: "O Scout passará a enviar candidaturas sem você revisar uma a uma, até o teto diário. Vagas com gap confirmado sempre vão para revisão.",
        confirmLabel: "Ativar automático",
        action: () => applyModeChange(nextMode),
      });
    } else {
      applyModeChange(nextMode);
    }
  }

  async function applyModeChange(nextMode: string) {
    if (!selectedId) return;
    setModePending(true);
    try {
      await request<ProfileSettings>(`/profiles/${selectedId}/settings`, { method: "PATCH", body: JSON.stringify({ application_mode: nextMode }) });
      await loadProfileData(selectedId);
      notify(nextMode === "automatico" ? "warning" : "success", nextMode === "automatico" ? "Modo automático ativo — o Scout enviará sem revisão uma a uma, até o teto diário." : "Modo de revisão manual ativo — você aprova cada envio.");
    } catch (error) { notify("error", (error as Error).message); }
    finally { setModePending(false); }
  }

  function requestReviewDecision(review: Review, approved: boolean) {
    if (!selectedId) return;
    askConfirm({
      title: approved ? "Aprovar este item?" : "Rejeitar este item?",
      body: approved
        ? "O item segue para a próxima etapa — geração de material ou envio, conforme o modo do perfil."
        : "O item será descartado da fila e nenhuma candidatura será enviada para ele.",
      confirmLabel: approved ? "Aprovar" : "Rejeitar",
      tone: approved ? "primary" : "danger",
      action: async () => {
        try {
          await request(`/profiles/${selectedId}/manual-review/${review.id}/${approved ? "approve" : "reject"}`, { method: "POST" });
          await loadProfileData(selectedId);
          notify("success", approved ? "Item aprovado — segue para a próxima etapa." : "Item rejeitado e descartado da fila.");
        } catch (error) { notify("error", (error as Error).message); }
      },
    });
  }

  function requestPlatformToggle(platform: Platform, field: PlatformField) {
    if (!selectedId) return;
    const enabling = !platform[field];
    if (field === "submission_enabled" && enabling) {
      askConfirm({
        title: `Habilitar envios na ${platform.platform}?`,
        body: "O Scout poderá enviar candidaturas reais nesta plataforma — sempre respeitando o modo do perfil, o teto diário e o kill switch.",
        confirmLabel: "Habilitar envios",
        action: () => applyPlatformToggle(platform, field),
      });
    } else {
      applyPlatformToggle(platform, field);
    }
  }

  async function applyPlatformToggle(platform: Platform, field: PlatformField) {
    if (!selectedId) return;
    const key = `${platform.platform}:${field}`;
    setPlatformPending(key);
    try {
      await request(`/profiles/${selectedId}/platforms/${platform.platform}`, { method: "PATCH", body: JSON.stringify({ [field]: !platform[field] }) });
      await loadProfileData(selectedId);
      notify("success", `${platform.platform}: ${field === "discovery_enabled" ? "descoberta de vagas" : "envio de candidaturas"} ${platform[field] ? "desabilitado" : "habilitado"}.`);
    } catch (error) { notify("error", `Não foi possível atualizar ${platform.platform}. ${(error as Error).message}`); }
    finally { setPlatformPending(null); }
  }

  async function evaluateManualJob(event: FormEvent) {
    event.preventDefault();
    if (!selectedId) return;
    setEvaluating(true);
    try {
      const result = await request<Evaluation>(`/profiles/${selectedId}/evaluations`, { method: "POST", body: JSON.stringify({ job: { source: "linkedin_manual", url: `manual://linkedin/${Date.now()}`, title: jobTitle, description: jobText } }) });
      setEvaluation(result); setMaterials(null);
      notify("success", "Vaga avaliada. LinkedIn permanece sem automação.");
    } catch (error) { notify("error", (error as Error).message); }
    finally { setEvaluating(false); }
  }

  async function generateMaterials() {
    if (!selectedId || !evaluation) return;
    setGenerating(true);
    try {
      setMaterials(await request<Materials>(`/profiles/${selectedId}/evaluations/${evaluation.id}/materials`, { method: "POST", body: JSON.stringify({ screening_questions: ["Qual sua pretensão salarial?", "Qual sua disponibilidade?"] }) }));
      notify("success", "Currículo e respostas gerados — revise antes de enviar.");
    } catch (error) { notify("error", (error as Error).message); }
    finally { setGenerating(false); }
  }

  const pendingReviewCount = reviews.filter((review) => review.status === "pendente").length;

  return (
    <div className="shell">
      <header className="topbar">
        <div className="brand-lockup">
          <Image className="brand-logo" src="/brand/scout-logo.png" alt="Scout" width={1444} height={469} priority />
          <span className="brand-context">Painel local · candidaturas seguras</span>
        </div>
      </header>

      <Sidebar profiles={profiles} selectedId={selectedId} onSelectProfile={selectProfile} resumeFile={resumeFile} onResumeFile={setResumeFile} uploading={uploading} onSendResume={sendResume} />

      <main className="main">
        <Feedback notice={notice} onDismiss={() => setNotice(null)} />

        {booting ? (
          <div className="boot-loading" aria-label="Carregando painel">
            <div className="skeleton-strip" />
            <div className="skeleton-block" />
            <div className="skeleton-block" />
          </div>
        ) : bootError ? (
          <article className="card empty-state">
            <span className="title">Não foi possível falar com a API local</span>
            <p className="hint">{bootError} Verifique se o backend está rodando em {api} e tente novamente.</p>
            <button className="secondary" onClick={boot}>Tentar novamente</button>
          </article>
        ) : <>
          {safety && <StatusStrip safety={safety} mode={settings?.application_mode ?? null} pendingReviewCount={pendingReviewCount} />}

          {wizard && wizard.stage !== "confirmado" ? (
            <WizardPanel
              wizard={wizard}
              form={wizardForm}
              onFormChange={updateWizardForm}
              gapDecisions={gapDecisions}
              onGapDecision={handleGapDecision}
              questionAnswers={questionAnswers}
              onQuestionAnswer={handleQuestionAnswer}
              suggestingCareers={suggestingCareers}
              researchingSalary={researchingSalary}
              confirming={confirming}
              reviewError={reviewError}
              onSuggestCareers={suggestCareers}
              onUseSuggestedRole={useSuggestedRole}
              onResearchSalary={researchSalary}
              onConfirm={confirmOnboarding}
            />
          ) : selectedId && safety ? <>
            {currentVersion && <ProfileBaseCard form={profileForm} onFormChange={updateProfileForm} versions={versions} saving={savingProfile} onSave={saveProfile} />}

            <div className="grid-2">
              <SafetyCard safety={safety} mode={settings?.application_mode ?? null} dailyLimit={dailyLimit} onDailyLimit={setDailyLimit} modePending={modePending} onToggleKillSwitch={requestKillSwitchToggle} onSaveDailyLimit={saveDailyLimit} onChangeMode={requestModeChange} />
              <ReviewQueueCard reviews={reviews} onDecide={requestReviewDecision} />
            </div>

            <PlatformsCard platforms={platforms} pendingKey={platformPending} onToggle={requestPlatformToggle} />

            <ManualJobCard profileId={selectedId} jobTitle={jobTitle} jobText={jobText} onJobTitle={setJobTitle} onJobText={setJobText} evaluating={evaluating} evaluation={evaluation} materials={materials} generating={generating} onEvaluate={evaluateManualJob} onGenerateMaterials={generateMaterials} />

            <AuditCard audit={audit} auditFrom={auditFrom} auditTo={auditTo} auditPlatform={auditPlatform} onAuditFrom={setAuditFrom} onAuditTo={setAuditTo} onAuditPlatform={setAuditPlatform} platforms={platforms} onFilter={filterAudit} onClearFilters={clearAuditFilters} />
          </> : (
            <article className="card empty-state">
              <span className="title">Comece por um perfil</span>
              <p className="hint">{profiles.length ? "Selecione um perfil na barra lateral." : "Envie um currículo pela barra lateral para criar o primeiro perfil."}</p>
            </article>
          )}
        </>}
      </main>

      <ConfirmDialog request={dialog} onClose={() => setDialog(null)} />
    </div>
  );
}

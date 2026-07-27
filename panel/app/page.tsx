"use client";

import { FormEvent, startTransition, useEffect, useState } from "react";
import Image from "next/image";
import { api, request } from "./lib/api";
import type {
  ApplicationSummary,
  AuthUser,
  Audit,
  DiscoveryRun,
  Evaluation,
  Materials,
  Notice,
  Opportunity,
  Platform,
  PlatformField,
  Profile,
  ProfileSettings,
  ProfileVersion,
  Review,
  Safety,
  SourceHealth,
  Subscription,
  UsageSummary,
  Wizard,
} from "./lib/types";
import { isWorkModel, normalizeAttributes, questionKey, split, stringList } from "./lib/format";
import { Feedback } from "./components/Feedback";
import { ConfirmDialog, type ConfirmRequest } from "./components/ConfirmDialog";
import { Sidebar, type WorkspaceSection } from "./components/Sidebar";
import { WizardPanel, type WizardForm } from "./components/Wizard";
import { ProfileBaseCard, type ProfileForm } from "./components/ProfileBaseCard";
import { SafetyCard } from "./components/SafetyCard";
import { PlatformsCard } from "./components/PlatformsCard";
import { PlatformConfigModal } from "./components/PlatformConfigModal";
import { AuditCard } from "./components/AuditCard";
import { PublicLanding } from "./components/PublicLanding";
import { AccountGate } from "./components/AccountGate";
import { TodayWorkspace } from "./components/TodayWorkspace";
import { OpportunitiesWorkspace } from "./components/OpportunitiesWorkspace";
import { ApplicationsWorkspace } from "./components/ApplicationsWorkspace";

const SECTION_CONTEXT: Record<WorkspaceSection, string> = {
  hoje: "Hoje",
  oportunidades: "Oportunidades",
  candidaturas: "Candidaturas",
  perfil: "Perfil de busca",
  configuracoes: "Configurações",
};

export default function Home() {
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [authUser, setAuthUser] = useState<AuthUser | null>(null);
  const [subscription, setSubscription] = useState<Subscription | null>(null);
  const [usage, setUsage] = useState<UsageSummary | null>(null);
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
  const [workModels, setWorkModels] = useState("remoto,hibrido,presencial");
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
  const [discardingDraft, setDiscardingDraft] = useState(false);
  const [deletingProfile, setDeletingProfile] = useState(false);
  const [evaluating, setEvaluating] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [modePending, setModePending] = useState(false);
  const [platformPending, setPlatformPending] = useState<string | null>(null);
  const [platformHealth, setPlatformHealth] = useState<Record<string, SourceHealth>>({});
  const [configuringPlatform, setConfiguringPlatform] = useState<Platform | null>(null);
  const [activeSection, setActiveSection] = useState<WorkspaceSection>("hoje");
  const [savingCredential, setSavingCredential] = useState(false);
  const [surface, setSurface] = useState<"landing" | "workspace">("landing");
  const [accountGateOpen, setAccountGateOpen] = useState(false);
  const [accountName, setAccountName] = useState("");
  const [accountEmail, setAccountEmail] = useState("");
  const [accountPassword, setAccountPassword] = useState("");
  const [accountMode, setAccountMode] = useState<"register" | "login">("register");
  const [authenticating, setAuthenticating] = useState(false);
  const [jobTitle, setJobTitle] = useState("");
  const [jobText, setJobText] = useState("");
  const [evaluation, setEvaluation] = useState<Evaluation | null>(null);
  const [materials, setMaterials] = useState<Materials | null>(null);
  const [discoveryRun, setDiscoveryRun] = useState<DiscoveryRun | null>(null);
  const [opportunities, setOpportunities] = useState<Opportunity[]>([]);
  const [applications, setApplications] = useState<ApplicationSummary[]>([]);
  const [selectedOpportunity, setSelectedOpportunity] = useState<Opportunity | null>(null);
  const [manualOpportunityOpen, setManualOpportunityOpen] = useState(false);
  const [preparingEvaluationId, setPreparingEvaluationId] = useState<string | null>(null);
  const [notice, setNotice] = useState<Notice | null>(null);
  const [reviewError, setReviewError] = useState("");
  const [dialog, setDialog] = useState<ConfirmRequest | null>(null);

  const proposedGaps = wizard?.extracted_proposal.proposed_gaps ?? [];
  const notify = (kind: Notice["kind"], text: string) => setNotice({ kind, text });
  const askConfirm = (config: ConfirmRequest) => setDialog(config);

  async function loadProfiles(preferred?: string) {
    const profile = await request<Profile | null>("/me/profile");
    const data = profile ? [profile] : [];
    setProfiles(data);
    const saved = preferred ?? window.localStorage.getItem("scout.activeProfile");
    setSelectedId(data.find((profile) => profile.id === saved)?.id ?? data[0]?.id ?? "");
    return data;
  }

  async function loadProfileData(profileId: string) {
    if (!profileId) return;
    setEvaluation(null);
    setMaterials(null);
    setReviewError("");

    const [
      profile,
      nextSafety,
      nextReviews,
      nextAudit,
      nextPlatforms,
      nextVersions,
      nextWizards,
      nextSettings,
      nextDiscoveryRun,
      nextOpportunities,
      nextApplications,
    ] = await Promise.all([
      request<Profile>(`/profiles/${profileId}`),
      request<Safety>(`/profiles/${profileId}/safety`),
      request<Review[]>(`/profiles/${profileId}/manual-review`),
      request<Audit[]>(`/profiles/${profileId}/audit-logs`),
      request<Platform[]>(`/profiles/${profileId}/platforms`),
      request<ProfileVersion[]>(`/profiles/${profileId}/versions`),
      request<Wizard[]>(`/profiles/${profileId}/onboarding`),
      request<ProfileSettings>(`/profiles/${profileId}/settings`).catch(() => null),
      request<DiscoveryRun | null>("/me/discovery-runs/latest").catch(() => null),
      request<Opportunity[]>("/me/opportunities").catch(() => []),
      request<ApplicationSummary[]>("/me/applications").catch(() => []),
    ]);

    const activeVersion =
      nextVersions.find((version) => version.id === profile.current_version_id) ?? nextVersions[0] ?? null;

    setSafety(nextSafety);
    setSettings(nextSettings);
    setDailyLimit(String(nextSafety.daily_submission_limit));
    setReviews(nextReviews);
    setAudit(nextAudit);
    setPlatforms(nextPlatforms);
    setVersions(nextVersions);
    setCurrentVersion(activeVersion);
    setDiscoveryRun(nextDiscoveryRun);
    setOpportunities(nextOpportunities);
    setApplications(nextApplications);
    setSelectedOpportunity(null);

    const healthEntries = await Promise.all(
      nextPlatforms.map((platform) => request<SourceHealth>(`/sources/${platform.platform}/health`).catch(() => null)),
    );
    setPlatformHealth(
      Object.fromEntries(
        healthEntries
          .filter((entry): entry is SourceHealth => entry !== null)
          .map((entry) => [entry.platform, entry]),
      ),
    );

    if (activeVersion) {
      setEditLabel(activeVersion.label);
      setEditProfession(activeVersion.profession);
      setEditRoles(activeVersion.target_roles.join(", "));
      setEditLocations(activeVersion.locations.filter((item) => !isWorkModel(item)).join(", "));
      setEditWorkModels(activeVersion.work_models.join(", "));
      setEditGaps(activeVersion.known_gaps.join(", "));
      setEditSalaryMin(activeVersion.salary_min_brl === null ? "" : String(activeVersion.salary_min_brl));
      setEditSalaryMax(activeVersion.salary_max_brl === null ? "" : String(activeVersion.salary_max_brl));
    }

    const resumable = profile.status === "rascunho" ? nextWizards.find((item) => item.stage !== "confirmado") ?? null : null;
    setWizard(resumable);

    if (resumable) {
      setLabel(typeof resumable.extracted_proposal.full_name === "string" ? resumable.extracted_proposal.full_name ?? "" : "");
      setProfession(typeof resumable.extracted_proposal.profession_headline === "string" ? resumable.extracted_proposal.profession_headline ?? "" : "");
      setRoles(
        (
          stringList(resumable.answers.target_roles).length
            ? stringList(resumable.answers.target_roles)
            : stringList(resumable.extracted_proposal.target_roles_suggested)
        ).join(", "),
      );
      setLocations(
        (
          stringList(resumable.answers.locations).length
            ? stringList(resumable.answers.locations)
            : stringList(resumable.extracted_proposal.locations_suggested)
        ).join(", ") || "Brasil",
      );
      setWorkModels(stringList(resumable.answers.work_models).join(", ") || "remoto, hibrido, presencial");
      setKnownGaps(stringList(resumable.answers.known_gaps).join(", "));
      setGapDecisions(
        Object.fromEntries([
          ...stringList(resumable.answers.confirmed_gap_ids).map((id) => [id, "confirmado"] as const),
          ...stringList(resumable.answers.rejected_gap_ids).map((id) => [id, "rejeitado"] as const),
        ]),
      );
      if (typeof resumable.salary_research.suggested_min_brl === "number") setSalaryMin(String(resumable.salary_research.suggested_min_brl));
      if (typeof resumable.salary_research.suggested_max_brl === "number") setSalaryMax(String(resumable.salary_research.suggested_max_brl));
    }
  }

  function selectProfile(id: string) {
    setSelectedId(id);
    setActiveSection("hoje");
    setNotice(null);
    setEvaluation(null);
    setMaterials(null);
    setAccountGateOpen(false);
    startTransition(() => setSurface("workspace"));
  }

  async function boot() {
    setBooting(true);
    setBootError("");
    try {
      const user = await request<AuthUser>("/auth/me");
      setAuthUser(user);
      const [nextSubscription, nextUsage] = await Promise.all([
        request<Subscription>("/me/subscription"),
        request<UsageSummary>("/me/usage"),
      ]);
      setSubscription(nextSubscription);
      setUsage(nextUsage);
      const data = await loadProfiles();
      const preferredSurface = window.localStorage.getItem("scout.surface");
      if (preferredSurface === "workspace" && data.length > 0) setSurface("workspace");
    } catch {
      setAuthUser(null);
      setProfiles([]);
      setSelectedId("");
    } finally {
      setBooting(false);
    }
  }

  useEffect(() => {
    boot();
  }, []);

  useEffect(() => {
    if (selectedId) {
      window.localStorage.setItem("scout.activeProfile", selectedId);
      loadProfileData(selectedId).catch((error) => notify("error", error.message));
    }
  }, [selectedId]);

  useEffect(() => {
    if (!booting) window.localStorage.setItem("scout.surface", surface);
  }, [booting, surface]);

  useEffect(() => {
    if (!selectedId || !discoveryRun || !["na_fila", "buscando"].includes(discoveryRun.status)) return;
    const timer = window.setInterval(async () => {
      try {
        const nextRun = await request<DiscoveryRun>(`/me/discovery-runs/${discoveryRun.id}`);
        setDiscoveryRun(nextRun);
        if (!["na_fila", "buscando"].includes(nextRun.status)) {
          const [nextOpportunities, nextApplications] = await Promise.all([
            request<Opportunity[]>("/me/opportunities"),
            request<ApplicationSummary[]>("/me/applications"),
          ]);
          setOpportunities(nextOpportunities);
          setApplications(nextApplications);
        }
      } catch (error) {
        notify("error", (error as Error).message);
      }
    }, 1800);
    return () => window.clearInterval(timer);
  }, [selectedId, discoveryRun?.id, discoveryRun?.status]);

  async function filterAudit(event: FormEvent) {
    event.preventDefault();
    if (!selectedId) return;
    try {
      const params = new URLSearchParams();
      if (auditFrom) params.set("date_from", new Date(`${auditFrom}T00:00:00`).toISOString());
      if (auditTo) params.set("date_to", new Date(`${auditTo}T23:59:59.999`).toISOString());
      if (auditPlatform) params.set("platform", auditPlatform);
      setAudit(await request<Audit[]>(`/profiles/${selectedId}/audit-logs?${params.toString()}`));
    } catch (error) {
      notify("error", (error as Error).message);
    }
  }

  async function clearAuditFilters() {
    setAuditFrom("");
    setAuditTo("");
    setAuditPlatform("");
    if (!selectedId) return;
    try {
      setAudit(await request<Audit[]>(`/profiles/${selectedId}/audit-logs`));
    } catch (error) {
      notify("error", (error as Error).message);
    }
  }

  const profileForm: ProfileForm = {
    editLabel,
    editProfession,
    editRoles,
    editLocations,
    editWorkModels,
    editGaps,
    editSalaryMin,
    editSalaryMax,
  };
  const profileDirty = Boolean(currentVersion) && (
    editLabel !== currentVersion?.label
    || editProfession !== currentVersion?.profession
    || split(editRoles).join("|") !== currentVersion?.target_roles.join("|")
    || split(editLocations).join("|") !== currentVersion?.locations.join("|")
    || split(editWorkModels).join("|") !== currentVersion?.work_models.join("|")
    || split(editGaps).join("|") !== currentVersion?.known_gaps.join("|")
    || editSalaryMin !== (currentVersion?.salary_min_brl === null ? "" : String(currentVersion?.salary_min_brl))
    || editSalaryMax !== (currentVersion?.salary_max_brl === null ? "" : String(currentVersion?.salary_max_brl))
  );

  const updateProfileForm = (field: keyof ProfileForm, value: string) => {
    const setters: Record<keyof ProfileForm, (v: string) => void> = {
      editLabel: setEditLabel,
      editProfession: setEditProfession,
      editRoles: setEditRoles,
      editLocations: setEditLocations,
      editWorkModels: setEditWorkModels,
      editGaps: setEditGaps,
      editSalaryMin: setEditSalaryMin,
      editSalaryMax: setEditSalaryMax,
    };
    setters[field](value);
  };

  const wizardForm: WizardForm = {
    label,
    profession,
    roles,
    locations,
    workModels,
    knownGaps,
    salaryMin,
    salaryMax,
    applicationMode,
  };

  const updateWizardForm = (field: keyof WizardForm, value: string) => {
    const setters: Record<keyof WizardForm, (v: string) => void> = {
      label: setLabel,
      profession: setProfession,
      roles: setRoles,
      locations: setLocations,
      workModels: setWorkModels,
      knownGaps: setKnownGaps,
      salaryMin: setSalaryMin,
      salaryMax: setSalaryMax,
      applicationMode: setApplicationMode,
    };
    setters[field](value);
  };

  async function saveProfile(event: FormEvent) {
    event.preventDefault();
    if (!selectedId || !currentVersion) return;
    if (editSalaryMin !== "" && editSalaryMax !== "" && Number(editSalaryMin) > Number(editSalaryMax)) return;
    setSavingProfile(true);
    try {
      await request<Profile>(`/profiles/${selectedId}`, {
        method: "PUT",
        body: JSON.stringify({
          label: editLabel,
          profession: editProfession,
          target_roles: split(editRoles),
          locations: split(editLocations).filter((item) => !isWorkModel(item)),
          work_models: split(editWorkModels),
          known_gaps: split(editGaps),
          salary_min_brl: editSalaryMin === "" ? null : Number(editSalaryMin),
          salary_max_brl: editSalaryMax === "" ? null : Number(editSalaryMax),
          attributes: currentVersion.attributes,
        }),
      });
      await loadProfiles(selectedId);
      await loadProfileData(selectedId);
      notify("success", "Nova versao do perfil salva; o historico anterior foi preservado.");
    } catch (error) {
      notify("error", (error as Error).message);
    } finally {
      setSavingProfile(false);
    }
  }

  async function processResumeUpload(target: Wizard, file: File) {
    const form = new FormData();
    form.append("file", file);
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
    notify("success", "Curriculo extraido. Confirme nome e profissao, decida cada gap e veja os cargos sugeridos antes da pesquisa salarial.");
  }

  async function sendResume(event: FormEvent) {
    event.preventDefault();
    if (!resumeFile) return;
    if (!authUser) {
      setAccountGateOpen(true);
      setSurface("workspace");
      return;
    }
    await beginAuthenticatedOnboarding(resumeFile);
  }

  async function beginAuthenticatedOnboarding(file: File) {
    setUploading(true);
    try {
      if (wizard && wizard.stage === "upload") {
        await processResumeUpload(wizard, file);
        setAccountGateOpen(false);
        setSurface("workspace");
        return;
      }
      const created = await request<Wizard>("/me/onboarding", {
        method: "POST",
        body: JSON.stringify({ external_processing_notice_shown: true }),
      });
      await processResumeUpload(created, file);
      await loadProfiles(created.profile_id);
      setAccountGateOpen(false);
      setSurface("workspace");
    } catch (error) {
      notify("error", (error as Error).message);
    } finally {
      setUploading(false);
    }
  }

  async function submitAccount(event: FormEvent) {
    event.preventDefault();
    setAuthenticating(true);
    try {
      const user = await request<AuthUser>(accountMode === "register" ? "/auth/register" : "/auth/login", {
        method: "POST",
        body: JSON.stringify(accountMode === "register"
          ? { name: accountName, email: accountEmail, password: accountPassword }
          : { email: accountEmail, password: accountPassword }),
      });
      setAuthUser(user);
      const [nextSubscription, nextUsage] = await Promise.all([
        request<Subscription>("/me/subscription"),
        request<UsageSummary>("/me/usage"),
      ]);
      setSubscription(nextSubscription);
      setUsage(nextUsage);
      setAccountGateOpen(false);
      if (resumeFile) {
        await beginAuthenticatedOnboarding(resumeFile);
      } else {
        await loadProfiles();
        setSurface("workspace");
      }
      notify("success", accountMode === "register" ? "Sua conta individual foi criada." : "Você entrou no Scout.");
    } catch (error) {
      notify("error", (error as Error).message);
    } finally {
      setAuthenticating(false);
    }
  }

  async function logout() {
    await request<void>("/auth/logout", { method: "POST" });
    setAuthUser(null);
    setSubscription(null);
    setUsage(null);
    setProfiles([]);
    setSelectedId("");
    setWizard(null);
    setSurface("landing");
    notify("success", "Você saiu do Scout.");
  }

  async function activateLocalPlan() {
    try {
      setSubscription(await request<Subscription>("/me/subscription/activate-local", { method: "POST" }));
      notify("success", "Plano individual ativado neste ambiente.");
    } catch (error) {
      notify("error", (error as Error).message);
    }
  }

  async function suggestCareers() {
    if (!wizard) return;
    setSuggestingCareers(true);
    try {
      setWizard(await request<Wizard>(`/profiles/${wizard.profile_id}/onboarding/${wizard.id}/career-suggestions`, { method: "POST" }));
      notify("success", "Sugestoes de cargos prontas. Use as que fizerem sentido.");
    } catch (error) {
      notify("error", (error as Error).message);
    } finally {
      setSuggestingCareers(false);
    }
  }

  function useSuggestedRole(roleValue: string) {
    const current = split(roles);
    if (!current.includes(roleValue)) setRoles([...current, roleValue].join(", "));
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
    if (!wizard) return;
    if (!roles.trim() || !locations.trim() || !workModels.trim()) {
      setReviewError("Informe ao menos um cargo, uma localidade e um modelo de trabalho.");
      return;
    }
    const undecided = proposedGaps.filter((gap) => !gapDecisions[gap.id]);
    if (undecided.length) {
      setReviewError(`Falta decidir ${undecided.length === 1 ? "1 gap" : `${undecided.length} gaps`} - confirme ou rejeite cada um acima.`);
      return;
    }
    const unanswered = wizard.questions.filter((question, index) => question.required && !questionAnswers[questionKey(question, index)]?.trim());
    if (unanswered.length) {
      setReviewError(
        unanswered.length === 1
          ? "Responda a pergunta obrigatoria marcada com * no card de revisao."
          : `Responda as ${unanswered.length} perguntas obrigatorias marcadas com * no card de revisao.`,
      );
      return;
    }
    const confirmedGapIds = proposedGaps.filter((gap) => gapDecisions[gap.id] === "confirmado").map((gap) => gap.id);
    const rejectedGapIds = proposedGaps.filter((gap) => gapDecisions[gap.id] === "rejeitado").map((gap) => gap.id);
    setResearchingSalary(true);
    try {
      await request<Wizard>(`/profiles/${wizard.profile_id}/onboarding/${wizard.id}/answers`, {
        method: "PUT",
        body: JSON.stringify({
          answers: {
            target_roles: split(roles),
            locations: split(locations),
            work_models: split(workModels),
            ...questionAnswers,
          },
          confirmed_gap_ids: confirmedGapIds,
          rejected_gap_ids: rejectedGapIds,
          confirmed_known_gaps: split(knownGaps),
        }),
      });
      const researched = await request<Wizard>(`/profiles/${wizard.profile_id}/onboarding/${wizard.id}/salary-research`, {
        method: "POST",
        body: JSON.stringify({ target_role: split(roles)[0], location: split(locations)[0] }),
      });
      setWizard(researched);
      if (typeof researched.salary_research.suggested_min_brl === "number") setSalaryMin(String(researched.salary_research.suggested_min_brl));
      if (typeof researched.salary_research.suggested_max_brl === "number") setSalaryMax(String(researched.salary_research.suggested_max_brl));
      if (researched.salary_research.manual_salary_required) notify("warning", "Nao houve duas fontes independentes. Informe a faixa manualmente.");
      else if (researched.salary_research.unverified) notify("warning", "Sem fonte confiavel - a IA gerou uma estimativa. Revise antes de confirmar.");
      else notify("success", "Faixa pesquisada. Revise as fontes e ajuste os valores se necessario.");
    } catch (error) {
      notify("error", (error as Error).message);
    } finally {
      setResearchingSalary(false);
    }
  }

  async function confirmOnboarding(event: FormEvent) {
    event.preventDefault();
    if (!wizard || wizard.stage !== "pronto" || !roles || !salaryMin || !salaryMax) return;
    if (Number(salaryMin) > Number(salaryMax)) return;
    if (applicationMode === "automatico") {
      askConfirm({
        title: "Ativar perfil em modo automatico?",
        body: "Depois de ativado, o Scout enviara candidaturas sem voce revisar uma a uma, ate o teto diario. Vagas com gap confirmado sempre vao para revisao. Voce pode mudar o modo depois no card Safety.",
        confirmLabel: "Ativar em modo automatico",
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
      const confirmed = await request<Wizard>(`/profiles/${wizard.profile_id}/onboarding/${wizard.id}/confirm`, {
        method: "POST",
        body: JSON.stringify({
          label,
          profession,
          target_roles: split(roles),
          locations: split(locations),
          work_models: split(workModels),
          salary_min_brl: Number(salaryMin),
          salary_max_brl: Number(salaryMax),
          application_mode: applicationMode,
          confirmed_gap_ids: confirmedGapIds,
          attributes: normalizeAttributes(wizard.extracted_proposal.attributes),
        }),
      });
      setWizard(confirmed);
      await loadProfiles(confirmed.profile_id);
      await loadProfileData(confirmed.profile_id);
      setAccountGateOpen(false);
      setSurface("workspace");
      setActiveSection("hoje");
      notify(
        "success",
        applicationMode === "automatico"
          ? "Perfil confirmado e ativado em modo automatico - o Scout enviara ate o teto diario."
          : "Perfil confirmado e ativado em modo de revisao manual - voce aprova cada envio.",
      );
    } catch (error) {
      notify("error", (error as Error).message);
    } finally {
      setConfirming(false);
    }
  }

  function requestDiscardDraft() {
    if (!wizard) return;
    askConfirm({
      title: "Descartar este rascunho?",
      body: "O perfil, o curriculo enviado e tudo que ja foi respondido neste onboarding sao apagados. Isso nao pode ser desfeito.",
      confirmLabel: "Descartar rascunho",
      tone: "danger",
      action: async () => {
        const wizardId = wizard.id;
        const profileId = wizard.profile_id;
        setDiscardingDraft(true);
        try {
          await request<void>(`/profiles/${profileId}/onboarding/${wizardId}`, { method: "DELETE" });
          setWizard(null);
          setSelectedId("");
          await loadProfiles();
          notify("success", "Rascunho descartado.");
        } catch (error) {
          notify("error", (error as Error).message);
        } finally {
          setDiscardingDraft(false);
        }
      },
    });
  }

  function requestDeleteProfile() {
    if (!selectedId) return;
    const profileLabel = currentVersion?.label ?? profiles.find((profile) => profile.id === selectedId)?.label ?? "Seu perfil";
    askConfirm({
      title: `Apagar sua conta e o perfil "${profileLabel}"?`,
      body: "Isso remove sua conta, sessão, assinatura, perfil, versões, oportunidades, candidaturas, materiais e histórico. Não pode ser desfeito.",
      confirmLabel: "Apagar minha conta",
      tone: "danger",
      action: async () => {
        setDeletingProfile(true);
        try {
          await request<void>("/me", { method: "DELETE" });
          setAuthUser(null);
          setSubscription(null);
          setUsage(null);
          setProfiles([]);
          setSelectedId("");
          setCurrentVersion(null);
          setSurface("landing");
          notify("success", "Sua conta e seus dados foram apagados.");
        } catch (error) {
          notify("error", (error as Error).message);
        } finally {
          setDeletingProfile(false);
        }
      },
    });
  }

  function requestKillSwitchToggle() {
    if (!selectedId || !safety) return;
    const pausing = !safety.kill_switch_enabled;
    askConfirm({
      title: pausing ? "Pausar automacao?" : "Retomar automacao?",
      body: pausing
        ? "Nenhuma candidatura sera enviada enquanto a automacao estiver pausada. A descoberta de vagas continua, e voce pode retomar quando quiser."
        : "O Scout volta a operar conforme o modo do perfil e o teto diario de envios.",
      confirmLabel: pausing ? "Pausar automacao" : "Retomar automacao",
      tone: pausing ? "danger" : "primary",
      action: async () => {
        try {
          await request<Safety>(`/profiles/${selectedId}/safety/kill-switch`, { method: "PUT", body: JSON.stringify({ enabled: pausing }) });
          await loadProfileData(selectedId);
          notify(pausing ? "warning" : "success", pausing ? "Automacao pausada - nenhum envio ate voce retomar." : "Automacao retomada.");
        } catch (error) {
          notify("error", (error as Error).message);
        }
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
      notify("success", `Teto diario atualizado para ${limit} envio${limit === 1 ? "" : "s"}.`);
    } catch (error) {
      notify("error", (error as Error).message);
    }
  }

  function requestModeChange(nextMode: string) {
    if (!selectedId || !settings || nextMode === settings.application_mode) return;
    if (nextMode === "automatico") {
      askConfirm({
        title: "Ativar modo automatico?",
        body: "O Scout passara a enviar candidaturas sem voce revisar uma a uma, ate o teto diario. Vagas com gap confirmado sempre vao para revisao.",
        confirmLabel: "Ativar automatico",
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
      notify(nextMode === "automatico" ? "warning" : "success", nextMode === "automatico" ? "Modo automatico ativo - o Scout enviara sem revisao uma a uma, ate o teto diario." : "Modo de revisao manual ativo - voce aprova cada envio.");
    } catch (error) {
      notify("error", (error as Error).message);
    } finally {
      setModePending(false);
    }
  }

  function requestReviewDecision(review: Review, approved: boolean) {
    if (!selectedId) return;
    askConfirm({
      title: approved ? "Aprovar este item?" : "Rejeitar este item?",
      body: approved
        ? "O item segue para a proxima etapa - geracao de material ou envio, conforme o modo do perfil."
        : "O item sera descartado da fila e nenhuma candidatura sera enviada para ele.",
      confirmLabel: approved ? "Aprovar" : "Rejeitar",
      tone: approved ? "primary" : "danger",
      action: async () => {
        try {
          await request(`/profiles/${selectedId}/manual-review/${review.id}/${approved ? "approve" : "reject"}`, { method: "POST" });
          await loadProfileData(selectedId);
          notify("success", approved ? "Item aprovado - segue para a proxima etapa." : "Item rejeitado e descartado da fila.");
        } catch (error) {
          notify("error", (error as Error).message);
        }
      },
    });
  }

  function requestPlatformToggle(platform: Platform, field: PlatformField) {
    if (!selectedId) return;
    const enabling = !platform[field];
    if (field === "submission_enabled" && enabling) {
      askConfirm({
        title: `Habilitar envios na ${platform.platform}?`,
        body: "O Scout podera enviar candidaturas reais nesta plataforma - sempre respeitando o modo do perfil, o teto diario e o kill switch.",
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
    } catch (error) {
      notify("error", `Nao foi possivel atualizar ${platform.platform}. ${(error as Error).message}`);
    } finally {
      setPlatformPending(null);
    }
  }

  function openPlatformConfig(platform: Platform) {
    setConfiguringPlatform(platform);
  }

  function closePlatformConfig() {
    if (savingCredential) return;
    setConfiguringPlatform(null);
  }

  async function savePlatformCredential(platform: string, username: string, secret: string) {
    if (!selectedId) return;
    setSavingCredential(true);
    try {
      await request(`/profiles/${selectedId}/platforms/${platform}/credential`, { method: "PUT", body: JSON.stringify({ username, secret }) });
      await loadProfileData(selectedId);
      setConfiguringPlatform(null);
      notify("success", `Credencial da ${platform} salva.`);
    } catch (error) {
      notify("error", (error as Error).message);
    } finally {
      setSavingCredential(false);
    }
  }

  async function evaluateManualJob(event: FormEvent) {
    event.preventDefault();
    if (!selectedId) return;
    setEvaluating(true);
    try {
      const result = await request<Evaluation>(`/profiles/${selectedId}/manual-jobs`, {
        method: "POST",
        body: JSON.stringify({
          title: jobTitle,
          description: jobText,
        }),
      });
      setEvaluation(result);
      setMaterials(null);
      notify("success", "Vaga avaliada. LinkedIn permanece sem automacao.");
    } catch (error) {
      notify("error", (error as Error).message);
    } finally {
      setEvaluating(false);
    }
  }

  async function generateMaterialsForEvaluation(evaluationId: string) {
    if (!selectedId) return null;
    setGenerating(true);
    try {
      const generated = await request<Materials>(`/profiles/${selectedId}/evaluations/${evaluationId}/materials`, {
          method: "POST",
          body: JSON.stringify({ screening_questions: ["Qual sua pretensao salarial?", "Qual sua disponibilidade?"] }),
        });
      setMaterials(generated);
      return generated;
    } catch (error) {
      notify("error", (error as Error).message);
      return null;
    } finally {
      setGenerating(false);
    }
  }

  async function generateMaterials() {
    if (!evaluation) return;
    const generated = await generateMaterialsForEvaluation(evaluation.id);
    if (generated) notify("success", "Currículo e respostas gerados — revise antes de usar.");
  }

  async function startDiscovery() {
    if (!selectedId) return;
    try {
      const run = await request<DiscoveryRun>("/me/discovery-runs", { method: "POST" });
      setDiscoveryRun(run);
      setUsage(await request<UsageSummary>("/me/usage"));
      notify("success", "Busca iniciada. O Scout mostrará o progresso enquanto consulta as fontes.");
    } catch (error) {
      notify("error", (error as Error).message);
    }
  }

  function openOpportunity(opportunity: Opportunity) {
    setSelectedOpportunity(opportunity);
    setManualOpportunityOpen(false);
    setActiveSection("oportunidades");
  }

  async function prepareOpportunity(opportunity: Opportunity) {
    if (!selectedId || opportunity.application_status) return;
    setPreparingEvaluationId(opportunity.evaluation_id);
    try {
      const generated = await generateMaterialsForEvaluation(opportunity.evaluation_id);
      if (!generated) return;
      const application = await request<ApplicationSummary>(`/profiles/${selectedId}/applications`, {
        method: "POST",
        body: JSON.stringify({
          evaluation_id: opportunity.evaluation_id,
          platform: opportunity.source,
          resume_id: generated.resume.id,
        }),
      });
      const nextOpportunity = {
        ...opportunity,
        has_materials: true,
        application_status: application.status,
      };
      setSelectedOpportunity(nextOpportunity);
      setOpportunities((current) => current.map((item) => item.evaluation_id === opportunity.evaluation_id ? nextOpportunity : item));
      setApplications(await request<ApplicationSummary[]>(`/profiles/${selectedId}/applications`));
      await loadProfileData(selectedId);
      setSelectedOpportunity(nextOpportunity);
      setActiveSection("candidaturas");
      notify("success", "Candidatura preparada e encaminhada conforme o modo seguro do seu perfil.");
    } catch (error) {
      notify("error", (error as Error).message);
    } finally {
      setPreparingEvaluationId(null);
    }
  }

  const pendingReviewCount = reviews.filter((review) => review.status === "pendente").length;
  const renderWorkspaceContent = () => {
    if (booting) {
      return (
        <div className="boot-loading" aria-label="Carregando painel">
          <div className="skeleton-strip" />
          <div className="skeleton-block" />
          <div className="skeleton-block" />
        </div>
      );
    }

    if (bootError) {
      return (
        <article className="card empty-state">
          <span className="title">Nao foi possivel falar com a API local</span>
          <p className="hint">{bootError} Verifique se o backend esta rodando em {api} e tente novamente.</p>
          <button className="secondary" onClick={boot}>Tentar novamente</button>
        </article>
      );
    }

    if (accountGateOpen) {
      return (
        <AccountGate
          name={accountName}
          email={accountEmail}
          password={accountPassword}
          onName={setAccountName}
          onEmail={setAccountEmail}
          onPassword={setAccountPassword}
          onSubmit={submitAccount}
          mode={accountMode}
          onMode={setAccountMode}
          pending={authenticating}
        />
      );
    }

    if (wizard && wizard.stage !== "confirmado" && activeSection !== "configuracoes") {
      return (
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
          discardingDraft={discardingDraft}
          onDiscardDraft={requestDiscardDraft}
        />
      );
    }

    if (!selectedId || !safety) {
      return (
        <article className="card empty-state">
          <span className="title">Comece por um perfil</span>
          <p className="hint">{profiles.length ? "Selecione um perfil na barra lateral." : "Envie um curriculo pela barra lateral para criar o primeiro perfil."}</p>
        </article>
      );
    }

    return (
      <>
        {activeSection === "hoje" && (
          <TodayWorkspace
            profile={currentVersion}
            safety={safety}
            pendingReviewCount={pendingReviewCount}
            run={discoveryRun}
            opportunities={opportunities}
            applications={applications}
            onStartDiscovery={startDiscovery}
            onOpenOpportunities={() => {
              setSelectedOpportunity(null);
              setActiveSection("oportunidades");
            }}
            onOpenOpportunity={openOpportunity}
            onOpenCandidaturas={() => setActiveSection("candidaturas")}
            onOpenConfiguracoes={() => setActiveSection("configuracoes")}
          />
        )}

        {activeSection === "oportunidades" && (
          <OpportunitiesWorkspace
            opportunities={opportunities}
            selected={selectedOpportunity}
            preparingId={preparingEvaluationId}
            onSelect={openOpportunity}
            onPrepare={prepareOpportunity}
            onBack={() => setSelectedOpportunity(null)}
            manualOpen={manualOpportunityOpen}
            onToggleManual={() => {
              setManualOpportunityOpen((current) => !current);
              setSelectedOpportunity(null);
            }}
            profileId={selectedId}
            jobTitle={jobTitle}
            jobText={jobText}
            onJobTitle={setJobTitle}
            onJobText={setJobText}
            evaluating={evaluating}
            evaluation={evaluation}
            materials={materials}
            generating={generating}
            onEvaluate={evaluateManualJob}
            onGenerateMaterials={generateMaterials}
          />
        )}

        {activeSection === "candidaturas" && (
          <ApplicationsWorkspace
            applications={applications}
            reviews={reviews}
            onDecide={requestReviewDecision}
          />
        )}

        {activeSection === "perfil" && (
          <section className="dashboard-section profile-search-workspace" aria-labelledby="section-profile-search">
            <header className="workspace-page-heading">
              <div>
                <p className="today-greeting">Perfil de busca</p>
                <h1 id="section-profile-search">O que o Scout deve procurar para você?</h1>
                <p>Cargos, localizações e preferências usados para encontrar e avaliar novas oportunidades.</p>
              </div>
            </header>
            {currentVersion && (
              <ProfileBaseCard
                form={profileForm}
                onFormChange={updateProfileForm}
                versions={versions}
                saving={savingProfile}
                onSave={saveProfile}
                dirty={profileDirty}
              />
            )}
          </section>
        )}

        {activeSection === "configuracoes" && (
          <section className="dashboard-section settings-stack" aria-labelledby="section-configuracoes">
            <header className="workspace-page-heading">
              <div>
                <p className="today-greeting">Configurações</p>
                <h1 id="section-configuracoes">Sua conta e os limites do Scout</h1>
                <p>Veja seu plano, consumo e controles de segurança em um só lugar.</p>
              </div>
            </header>
            {authUser && subscription && (
              <section className="account-plan-card" aria-labelledby="account-plan-title">
                <div className="account-plan-heading">
                  <div>
                    <p className="label">Conta individual</p>
                    <h2 id="account-plan-title">{authUser.name}</h2>
                    <p>{authUser.email}</p>
                  </div>
                  <span className={`pill ${subscription.status === "ativa" ? "pill-safe" : "pill-attention"}`}>
                    {subscription.status === "ativa" ? "Plano ativo" : "Primeiro valor grátis"}
                  </span>
                </div>
                <div className="account-plan-metrics">
                  <div>
                    <strong>{usage?.totals.discovery_runs ?? 0}</strong>
                    <span>buscas iniciadas</span>
                  </div>
                  <div>
                    <strong>{subscription.trial_opportunity_limit}</strong>
                    <span>oportunidades incluídas no trial</span>
                  </div>
                  <div>
                    <strong>1</strong>
                    <span>perfil profissional</span>
                  </div>
                </div>
                {subscription.status !== "ativa" && (
                  <div className="account-plan-action">
                    <div>
                      <strong>Continue quando o Scout provar valor.</strong>
                      <p>A ativação está local enquanto o provedor de pagamento não é escolhido.</p>
                    </div>
                    <button type="button" className="primary" onClick={activateLocalPlan}>Ativar plano individual</button>
                  </div>
                )}
              </section>
            )}
            <SafetyCard
                safety={safety}
                mode={settings?.application_mode ?? null}
                dailyLimit={dailyLimit}
                onDailyLimit={setDailyLimit}
                modePending={modePending}
                onToggleKillSwitch={requestKillSwitchToggle}
                onSaveDailyLimit={saveDailyLimit}
                onChangeMode={requestModeChange}
            />
            <PlatformsCard
                platforms={platforms}
                health={platformHealth}
                pendingKey={platformPending}
                onToggle={requestPlatformToggle}
                onConfigure={openPlatformConfig}
            />
            <details className="activity-disclosure">
              <summary>Ver atividade técnica do Scout</summary>
              <AuditCard
                audit={audit}
                auditFrom={auditFrom}
                auditTo={auditTo}
                auditPlatform={auditPlatform}
                onAuditFrom={setAuditFrom}
                onAuditTo={setAuditTo}
                onAuditPlatform={setAuditPlatform}
                platforms={platforms}
                onFilter={filterAudit}
                onClearFilters={clearAuditFilters}
              />
            </details>
            <section className="danger-zone" aria-labelledby="danger-zone-title">
              <div>
                <p className="label">Zona de risco</p>
                <h2 id="danger-zone-title">Apagar minha conta</h2>
                <p>Remove acesso, assinatura, perfil e todo o histórico. Esta ação não pode ser desfeita.</p>
              </div>
              <button type="button" className="ghost danger" disabled={deletingProfile} onClick={requestDeleteProfile}>
                {deletingProfile && <span className="spinner" />}{deletingProfile ? "Apagando…" : "Apagar minha conta"}
              </button>
            </section>
          </section>
        )}
      </>
    );
  };

  return (
    <div className={surface === "workspace" ? "shell" : "marketing-shell"}>
      <header className="topbar">
        <div className="brand-lockup">
          <Image className="brand-logo" src="/brand/scout-logo.png" alt="Scout" width={1444} height={469} priority />
          <span className="brand-context">
            {surface === "workspace"
              ? SECTION_CONTEXT[activeSection]
              : "Descoberta de vagas com mais critério"}
          </span>
        </div>
        <div className="topbar-actions">
          {surface === "landing" && authUser && profiles.length > 0 ? (
            <button type="button" className="secondary" onClick={() => setSurface("workspace")}>Abrir painel</button>
          ) : surface === "landing" && !authUser ? (
            <button type="button" className="secondary" onClick={() => {
              setAccountGateOpen(true);
              setSurface("workspace");
            }}>Entrar</button>
          ) : authUser ? (
            <div className="user-menu">
              <span><strong>{authUser.name}</strong><small>{subscription?.status === "trial" ? "Trial por valor" : "Plano ativo"}</small></span>
              <button type="button" className="text-button" onClick={logout}>Sair</button>
            </div>
          ) : null}
        </div>
      </header>

      {surface === "landing" ? (
        <main className="marketing-main">
          <Feedback notice={notice} onDismiss={() => setNotice(null)} />
          <PublicLanding
            resumeFile={resumeFile}
            onResumeFile={setResumeFile}
            uploading={uploading}
            onSendResume={sendResume}
            hasProfiles={profiles.length > 0}
            onOpenWorkspace={() => setSurface("workspace")}
          />
        </main>
      ) : (
        <>
          <Sidebar
            profiles={profiles}
            selectedId={selectedId}
            activeSection={activeSection}
            onNavigate={(section) => {
              if (section === "oportunidades") setSelectedOpportunity(null);
              setActiveSection(section);
            }}
          />

          <main className="main">
            <Feedback notice={notice} onDismiss={() => setNotice(null)} />
            {renderWorkspaceContent()}
          </main>
        </>
      )}

      <ConfirmDialog request={dialog} onClose={() => setDialog(null)} />
      <PlatformConfigModal
        platform={configuringPlatform}
        health={configuringPlatform ? platformHealth[configuringPlatform.platform] ?? null : null}
        saving={savingCredential}
        onClose={closePlatformConfig}
        onSaveCredential={savePlatformCredential}
      />
    </div>
  );
}

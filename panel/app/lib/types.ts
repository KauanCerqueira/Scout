export type Profile = { id: string; label: string; profession: string; status: string; current_version_id: string | null; version_number: number };
export type ProfileVersion = { id: string; profile_id: string; number: number; label: string; profession: string; target_roles: string[]; locations: string[]; work_models: string[]; known_gaps: string[]; salary_min_brl: number | null; salary_max_brl: number | null; attributes: Record<string, unknown>; confirmed_at: string | null; created_at: string };
export type Safety = { kill_switch_enabled: boolean; daily_submission_limit: number; automatic_submissions_today: number; remaining_submissions_today: number };
export type ProfileSettings = { profile_id: string; application_mode: string; score_threshold: number; daily_submission_limit: number; kill_switch_enabled: boolean };
export type Review = { id: string; reason: string; status: string; created_at: string };
export type Audit = { id: string; event_type: string; occurred_at: string; payload: Record<string, unknown> };
export type Platform = { id: string; platform: string; discovery_enabled: boolean; submission_enabled: boolean; account_configured: boolean; automation_block_reason: string | null };
export type SourceHealth = { platform: string; active: boolean; disabled_reason: string | null };
export type ProposedGap = { id: string; label: string; reason?: string };
export type Evidence = { source?: string; title?: string; url?: string; min_brl?: number; max_brl?: number; origin?: string };
export type SalaryResearch = { origin?: string; evidence?: Evidence[]; suggested_min_brl?: number | null; suggested_max_brl?: number | null; manual_salary_required?: boolean; unverified?: boolean; message?: string };
export type CareerSuggestion = { role: string; reason?: string; salary_research?: SalaryResearch };
export type Question = { id?: string; prompt?: string; required?: boolean };
export type Wizard = {
  id: string;
  profile_id: string;
  stage: string;
  extracted_proposal: { source?: string; full_name?: string | null; profession_headline?: string | null; attributes?: unknown; target_roles_suggested?: unknown; locations_suggested?: unknown; proposed_gaps?: ProposedGap[]; missing_fields?: unknown; career_suggestions?: CareerSuggestion[] };
  questions: Question[];
  answers: Record<string, unknown>;
  salary_research: SalaryResearch;
  last_error?: string | null;
};
export type Evaluation = {
  id: string;
  score: number | null;
  decision: string;
  reason: string | null;
  breakdown: Record<string, unknown>;
};
export type Materials = { resume: { id: string }; answers: { question: string; answer: string }[] };

export type Notice = { kind: "info" | "success" | "warning" | "error"; text: string };
export type PlatformField = "discovery_enabled" | "submission_enabled";

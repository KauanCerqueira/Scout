import { FormEvent } from "react";
import type { ProfileVersion } from "../lib/types";
import { TagInput } from "./TagInput";

const WORK_MODEL_PRESETS = ["remoto", "híbrido", "presencial"];

export type ProfileForm = {
  editLabel: string;
  editProfession: string;
  editRoles: string;
  editLocations: string;
  editWorkModels: string;
  editGaps: string;
  editSalaryMin: string;
  editSalaryMax: string;
};

export function ProfileBaseCard({ form, onFormChange, versions, saving, onSave, deleting, onDelete }: {
  form: ProfileForm;
  onFormChange: (field: keyof ProfileForm, value: string) => void;
  versions: ProfileVersion[];
  saving: boolean;
  onSave: (event: FormEvent) => void;
  deleting: boolean;
  onDelete: () => void;
}) {
  const salaryInvalid = form.editSalaryMin !== "" && form.editSalaryMax !== "" && Number(form.editSalaryMin) > Number(form.editSalaryMax);

  return (
    <article className="card">
      <div className="card-header">
        <span className="title">Perfil-base</span>
        <button type="button" className="danger ghost" disabled={deleting} onClick={onDelete}>
          {deleting && <span className="spinner" />}{deleting ? "Apagando…" : "Apagar perfil"}
        </button>
      </div>
      <form onSubmit={onSave}>
        <div className="field-row">
          <label>Nome<input required value={form.editLabel} onChange={(event) => onFormChange("editLabel", event.target.value)} placeholder="Nome" /></label>
          <label>Profissão<input required value={form.editProfession} onChange={(event) => onFormChange("editProfession", event.target.value)} placeholder="Profissão" /></label>
        </div>
        <label>Cargos-alvo
          <TagInput value={form.editRoles} onChange={(v) => onFormChange("editRoles", v)} placeholder="Digite um cargo e pressione Enter" />
          <span className="hint">Pressione Enter ou vírgula para adicionar cada cargo.</span>
        </label>
        <div className="field-row">
          <label>Localidades
            <TagInput value={form.editLocations} onChange={(v) => onFormChange("editLocations", v)} placeholder="Ex.: Brasil, São Paulo" />
            <span className="hint">Pressione Enter ou vírgula para adicionar.</span>
          </label>
          <label>Modelos de trabalho
            <TagInput value={form.editWorkModels} onChange={(v) => onFormChange("editWorkModels", v)} placeholder="Ex.: remoto" suggestions={WORK_MODEL_PRESETS} />
            <span className="hint">Clique numa sugestão ou digite a sua.</span>
          </label>
        </div>
        <label>Gaps confirmados
          <TagInput value={form.editGaps} onChange={(v) => onFormChange("editGaps", v)} placeholder="Competências que você ainda não tem" />
          <span className="hint">Vagas que exigirem um gap sempre vão para revisão.</span>
        </label>
        <div className="field-row">
          <label>Salário mínimo (R$)<input type="number" min="0" value={form.editSalaryMin} onChange={(event) => onFormChange("editSalaryMin", event.target.value)} placeholder="Ex.: 3500" /></label>
          <label>Salário máximo (R$)<input type="number" min="0" value={form.editSalaryMax} onChange={(event) => onFormChange("editSalaryMax", event.target.value)} placeholder="Ex.: 5500" /></label>
        </div>
        {salaryInvalid && <p className="field-error" role="alert">O salário mínimo não pode ser maior que o máximo.</p>}
        <button disabled={saving || salaryInvalid}>{saving && <span className="spinner" />}{saving ? "Salvando…" : "Salvar nova versão"}</button>
      </form>
      <details>
        <summary>Histórico de versões ({versions.length})</summary>
        {versions.map((version) => <p key={version.id} className="hint" style={{ marginTop: "var(--space-xs)" }}><strong>v{version.number} · {version.label}</strong><br />{new Date(version.created_at).toLocaleString("pt-BR")} · {version.target_roles.join(", ") || "sem cargos"}</p>)}
      </details>
    </article>
  );
}

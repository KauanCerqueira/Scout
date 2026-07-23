import { FormEvent } from "react";
import type { ProfileVersion } from "../lib/types";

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

export function ProfileBaseCard({ form, onFormChange, versions, saving, onSave }: {
  form: ProfileForm;
  onFormChange: (field: keyof ProfileForm, value: string) => void;
  versions: ProfileVersion[];
  saving: boolean;
  onSave: (event: FormEvent) => void;
}) {
  const salaryInvalid = form.editSalaryMin !== "" && form.editSalaryMax !== "" && Number(form.editSalaryMin) > Number(form.editSalaryMax);

  return (
    <article className="card">
      <span className="title">Perfil-base</span>
      <form onSubmit={onSave}>
        <div className="field-row">
          <label>Nome<input required value={form.editLabel} onChange={(event) => onFormChange("editLabel", event.target.value)} placeholder="Nome" /></label>
          <label>Profissão<input required value={form.editProfession} onChange={(event) => onFormChange("editProfession", event.target.value)} placeholder="Profissão" /></label>
        </div>
        <label>Cargos-alvo<input value={form.editRoles} onChange={(event) => onFormChange("editRoles", event.target.value)} placeholder="Ex.: Desenvolvedor full stack, Analista jurídico" /><span className="hint">Separe por vírgula.</span></label>
        <div className="field-row">
          <label>Localidades<input value={form.editLocations} onChange={(event) => onFormChange("editLocations", event.target.value)} placeholder="Ex.: Brasil, São Paulo" /><span className="hint">Separe por vírgula.</span></label>
          <label>Modelos de trabalho<input value={form.editWorkModels} onChange={(event) => onFormChange("editWorkModels", event.target.value)} placeholder="Ex.: remoto, híbrido" /><span className="hint">Separe por vírgula.</span></label>
        </div>
        <label>Gaps confirmados<input value={form.editGaps} onChange={(event) => onFormChange("editGaps", event.target.value)} placeholder="Competências que você ainda não tem" /><span className="hint">Vagas que exigirem um gap sempre vão para revisão. Separe por vírgula.</span></label>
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

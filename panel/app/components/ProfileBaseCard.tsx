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

export function ProfileBaseCard({ form, onFormChange, versions, saving, onSave, dirty }: {
  form: ProfileForm;
  onFormChange: (field: keyof ProfileForm, value: string) => void;
  versions: ProfileVersion[];
  saving: boolean;
  onSave: (event: FormEvent) => void;
  dirty: boolean;
}) {
  const salaryInvalid = form.editSalaryMin !== "" && form.editSalaryMax !== "" && Number(form.editSalaryMin) > Number(form.editSalaryMax);

  return (
    <article className="profile-editor">
      <form onSubmit={onSave}>
        <section className="profile-form-section">
          <div className="profile-section-heading">
            <span>01</span>
            <div>
              <h2>O que você quer encontrar?</h2>
              <p>Estes termos definem quais oportunidades entram na busca.</p>
            </div>
          </div>
          <label>Cargos desejados
            <TagInput value={form.editRoles} onChange={(v) => onFormChange("editRoles", v)} placeholder="Digite um cargo e pressione Enter" />
            <span className="hint">Use cargos específicos. Ex.: Analista Jurídico, Assistente de Contratos.</span>
          </label>
        </section>

        <section className="profile-form-section">
          <div className="profile-section-heading">
            <span>02</span>
            <div>
              <h2>Onde você pode trabalhar?</h2>
              <p>Separe localidade de modelo de trabalho para melhorar a precisão.</p>
            </div>
          </div>
          <div className="field-row">
            <label>Localidades
              <TagInput value={form.editLocations} onChange={(v) => onFormChange("editLocations", v)} placeholder="Ex.: Brasil, São Paulo" />
            </label>
            <label>Modelos de trabalho
              <TagInput value={form.editWorkModels} onChange={(v) => onFormChange("editWorkModels", v)} placeholder="Ex.: remoto" suggestions={WORK_MODEL_PRESETS} />
            </label>
          </div>
        </section>

        <section className="profile-form-section">
          <div className="profile-section-heading">
            <span>03</span>
            <div>
              <h2>Quais condições importam?</h2>
              <p>O Scout usa a faixa salarial e os gaps para recomendar com mais cautela.</p>
            </div>
          </div>
          <div className="field-row">
            <label>Salário mínimo (R$)<input type="number" min="0" value={form.editSalaryMin} onChange={(event) => onFormChange("editSalaryMin", event.target.value)} placeholder="Ex.: 3500" /></label>
            <label>Salário desejado (R$)<input type="number" min="0" value={form.editSalaryMax} onChange={(event) => onFormChange("editSalaryMax", event.target.value)} placeholder="Ex.: 5500" /></label>
          </div>
          <label>Competências que exigem cautela
            <TagInput value={form.editGaps} onChange={(v) => onFormChange("editGaps", v)} placeholder="Competências que você ainda não tem" />
            <span className="hint">Vagas que exigirem uma dessas competências sempre vão para revisão.</span>
          </label>
        </section>

        <details className="profile-identity">
          <summary>Identidade exibida no Scout</summary>
          <div className="field-row">
            <label>Nome do perfil<input required value={form.editLabel} onChange={(event) => onFormChange("editLabel", event.target.value)} placeholder="Nome" /></label>
            <label>Profissão atual<input required value={form.editProfession} onChange={(event) => onFormChange("editProfession", event.target.value)} placeholder="Profissão" /></label>
          </div>
        </details>
        {salaryInvalid && <p className="field-error" role="alert">O salário mínimo não pode ser maior que o máximo.</p>}
        <div className="profile-savebar">
          <span>{dirty ? "Você tem alterações não salvas." : "Seu perfil de busca está atualizado."}</span>
          <button disabled={saving || salaryInvalid || !dirty}>{saving && <span className="spinner" />}{saving ? "Salvando…" : "Salvar alterações"}</button>
        </div>
      </form>
      <details className="profile-history">
        <summary>Histórico de versões ({versions.length})</summary>
        {versions.map((version) => <p key={version.id} className="hint" style={{ marginTop: "var(--space-xs)" }}><strong>v{version.number} · {version.label}</strong><br />{new Date(version.created_at).toLocaleString("pt-BR")} · {version.target_roles.join(", ") || "sem cargos"}</p>)}
      </details>
    </article>
  );
}

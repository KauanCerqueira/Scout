import { FormEvent } from "react";
import type { Profile } from "../lib/types";
import { profileStatusLabel } from "../lib/format";

export function Sidebar({ profiles, selectedId, onSelectProfile, resumeFile, onResumeFile, uploading, onSendResume }: {
  profiles: Profile[];
  selectedId: string;
  onSelectProfile: (id: string) => void;
  resumeFile: File | null;
  onResumeFile: (file: File | null) => void;
  uploading: boolean;
  onSendResume: (event: FormEvent) => void;
}) {
  return (
    <aside className="sidebar">
      <div className="card profile-picker">
        <label className="label" htmlFor="profile-select">Perfil ativo</label>
        <select id="profile-select" value={selectedId} onChange={(event) => onSelectProfile(event.target.value)}>
          <option value="">Selecione</option>
          {profiles.map((profile) => <option key={profile.id} value={profile.id}>{profile.label} · {profileStatusLabel(profile.status)}</option>)}
        </select>
      </div>

      <div className="card">
        <span className="title">Novo perfil por currículo</span>
        <p className="notice">Envie o currículo — o Scout extrai nome, profissão e sugere cargos e faixa salarial. Nada é gravado sem sua confirmação.</p>
        <form onSubmit={onSendResume} className="upload-drop">
          <span className="upload-caption">Arquivo do currículo (PDF ou DOCX)</span>
          <label className="file-picker">
            <input required type="file" accept=".pdf,.docx" aria-label="Arquivo do currículo (PDF ou DOCX)" onChange={(event) => onResumeFile(event.target.files?.[0] ?? null)} />
            <span className="file-picker-button">Escolher arquivo</span>
            <span className="file-picker-name">{resumeFile ? resumeFile.name : "Nenhum arquivo selecionado"}</span>
          </label>
          {uploading && <p className="hint">Extraindo com IA — pode levar até um minuto. Não feche esta página.</p>}
          <button disabled={uploading}>{uploading && <span className="spinner" />}{uploading ? "Extraindo…" : "Enviar currículo"}</button>
        </form>
      </div>
    </aside>
  );
}

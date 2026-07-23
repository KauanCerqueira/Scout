import { FormEvent } from "react";
import type { Evaluation, Materials } from "../lib/types";
import { api } from "../lib/api";
import { decisionPill, evaluationReasonLabel } from "../lib/format";

export function ManualJobCard({ profileId, jobTitle, jobText, onJobTitle, onJobText, evaluating, evaluation, materials, generating, onEvaluate, onGenerateMaterials }: {
  profileId: string;
  jobTitle: string;
  jobText: string;
  onJobTitle: (value: string) => void;
  onJobText: (value: string) => void;
  evaluating: boolean;
  evaluation: Evaluation | null;
  materials: Materials | null;
  generating: boolean;
  onEvaluate: (event: FormEvent) => void;
  onGenerateMaterials: () => void;
}) {
  return (
    <article className="card">
      <span className="title">Vaga manual (LinkedIn)</span>
      <p className="hint">O Scout apenas avalia e gera material; nunca acessa ou automatiza o LinkedIn.</p>
      <form onSubmit={onEvaluate}>
        <label>Título da vaga<input required value={jobTitle} onChange={(event) => onJobTitle(event.target.value)} placeholder="Ex.: Assistente jurídico sênior" /></label>
        <label>Descrição completa<textarea required value={jobText} onChange={(event) => onJobText(event.target.value)} placeholder="Cole aqui a descrição completa da vaga" /></label>
        <button disabled={evaluating}>{evaluating && <span className="spinner" />}{evaluating ? "Avaliando…" : "Avaliar vaga"}</button>
      </form>
      {evaluation && (
        <div className="salary-result eval-result">
          <span className={`pill ${decisionPill(evaluation.decision).pill}`}>{decisionPill(evaluation.decision).label}</span>
          <p className="eval-score">{evaluation.score === null ? "Sem score" : `${evaluation.score}/100`}<span className="unit">de compatibilidade</span></p>
          {evaluationReasonLabel(evaluation.reason) && <p className="hint">{evaluationReasonLabel(evaluation.reason)}</p>}
          {evaluation.score !== null && (
            <button className="secondary" onClick={onGenerateMaterials} disabled={generating}>{generating && <span className="spinner" />}{generating ? "Gerando…" : "Gerar currículo e respostas"}</button>
          )}
        </div>
      )}
      {materials && (
        <div className="salary-result">
          <a className="download" href={`${api}/profiles/${profileId}/resumes/${materials.resume.id}/download`}>Baixar currículo DOCX</a>
          {materials.answers.map((answer) => <p key={answer.question}><strong>{answer.question}</strong><br />{answer.answer}</p>)}
        </div>
      )}
    </article>
  );
}

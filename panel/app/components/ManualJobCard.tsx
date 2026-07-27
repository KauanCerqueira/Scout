import { FormEvent } from "react";
import type { Evaluation, Materials } from "../lib/types";
import { api } from "../lib/api";
import { decisionPill, evaluationHighlights, evaluationReasonLabel, fitBand } from "../lib/format";

export function ManualJobCard({
  profileId,
  jobTitle,
  jobText,
  onJobTitle,
  onJobText,
  evaluating,
  evaluation,
  materials,
  generating,
  onEvaluate,
  onGenerateMaterials,
  variant = "full",
}: {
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
  variant?: "full" | "home";
}) {
  const highlights = evaluation ? evaluationHighlights(evaluation.breakdown) : null;

  return (
    <article className={`${variant === "full" ? "card " : ""}manual-job-card manual-job-card-${variant}`}>
      <div className="manual-job-header">
        <div>
          {variant === "home" ? (
            <>
              <p className="label">Analisar uma vaga</p>
              <h2>Comece pela vaga que está na sua frente.</h2>
              <p className="manual-job-description">Cole o título e a descrição. O Scout mostra se vale seguir e como fortalecer sua candidatura.</p>
            </>
          ) : (
            <>
              <span className="title">Analise sua vaga real</span>
              <p className="hint">
                Cole o título e a descrição de uma vaga que você quer avaliar. O Scout analisa o fit
                e gera material; LinkedIn continua sem automação.
              </p>
            </>
          )}
        </div>
      </div>

      <form className="manual-job-form" onSubmit={onEvaluate}>
        <label>
          Título da vaga
          <input
            required
            value={jobTitle}
            onChange={(event) => onJobTitle(event.target.value)}
            placeholder="Ex.: Assistente juridico senior"
          />
        </label>
        <label>
          Descrição completa
          <textarea
            required
            value={jobText}
            onChange={(event) => onJobText(event.target.value)}
            placeholder="Cole aqui a descricao completa da vaga"
          />
        </label>
        <button disabled={evaluating}>
          {evaluating && <span className="spinner" />}
          {evaluating ? "Analisando sua vaga..." : "Analisar esta vaga"}
        </button>
      </form>

      {evaluation && highlights && (
        <section className="first-value-panel" aria-label="Primeira leitura da vaga">
          <div className="first-value-topline">
            <span className={`pill ${decisionPill(evaluation.decision).pill}`}>{decisionPill(evaluation.decision).label}</span>
            <span className="first-value-band">{fitBand(evaluation.score)}</span>
          </div>

          <div className="first-value-score">
            <div>
              <span className="label">Fit da vaga</span>
              <p className="eval-score">
                {evaluation.score === null ? "Sem score" : `${evaluation.score}/100`}
                <span className="unit">compatibilidade inicial</span>
              </p>
            </div>
            {evaluationReasonLabel(evaluation.reason) && (
              <p className="hint first-value-reason">{evaluationReasonLabel(evaluation.reason)}</p>
            )}
          </div>

          <div className="first-value-grid">
            <article className="first-value-card">
              <span className="label">Oportunidades</span>
              <ul className="insight-list">
                {highlights.opportunities.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </article>

            <article className="first-value-card">
              <span className="label">Pontos de atencao</span>
              <ul className="insight-list">
                {highlights.attention.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </article>
          </div>

          <article className="first-value-card first-value-card-wide">
            <span className="label">O que melhorar para esta vaga</span>
            <ul className="insight-list">
              {highlights.improvements.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </article>

          {evaluation.score !== null && (
            <div className="first-value-actions">
              <button onClick={onGenerateMaterials} disabled={generating}>
                {generating && <span className="spinner" />}
                {generating ? "Gerando..." : "Gerar meus materiais para esta vaga"}
              </button>
            </div>
          )}
        </section>
      )}

      {materials && (
        <div className="salary-result generated-materials">
          <a className="download" href={`${api}/profiles/${profileId}/resumes/${materials.resume.id}/download`}>
            Baixar currículo DOCX
          </a>
          <div className="generated-materials-list">
            {materials.answers.map((answer) => (
              <article key={answer.question} className="generated-answer">
                <strong>{answer.question}</strong>
                <p>{answer.answer}</p>
              </article>
            ))}
          </div>
        </div>
      )}
    </article>
  );
}

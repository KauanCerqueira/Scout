import type { FormEvent } from "react";
import type { Evaluation, Materials, Opportunity } from "../lib/types";
import { evaluationHighlights, fitBand, formatBrl, formatRelativeDate } from "../lib/format";
import { ManualJobCard } from "./ManualJobCard";

function salaryLabel(opportunity: Opportunity): string | null {
  const minimum = formatBrl(opportunity.salary_min_brl);
  const maximum = formatBrl(opportunity.salary_max_brl);
  if (minimum && maximum) return `R$ ${minimum}–${maximum}`;
  if (minimum) return `A partir de R$ ${minimum}`;
  if (maximum) return `Até R$ ${maximum}`;
  return null;
}

function mainReason(opportunity: Opportunity): string {
  const matched = Array.isArray(opportunity.breakdown.matched_terms)
    ? opportunity.breakdown.matched_terms.filter((item): item is string => typeof item === "string")
    : [];
  if (matched.length) return `${Math.min(matched.length, 4)} requisitos importantes atendidos`;
  return "Análise de compatibilidade disponível";
}

export function OpportunitiesWorkspace({
  opportunities,
  selected,
  preparingId,
  onSelect,
  onPrepare,
  onBack,
  manualOpen,
  onToggleManual,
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
}: {
  opportunities: Opportunity[];
  selected: Opportunity | null;
  preparingId: string | null;
  onSelect: (opportunity: Opportunity) => void;
  onPrepare: (opportunity: Opportunity) => void;
  onBack: () => void;
  manualOpen: boolean;
  onToggleManual: () => void;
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
  if (selected) {
    const highlights = evaluationHighlights(selected.breakdown);
    const salary = salaryLabel(selected);
    const recommended = (selected.score ?? 0) >= 60;
    return (
      <section className="opportunity-detail" aria-labelledby="opportunity-detail-title">
        <button type="button" className="text-button back-button" onClick={onBack}>← Voltar para oportunidades</button>
        <header className="opportunity-detail-header">
          <div>
            <p className="label">
              {selected.company ? `${selected.company} · ` : ""}
              {selected.source} · {selected.location || "Local não informado"}
            </p>
            <h1 id="opportunity-detail-title">{selected.title}</h1>
            <p className={`opportunity-verdict ${recommended ? "is-positive" : "is-cautious"}`}>
              {recommended
                ? "Vale considerar uma candidatura."
                : "Revise com cautela antes de investir seu tempo."}
            </p>
          </div>
          <div className="detail-score">
            <strong>{selected.score ?? "—"}<small>/100</small></strong>
            <span>compatibilidade estimada</span>
          </div>
        </header>

        <div className="opportunity-detail-meta">
          {selected.work_model && <span>{selected.work_model}</span>}
          {salary && <span>{salary}</span>}
          <span>{formatRelativeDate(selected.evaluated_at)}</span>
          <a href={selected.url} target="_blank" rel="noreferrer">Ver vaga original ↗</a>
        </div>

        <div className="decision-grid">
          <article className="decision-positive">
            <p className="label">Por que pode valer a pena</p>
            <ul>{highlights.opportunities.map((item) => <li key={item}>{item}</li>)}</ul>
          </article>
          <article className="decision-attention">
            <p className="label">O que revisar antes</p>
            <ul>{highlights.attention.map((item) => <li key={item}>{item}</li>)}</ul>
          </article>
        </div>

        <section className="next-step-panel">
          <div>
            <p className="label">Próximo passo</p>
            <h2>{selected.application_status ? "Esta candidatura já está em andamento." : "Prepare uma candidatura específica para esta vaga."}</h2>
            <p>O Scout gera um currículo direcionado e encaminha o item conforme o modo seguro do seu perfil.</p>
          </div>
          <button
            type="button"
            onClick={() => onPrepare(selected)}
            disabled={preparingId === selected.evaluation_id || Boolean(selected.application_status)}
          >
            {preparingId === selected.evaluation_id
              ? "Preparando candidatura…"
              : selected.application_status
                ? "Candidatura preparada"
                : "Preparar minha candidatura"}
          </button>
        </section>
      </section>
    );
  }

  return (
    <section className="opportunities-workspace" aria-labelledby="opportunities-title">
      <header className="workspace-page-heading">
        <div>
          <p className="today-greeting">Oportunidades</p>
          <h1 id="opportunities-title">Quais vagas valem seu tempo?</h1>
          <p>Resultados encontrados e avaliados pelo Scout, ordenados pelo potencial de compatibilidade.</p>
        </div>
        <button type="button" className="secondary" onClick={onToggleManual}>
          {manualOpen ? "Fechar análise manual" : "Analisar vaga do LinkedIn"}
        </button>
      </header>

      {manualOpen && (
        <div className="manual-opportunity-backdrop" role="presentation" onMouseDown={(event) => {
          if (event.target === event.currentTarget) onToggleManual();
        }}>
          <section className="manual-opportunity-dialog" role="dialog" aria-modal="true" aria-labelledby="manual-opportunity-title">
            <div className="manual-dialog-heading">
              <div>
                <p className="label">Análise avulsa</p>
                <h2 id="manual-opportunity-title">Quer conferir uma vaga que encontrou?</h2>
                <p>Cole a vaga do LinkedIn ou de outra fonte. Isso não inicia nenhuma automação.</p>
              </div>
              <button type="button" className="dialog-close" onClick={onToggleManual} aria-label="Fechar análise">×</button>
            </div>
            <ManualJobCard
              profileId={profileId}
              jobTitle={jobTitle}
              jobText={jobText}
              onJobTitle={onJobTitle}
              onJobText={onJobText}
              evaluating={evaluating}
              evaluation={evaluation}
              materials={materials}
              generating={generating}
              onEvaluate={onEvaluate}
              onGenerateMaterials={onGenerateMaterials}
            />
          </section>
        </div>
      )}

      {opportunities.length ? (
        <div className="opportunities-list">
          {opportunities
            .slice()
            .sort((a, b) => (b.score ?? -1) - (a.score ?? -1))
            .map((opportunity) => (
              <button
                type="button"
                key={opportunity.evaluation_id}
                className="opportunity-row"
                onClick={() => onSelect(opportunity)}
              >
                <span className="opportunity-row-score">
                  <strong>{opportunity.score ?? "—"}<small>/100</small></strong>
                  <small>{fitBand(opportunity.score)}</small>
                </span>
                <span className="opportunity-row-main">
                  <strong>{opportunity.title}</strong>
                  <small>
                    {opportunity.company || "Empresa não informada"}
                    {opportunity.location ? ` · ${opportunity.location}` : ""}
                  </small>
                  <span className="opportunity-row-insight">
                    {mainReason(opportunity)}
                    {salaryLabel(opportunity) ? ` · ${salaryLabel(opportunity)}` : ""}
                    {` · ${formatRelativeDate(opportunity.evaluated_at)}`}
                  </span>
                </span>
                <span className="opportunity-row-status">
                  {opportunity.application_status ? "Em candidatura" : opportunity.has_materials ? "Material pronto" : "Ver análise"}
                  <span aria-hidden="true">→</span>
                </span>
              </button>
            ))}
        </div>
      ) : (
        <div className="directional-empty large-empty">
          <h2>Nenhuma oportunidade encontrada ainda.</h2>
          <p>Volte para Hoje e inicie uma rodada de busca nas fontes habilitadas.</p>
        </div>
      )}
    </section>
  );
}

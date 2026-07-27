import type { ApplicationSummary, Review } from "../lib/types";
import { ReviewQueueCard } from "./ReviewQueueCard";

const STATUS_LABELS: Record<string, string> = {
  pronta: "Pronta para envio",
  reservada: "Preparando envio",
  em_envio: "Enviando",
  aguardando_humano: "Precisa de você",
  enviada: "Enviada",
  revisao_manual: "Aguardando revisão",
  falha_ambigua: "Confirmação pendente",
  falha_final: "Falhou",
  cancelada: "Descartada",
};

const COMPLETED_STATUSES = new Set(["enviada", "cancelada", "falha_final"]);

function nextAction(status: string): string {
  if (status === "revisao_manual" || status === "aguardando_humano") return "Revisar agora";
  if (status === "pronta") return "Aguardando envio";
  if (status === "enviada") return "Ver vaga enviada";
  if (status === "falha_ambigua" || status === "falha_final") return "Ver o que aconteceu";
  return "Acompanhar vaga";
}

function ApplicationRow({ application, hasPendingReview }: { application: ApplicationSummary; hasPendingReview: boolean }) {
  const needsReview = application.status === "revisao_manual" || application.status === "aguardando_humano";
  const date = new Date(application.updated_at);
  const updatedLabel = Number.isNaN(date.getTime())
    ? "Atualização não informada"
    : `Atualizada em ${date.toLocaleDateString("pt-BR")} às ${date.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}`;

  return (
    <article className="application-row">
      <div className="application-main">
        <strong>{application.title}</strong>
        <span>
          {application.company || "Empresa não informada"} · {application.source} · {application.score ?? "—"}/100
        </span>
      </div>
      <div className="application-state">
        <span className={`status-dot status-${application.status}`} />
        <strong>{STATUS_LABELS[application.status] ?? application.status.replaceAll("_", " ")}</strong>
        <small>{updatedLabel}</small>
      </div>
      {needsReview && hasPendingReview ? (
        <button type="button" className="application-action" onClick={() => document.getElementById("pending-reviews")?.scrollIntoView({ behavior: "smooth" })}>
          {nextAction(application.status)} ↑
        </button>
      ) : (
        <a className="application-action" href={application.url} target="_blank" rel="noreferrer">
          {nextAction(application.status)} ↗
        </a>
      )}
    </article>
  );
}

export function ApplicationsWorkspace({
  applications,
  reviews,
  onDecide,
}: {
  applications: ApplicationSummary[];
  reviews: Review[];
  onDecide: (review: Review, approved: boolean) => void;
}) {
  const pending = reviews.filter((review) => review.status === "pendente");
  const active = applications.filter((application) => !COMPLETED_STATUSES.has(application.status));
  const completed = applications.filter((application) => COMPLETED_STATUSES.has(application.status));
  return (
    <section className="applications-workspace" aria-labelledby="applications-title">
      <header className="workspace-page-heading">
        <div>
          <p className="today-greeting">Candidaturas</p>
          <h1 id="applications-title">O que aconteceu com as vagas que você decidiu seguir?</h1>
          <p>Acompanhe preparações, revisões e envios sem precisar interpretar logs técnicos.</p>
        </div>
      </header>

      {pending.length > 0 && (
        <div className="priority-review-block" id="pending-reviews">
          <p className="label">Precisa da sua atenção</p>
          <h2>{pending.length} {pending.length === 1 ? "decisão aguarda" : "decisões aguardam"} você.</h2>
          <ReviewQueueCard reviews={pending} onDecide={onDecide} />
        </div>
      )}

      {applications.length ? (
        <div className="application-groups">
          {active.length > 0 && (
            <section className="application-group" aria-labelledby="active-applications">
              <div className="application-group-heading">
                <div>
                  <p className="label">Em andamento</p>
                  <h2 id="active-applications">O que acontece agora</h2>
                </div>
                <span>{active.length}</span>
              </div>
              <div className="applications-list">
                {active.map((application) => <ApplicationRow key={application.id} application={application} hasPendingReview={pending.length > 0} />)}
              </div>
            </section>
          )}
          {completed.length > 0 && (
            <section className="application-group" aria-labelledby="completed-applications">
              <div className="application-group-heading">
                <div>
                  <p className="label">Histórico</p>
                  <h2 id="completed-applications">Candidaturas concluídas</h2>
                </div>
                <span>{completed.length}</span>
              </div>
              <div className="applications-list is-muted">
                {completed.map((application) => <ApplicationRow key={application.id} application={application} hasPendingReview={false} />)}
              </div>
            </section>
          )}
        </div>
      ) : (
        <div className="directional-empty large-empty">
          <h2>Você ainda não preparou nenhuma candidatura.</h2>
          <p>Quando uma oportunidade fizer sentido, ela aparecerá aqui desde a preparação até o envio.</p>
        </div>
      )}
    </section>
  );
}

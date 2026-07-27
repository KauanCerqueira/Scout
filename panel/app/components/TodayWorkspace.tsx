import type {
  ApplicationSummary,
  DiscoveryRun,
  Opportunity,
  ProfileVersion,
  Safety,
} from "../lib/types";
import { fitBand, formatRelativeDate } from "../lib/format";

const ACTIVE_RUN = new Set(["na_fila", "buscando"]);

export function TodayWorkspace({
  profile,
  safety,
  pendingReviewCount,
  run,
  opportunities,
  applications,
  onStartDiscovery,
  onOpenOpportunities,
  onOpenOpportunity,
  onOpenCandidaturas,
  onOpenConfiguracoes,
}: {
  profile: ProfileVersion | null;
  safety: Safety;
  pendingReviewCount: number;
  run: DiscoveryRun | null;
  opportunities: Opportunity[];
  applications: ApplicationSummary[];
  onStartDiscovery: () => void;
  onOpenOpportunities: () => void;
  onOpenOpportunity: (opportunity: Opportunity) => void;
  onOpenCandidaturas: () => void;
  onOpenConfiguracoes: () => void;
}) {
  const isRunning = Boolean(run && ACTIVE_RUN.has(run.status));
  const completed = run?.completed_platforms.length ?? 0;
  const total = run?.platforms.length ?? 0;
  const progress = total ? Math.round((completed / total) * 100) : 0;
  const recommended = opportunities.filter((item) => (item.score ?? 0) >= 60);
  const preview = (recommended.length ? recommended : opportunities).slice(0, 3);
  const hasAttention = pendingReviewCount > 0 || safety.kill_switch_enabled;
  const roles = profile?.target_roles.slice(0, 2).join(" · ");

  return (
    <div className="today-workspace discovery-home">
      <header className="today-intro">
        <p className="today-greeting">Hoje no Scout</p>
        <h1>Encontre oportunidades que combinam com você.</h1>
        <p>
          O Scout consulta suas fontes, compara cada vaga com o seu perfil e organiza
          somente o que merece sua atenção.
        </p>
        {profile && <span className="today-profile-context">{roles || profile.profession}</span>}
      </header>

      <section className={`discovery-command ${isRunning ? "is-running" : ""}`} aria-labelledby="discovery-command-title">
        <div className="discovery-command-copy">
          <p className="label">Busca sob demanda</p>
          <h2 id="discovery-command-title">
            {isRunning ? "O Scout está procurando novas vagas." : `Encontrar novas vagas${profile?.label ? ` para ${profile.label.split(" ")[0]}` : ""}.`}
          </h2>
          <p>
            {isRunning
              ? `${completed} de ${total} fontes concluídas. Você pode continuar usando o painel.`
              : run
                ? `Última busca: ${formatRelativeDate(run.finished_at ?? run.created_at)}.`
                : "Inicie quando quiser. Nenhuma candidatura será enviada por causa desta busca."}
          </p>
        </div>

        <div className="discovery-command-action">
          <button type="button" onClick={onStartDiscovery} disabled={isRunning}>
            {isRunning ? "Buscando oportunidades…" : run ? "Buscar novamente" : "Buscar vagas agora"}
          </button>
          <span>{total || 6} fontes públicas habilitadas</span>
        </div>

        {isRunning && (
          <div className="discovery-progress" aria-label={`${progress}% da busca concluída`}>
            <span style={{ width: `${Math.max(progress, 8)}%` }} />
          </div>
        )}

        {run && (run.status === "parcial" || run.status === "falhou") && (
          <div className="discovery-run-warning" role="status">
            <strong>{run.status === "falhou" ? "A rodada não foi concluída." : "Busca concluída parcialmente."}</strong>
            <span>{Object.keys(run.failed_platforms).length} fonte(s) apresentaram problema.</span>
          </div>
        )}
      </section>

      <section className="today-insight" aria-label="Resumo do Scout">
        <div>
          <p className="label">O que merece atenção agora</p>
          <h2>
            {recommended.length
              ? `${recommended.length} ${recommended.length === 1 ? "oportunidade combina" : "oportunidades combinam"} com seu perfil.`
              : "Nenhuma oportunidade recomendada nesta rodada."}
          </h2>
        </div>
        <div className="today-metrics">
        <article>
          <span>Encontradas</span>
          <strong>{opportunities.length}</strong>
        </article>
        <article>
          <span>Recomendadas</span>
          <strong>{recommended.length}</strong>
        </article>
        <article>
          <span>Em andamento</span>
          <strong>{applications.length}</strong>
        </article>
        </div>
      </section>

      {hasAttention && (
        <section className="attention-panel" aria-labelledby="attention-title">
          <div>
            <p className="label">Precisa da sua atenção</p>
            <h2 id="attention-title">
              {pendingReviewCount > 0
                ? `${pendingReviewCount} ${pendingReviewCount === 1 ? "decisão aguarda" : "decisões aguardam"} você.`
                : "Os envios automáticos estão pausados."}
            </h2>
            <p>
              {pendingReviewCount > 0
                ? "Revise os itens antes que eles avancem."
                : "A busca continua disponível; somente o envio de candidaturas está pausado."}
            </p>
          </div>
          <button type="button" className="secondary" onClick={pendingReviewCount > 0 ? onOpenCandidaturas : onOpenConfiguracoes}>
            {pendingReviewCount > 0 ? "Revisar decisões" : "Ver automação"}
          </button>
        </section>
      )}

      <section className="opportunity-preview" aria-labelledby="opportunity-preview-title">
        <div className="section-heading-row">
          <div>
            <p className="label">Melhores oportunidades</p>
            <h2 id="opportunity-preview-title">
              {preview.length ? "Comece pelas vagas com maior potencial." : "Sua próxima busca aparecerá aqui."}
            </h2>
          </div>
          {opportunities.length > 0 && (
            <button type="button" className="text-button" onClick={onOpenOpportunities}>
              Ver todas
            </button>
          )}
        </div>

        {preview.length ? (
          <div className="opportunity-preview-list">
            {preview.map((opportunity) => (
              <button
                type="button"
                className="opportunity-preview-item"
                key={opportunity.evaluation_id}
                onClick={() => onOpenOpportunity(opportunity)}
              >
                <span>
                  <strong>{opportunity.title}</strong>
                  <small>
                    {opportunity.company ? `${opportunity.company} · ` : ""}
                    {opportunity.location || "Local não informado"} · {formatRelativeDate(opportunity.evaluated_at)}
                  </small>
                </span>
                <span className="opportunity-score">
                  <strong>{opportunity.score ?? "—"}</strong>
                  <small>{fitBand(opportunity.score)}</small>
                </span>
              </button>
            ))}
          </div>
        ) : (
          <div className="directional-empty">
            <p>Inicie uma rodada para o Scout consultar as fontes e avaliar as vagas encontradas.</p>
            <button type="button" className="secondary" onClick={onStartDiscovery} disabled={isRunning}>
              Buscar minhas primeiras vagas
            </button>
          </div>
        )}
      </section>
    </div>
  );
}

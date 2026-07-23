import type { Safety } from "../lib/types";

export function StatusStrip({ safety, mode, pendingReviewCount }: { safety: Safety; mode: string | null; pendingReviewCount: number }) {
  const automatic = mode === "automatico";
  return (
    <div className="status-strip" aria-label="Resumo do perfil ativo">
      <div className="status-cell">
        <span className="label">Automação</span>
        <span className={`pill ${safety.kill_switch_enabled ? "pill-attention" : "pill-safe"}`}>{safety.kill_switch_enabled ? "Pausada" : "Ativa"}</span>
      </div>
      <div className="status-cell">
        <span className="label">Modo de candidatura</span>
        {mode === null
          ? <span className="status-value status-value-mode">—</span>
          : <span className="status-value status-value-mode">{automatic ? "Automático" : "Manual"}<span className="unit">{automatic ? "envia até o teto diário" : "você revisa cada envio"}</span></span>}
      </div>
      <div className="status-cell">
        <span className="label">Envios hoje</span>
        <span className="status-value">{safety.automatic_submissions_today}<span className="unit">de {safety.daily_submission_limit} · restam {safety.remaining_submissions_today}</span></span>
      </div>
      <div className="status-cell">
        <span className="label">Fila manual</span>
        <span className="status-value">{pendingReviewCount}<span className="unit">pendente{pendingReviewCount === 1 ? "" : "s"}</span></span>
      </div>
    </div>
  );
}

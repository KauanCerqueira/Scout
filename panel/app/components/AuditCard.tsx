import { FormEvent } from "react";
import type { Audit, Platform } from "../lib/types";
import { auditEventLabel } from "../lib/format";

const MAX_ROWS = 50;

export function AuditCard({ audit, auditFrom, auditTo, auditPlatform, onAuditFrom, onAuditTo, onAuditPlatform, platforms, onFilter, onClearFilters }: {
  audit: Audit[];
  auditFrom: string;
  auditTo: string;
  auditPlatform: string;
  onAuditFrom: (value: string) => void;
  onAuditTo: (value: string) => void;
  onAuditPlatform: (value: string) => void;
  platforms: Platform[];
  onFilter: (event: FormEvent) => void;
  onClearFilters: () => void;
}) {
  const hasFilters = Boolean(auditFrom || auditTo || auditPlatform);
  const visible = audit.slice(0, MAX_ROWS);

  return (
    <article className="card">
      <span className="title">Auditoria</span>
      <p className="hint">Tudo o que o Scout fez em nome deste perfil, em linguagem simples.</p>
      <form className="audit-filters" onSubmit={onFilter}>
        <label>De<input type="date" value={auditFrom} onChange={(event) => onAuditFrom(event.target.value)} /></label>
        <label>Até<input type="date" value={auditTo} onChange={(event) => onAuditTo(event.target.value)} /></label>
        <label>Plataforma<select value={auditPlatform} onChange={(event) => onAuditPlatform(event.target.value)}><option value="">Todas</option>{platforms.map((platform) => <option key={platform.platform} value={platform.platform}>{platform.platform}</option>)}</select></label>
        <div className="audit-filter-actions">
          <button className="secondary" type="submit">Filtrar</button>
          {hasFilters && <button type="button" className="link" onClick={onClearFilters}>Limpar filtros</button>}
        </div>
      </form>
      {audit.length > MAX_ROWS && <p className="audit-count">Mostrando {MAX_ROWS} de {audit.length} eventos — use os filtros para refinar.</p>}
      {visible.length ? (
        <div className="audit-list">
          {visible.map((event) => {
            const payloadEntries = Object.entries(event.payload ?? {}).filter(([, value]) => value !== null && value !== undefined && value !== "");
            return (
              <div className="audit-row" key={event.id}>
                <div className="audit-main">
                  <span>{auditEventLabel(event.event_type)}{typeof event.payload.platform === "string" && ` · ${event.payload.platform}`}</span>
                  {payloadEntries.length > 0 && (
                    <details className="audit-payload">
                      <summary>Detalhes</summary>
                      <dl>
                        {payloadEntries.map(([key, value]) => (
                          <div className="audit-payload-row" key={key}>
                            <dt>{key}</dt>
                            <dd>{typeof value === "object" ? JSON.stringify(value) : String(value)}</dd>
                          </div>
                        ))}
                      </dl>
                    </details>
                  )}
                </div>
                <span className="timestamp">{new Date(event.occurred_at).toLocaleString("pt-BR")}</span>
              </div>
            );
          })}
        </div>
      ) : <p className="hint">{hasFilters ? "Nenhum evento para os filtros escolhidos." : "Nenhum evento registrado ainda."}</p>}
    </article>
  );
}

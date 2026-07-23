import type { Platform, PlatformField, SourceHealth } from "../lib/types";
import { PLATFORM_FIELD_LABELS } from "../lib/format";

export function PlatformsCard({ platforms, health, pendingKey, onToggle, onConfigure }: {
  platforms: Platform[];
  health: Record<string, SourceHealth>;
  pendingKey: string | null;
  onToggle: (platform: Platform, field: PlatformField) => void;
  onConfigure: (platform: Platform) => void;
}) {
  return (
    <article className="card">
      <span className="title">Plataformas</span>
      <div className="platform-grid">
        {platforms.map((platform) => {
          const platformHealth = health[platform.platform];
          return (
            <div className="platform" key={platform.id}>
              <div className="platform-head">
                <strong>{platform.platform}</strong>
                <span className={`pill ${platformHealth?.active === false ? "pill-danger" : "pill-safe"}`}>{platformHealth?.active === false ? "desativada" : "saudável"}</span>
              </div>
              {(["discovery_enabled", "submission_enabled"] as const).map((field) => {
                const pending = pendingKey === `${platform.platform}:${field}`;
                return (
                  <label key={field}>
                    <input type="checkbox" checked={platform[field]} disabled={pending} onChange={() => onToggle(platform, field)} />
                    {PLATFORM_FIELD_LABELS[field]}{pending && "…"}
                  </label>
                );
              })}
              <span className={`pill ${platform.account_configured ? "pill-safe" : "pill-neutral"}`}>{platform.account_configured ? "conta configurada" : "sem conta"}</span>
              {platform.automation_block_reason && <span className="hint">{platform.automation_block_reason}</span>}
              {platformHealth?.disabled_reason && <span className="hint">{platformHealth.disabled_reason}</span>}
              <button type="button" className="secondary" onClick={() => onConfigure(platform)}>Configurar</button>
            </div>
          );
        })}
      </div>
    </article>
  );
}

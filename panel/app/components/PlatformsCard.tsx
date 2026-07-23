import type { Platform, PlatformField } from "../lib/types";
import { PLATFORM_FIELD_LABELS } from "../lib/format";

export function PlatformsCard({ platforms, pendingKey, onToggle }: {
  platforms: Platform[];
  pendingKey: string | null;
  onToggle: (platform: Platform, field: PlatformField) => void;
}) {
  return (
    <article className="card">
      <span className="title">Plataformas</span>
      <div className="platform-grid">
        {platforms.map((platform) => (
          <div className="platform" key={platform.id}>
            <strong>{platform.platform}</strong>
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
          </div>
        ))}
      </div>
    </article>
  );
}

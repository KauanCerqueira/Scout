import type { Platform, PlatformField, SourceHealth } from "../lib/types";

function platformLabel(value: string): string {
  return value.charAt(0).toUpperCase() + value.slice(1);
}

function sourceMessage(sourceHealth: SourceHealth | undefined): { label: string; tone: string; detail: string } {
  if (!sourceHealth) return { label: "Aguardando verificação", tone: "pill-neutral", detail: "A fonte será verificada na próxima busca." };
  if (sourceHealth.active) return { label: "Disponível", tone: "pill-safe", detail: "O Scout consegue consultar esta fonte." };
  return {
    label: "Temporariamente indisponível",
    tone: "pill-attention",
    detail: "A estrutura da fonte mudou ou não respondeu. Tentaremos novamente com segurança.",
  };
}

export function PlatformsCard({ platforms, health, pendingKey, onToggle, onConfigure }: {
  platforms: Platform[];
  health: Record<string, SourceHealth>;
  pendingKey: string | null;
  onToggle: (platform: Platform, field: PlatformField) => void;
  onConfigure: (platform: Platform) => void;
}) {
  return (
    <div className="platform-settings">
      <section className="settings-section">
        <div className="settings-section-heading">
          <div>
            <p className="label">Fontes de busca</p>
            <h2>Onde o Scout procura oportunidades</h2>
            <p>Uma conta conectada não é necessária para consultar páginas públicas.</p>
          </div>
        </div>
        <div className="settings-table">
        {platforms.map((platform) => {
          const platformHealth = health[platform.platform];
          const source = sourceMessage(platformHealth);
          const pending = pendingKey === `${platform.platform}:discovery_enabled`;
          return (
            <div className="settings-row" key={`discovery-${platform.id}`}>
              <div className="settings-source">
                <span className="source-monogram" aria-hidden="true">{platform.platform.charAt(0).toUpperCase()}</span>
                <div>
                  <strong>{platformLabel(platform.platform)}</strong>
                  <small>{source.detail}</small>
                </div>
              </div>
              <span className={`pill ${source.tone}`}>{source.label}</span>
              <label className="switch-control">
                <input type="checkbox" checked={platform.discovery_enabled} disabled={pending} onChange={() => onToggle(platform, "discovery_enabled")} />
                <span aria-hidden="true" />
                {platform.discovery_enabled ? "Ativa" : "Pausada"}{pending && "…"}
              </label>
            </div>
          );
        })}
        </div>
      </section>

      <section className="settings-section">
        <div className="settings-section-heading">
          <div>
            <p className="label">Envio de candidaturas</p>
            <h2>Quais plataformas podem agir em seu nome</h2>
            <p>Habilitar envio é independente da busca e sempre respeita seu modo de revisão.</p>
          </div>
        </div>
        <div className="settings-table">
          {platforms.map((platform) => {
            const pending = pendingKey === `${platform.platform}:submission_enabled`;
            const blocked = !platform.account_configured || Boolean(platform.automation_block_reason);
            return (
              <div className="settings-row" key={`submission-${platform.id}`}>
                <div className="settings-source">
                  <span className="source-monogram" aria-hidden="true">{platform.platform.charAt(0).toUpperCase()}</span>
                  <div>
                    <strong>{platformLabel(platform.platform)}</strong>
                    <small>
                      {platform.account_configured
                        ? "Conta pronta para autenticação."
                        : "Conecte sua conta antes de habilitar envios."}
                    </small>
                  </div>
                </div>
                <span className={`pill ${platform.account_configured ? "pill-safe" : "pill-neutral"}`}>
                  {platform.account_configured ? "Conta conectada" : "Sem conta"}
                </span>
                <div className="settings-row-actions">
                  <label className="switch-control">
                    <input type="checkbox" checked={platform.submission_enabled} disabled={pending || blocked} onChange={() => onToggle(platform, "submission_enabled")} />
                    <span aria-hidden="true" />
                    {platform.submission_enabled ? "Envio ativo" : "Envio inativo"}{pending && "…"}
                  </label>
                  <button type="button" className="secondary compact" onClick={() => onConfigure(platform)}>
                    {platform.account_configured ? "Gerenciar" : "Conectar"}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}

import type { Profile } from "../lib/types";

export type WorkspaceSection = "hoje" | "oportunidades" | "candidaturas" | "perfil" | "configuracoes";

const NAVIGATION: { key: WorkspaceSection; label: string }[] = [
  { key: "hoje", label: "Hoje" },
  { key: "oportunidades", label: "Oportunidades" },
  { key: "candidaturas", label: "Candidaturas" },
  { key: "perfil", label: "Perfil de busca" },
  { key: "configuracoes", label: "Configurações" },
];

export function Sidebar({ profiles, selectedId, activeSection, onNavigate }: {
  profiles: Profile[];
  selectedId: string;
  activeSection: WorkspaceSection;
  onNavigate: (section: WorkspaceSection) => void;
}) {
  const selectedProfile = profiles.find((profile) => profile.id === selectedId);
  return (
    <aside className="sidebar">
      <div className="profile-picker">
        <div className="profile-picker-summary">
          <span className="profile-avatar" aria-hidden="true">{selectedProfile?.label.trim().charAt(0).toUpperCase() || "S"}</span>
          <span>
            <strong>{selectedProfile?.label || "Selecione um perfil"}</strong>
            <small>{selectedProfile?.profession || "Seu espaço no Scout"}</small>
          </span>
        </div>
      </div>

      {selectedProfile && <nav className="workspace-nav" aria-label="Navegação do painel">
        {NAVIGATION.map((item) => (
          <button
            key={item.key}
            type="button"
            className={activeSection === item.key ? "active" : ""}
            onClick={() => onNavigate(item.key)}
          >
            {item.label}
          </button>
        ))}
      </nav>}

      <p className="sidebar-account-note">Conta individual · um perfil profissional</p>
    </aside>
  );
}

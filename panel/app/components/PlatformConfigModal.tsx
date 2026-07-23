import { FormEvent, useEffect, useRef, useState } from "react";
import type { Platform, SourceHealth } from "../lib/types";

export function PlatformConfigModal({ platform, health, saving, onClose, onSaveCredential }: {
  platform: Platform | null;
  health: SourceHealth | null;
  saving: boolean;
  onClose: () => void;
  onSaveCredential: (platform: string, username: string, secret: string) => Promise<void>;
}) {
  const [username, setUsername] = useState("");
  const [secret, setSecret] = useState("");
  const usernameRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!platform) return;
    setUsername("");
    setSecret("");
    const timer = setTimeout(() => usernameRef.current?.focus(), 0);
    return () => clearTimeout(timer);
  }, [platform]);

  useEffect(() => {
    if (!platform) return;
    const onKey = (event: KeyboardEvent) => { if (event.key === "Escape" && !saving) onClose(); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [platform, saving, onClose]);

  if (!platform) return null;

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!platform || !username.trim() || !secret) return;
    await onSaveCredential(platform.platform, username.trim(), secret);
  }

  return (
    <div className="dialog-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget && !saving) onClose(); }}>
      <div className="dialog" role="dialog" aria-modal="true" aria-labelledby="platform-modal-title">
        <h2 id="platform-modal-title" className="title" style={{ textTransform: "capitalize" }}>{platform.platform}</h2>

        <div className="platform-modal-status">
          <span className={`pill ${health?.active === false ? "pill-danger" : "pill-safe"}`}>{health?.active === false ? "Fonte desativada" : "Fonte saudável"}</span>
          <span className={`pill ${platform.account_configured ? "pill-safe" : "pill-neutral"}`}>{platform.account_configured ? "Conta configurada" : "Sem conta"}</span>
        </div>
        {health?.disabled_reason && <p className="hint">{health.disabled_reason}</p>}
        {platform.automation_block_reason && <p className="hint">{platform.automation_block_reason}</p>}

        <form onSubmit={handleSubmit}>
          <label>Usuário / e-mail da conta<input ref={usernameRef} required value={username} onChange={(event) => setUsername(event.target.value)} placeholder={`Login usado na ${platform.platform}`} /></label>
          <label>Senha<input required type="password" value={secret} onChange={(event) => setSecret(event.target.value)} placeholder="••••••••" autoComplete="new-password" /></label>
          <p className="hint">Guardado no Credential Manager do Windows, nunca em texto puro. Substitui a credencial anterior desta plataforma para este perfil.</p>
          <div className="dialog-actions">
            <button type="button" className="secondary" onClick={onClose} disabled={saving}>Cancelar</button>
            <button disabled={saving || !username.trim() || !secret}>{saving && <span className="spinner" />}{saving ? "Salvando…" : "Salvar credencial"}</button>
          </div>
        </form>
      </div>
    </div>
  );
}

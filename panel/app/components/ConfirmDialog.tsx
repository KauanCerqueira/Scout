import { useEffect, useRef, useState } from "react";

export type ConfirmRequest = {
  title: string;
  body: string;
  confirmLabel: string;
  tone?: "primary" | "danger";
  action: () => void | Promise<void>;
};

export function ConfirmDialog({ request, onClose }: { request: ConfirmRequest | null; onClose: () => void }) {
  const [busy, setBusy] = useState(false);
  const confirmRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!request) return;
    setBusy(false);
    const timer = setTimeout(() => confirmRef.current?.focus(), 0);
    return () => clearTimeout(timer);
  }, [request]);

  useEffect(() => {
    if (!request) return;
    const onKey = (event: KeyboardEvent) => { if (event.key === "Escape" && !busy) onClose(); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [request, busy, onClose]);

  if (!request) return null;

  const run = async () => {
    setBusy(true);
    try {
      await request.action();
      onClose();
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="dialog-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget && !busy) onClose(); }}>
      <div className="dialog" role="alertdialog" aria-modal="true" aria-labelledby="confirm-dialog-title" aria-describedby="confirm-dialog-body">
        <h2 id="confirm-dialog-title" className="title">{request.title}</h2>
        <p id="confirm-dialog-body" className="dialog-body">{request.body}</p>
        <div className="dialog-actions">
          <button type="button" className="secondary" onClick={onClose} disabled={busy}>Cancelar</button>
          <button ref={confirmRef} type="button" className={request.tone === "danger" ? "danger" : undefined} onClick={run} disabled={busy}>
            {busy && <span className="spinner" />}{request.confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
}

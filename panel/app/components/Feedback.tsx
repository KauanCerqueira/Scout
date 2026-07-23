import type { Notice } from "../lib/types";

export function Feedback({ notice, onDismiss }: { notice: Notice | null; onDismiss: () => void }) {
  return (
    <div className="notice-slot" role="status" aria-live="polite">
      {notice && (
        <p className={`notice-banner notice-${notice.kind}`}>
          <span>{notice.text}</span>
          <button type="button" className="notice-dismiss" onClick={onDismiss} aria-label="Dispensar mensagem">×</button>
        </p>
      )}
    </div>
  );
}

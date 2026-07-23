import { FormEvent } from "react";
import type { Safety } from "../lib/types";

export function SafetyCard({ safety, mode, dailyLimit, onDailyLimit, modePending, onToggleKillSwitch, onSaveDailyLimit, onChangeMode }: {
  safety: Safety;
  mode: string | null;
  dailyLimit: string;
  onDailyLimit: (value: string) => void;
  modePending: boolean;
  onToggleKillSwitch: () => void;
  onSaveDailyLimit: (event: FormEvent) => void;
  onChangeMode: (mode: string) => void;
}) {
  const limitInvalid = dailyLimit.trim() === "" || !/^\d+$/.test(dailyLimit.trim());

  return (
    <article className="card">
      <span className="title">Safety</span>
      <button className={safety.kill_switch_enabled ? undefined : "danger"} onClick={onToggleKillSwitch}>{safety.kill_switch_enabled ? "Retomar automação" : "Pausar automação"}</button>
      <p className="hint">Pausar interrompe qualquer envio até você retomar. A descoberta de vagas continua.</p>
      <form onSubmit={onSaveDailyLimit}>
        <label>Teto diário de envios automáticos<input type="number" min="0" value={dailyLimit} onChange={(event) => onDailyLimit(event.target.value)} /></label>
        {limitInvalid && <span className="field-error">Informe um número inteiro igual ou maior que zero.</span>}
        <button className="secondary" disabled={limitInvalid}>Salvar teto</button>
      </form>
      {mode !== null && (
        <label>Modo de candidatura
          <select value={mode} disabled={modePending} onChange={(event) => onChangeMode(event.target.value)}>
            <option value="manual">Revisão manual — você aprova cada envio</option>
            <option value="automatico">Automático — envia até o teto diário</option>
          </select>
        </label>
      )}
    </article>
  );
}

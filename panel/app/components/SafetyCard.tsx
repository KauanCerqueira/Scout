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
    <section className="settings-section automation-settings">
      <div className="settings-section-heading automation-heading">
        <div>
          <p className="label">Automação e segurança</p>
          <h2>Como o Scout pode avançar com uma candidatura</h2>
          <p>Busca e análise continuam funcionando mesmo quando os envios estão pausados.</p>
        </div>
        <span className={`automation-status ${safety.kill_switch_enabled ? "is-paused" : "is-active"}`}>
          <i aria-hidden="true" />
          {safety.kill_switch_enabled ? "Envios pausados" : "Envios ativos"}
        </span>
      </div>
      <div className="automation-controls">
        {mode !== null && (
          <label>Modo de candidatura
            <select value={mode} disabled={modePending} onChange={(event) => onChangeMode(event.target.value)}>
              <option value="manual">Revisão manual — você aprova cada envio</option>
              <option value="automatico">Automático — envia até o teto diário</option>
            </select>
          </label>
        )}
        <form onSubmit={onSaveDailyLimit}>
          <label>Teto diário de envios
            <span className="inline-control">
              <input type="number" min="0" value={dailyLimit} onChange={(event) => onDailyLimit(event.target.value)} />
              <button className="secondary" disabled={limitInvalid}>Salvar</button>
            </span>
          </label>
        {limitInvalid && <span className="field-error">Informe um número inteiro igual ou maior que zero.</span>}
        </form>
      </div>
      <div className="automation-pause">
        <div>
          <strong>{safety.kill_switch_enabled ? "Retomar os envios" : "Precisa interromper os envios?"}</strong>
          <p>{safety.kill_switch_enabled ? "O Scout volta a respeitar o modo e o teto definidos acima." : "Pausar não interrompe a descoberta de novas oportunidades."}</p>
        </div>
        <button className={safety.kill_switch_enabled ? "secondary" : "ghost danger"} onClick={onToggleKillSwitch}>
          {safety.kill_switch_enabled ? "Retomar automação" : "Pausar automação"}
        </button>
      </div>
    </section>
  );
}

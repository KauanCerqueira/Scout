export function SalaryRangeSlider({ valueMin, valueMax, suggestedMin, suggestedMax, onChange }: {
  valueMin: number;
  valueMax: number;
  suggestedMin?: number | null;
  suggestedMax?: number | null;
  onChange: (next: { min: number; max: number }) => void;
}) {
  const hasSuggestion = typeof suggestedMin === "number" && typeof suggestedMax === "number";
  const anchor = hasSuggestion ? Math.max(suggestedMax!, valueMax) : Math.max(valueMax, 5000);
  const bounds = Math.max(Math.ceil((anchor * 1.5) / 1000) * 1000, 5000);
  const step = 100;

  const pct = (value: number) => Math.min(100, Math.max(0, (value / bounds) * 100));

  function handleMin(next: number) {
    onChange({ min: Math.min(next, valueMax - step), max: valueMax });
  }
  function handleMax(next: number) {
    onChange({ min: valueMin, max: Math.max(next, valueMin + step) });
  }

  return (
    <div className="salary-slider">
      <div className="salary-slider-track">
        {hasSuggestion && (
          <div
            className="salary-slider-band"
            style={{ left: `${pct(suggestedMin!)}%`, width: `${pct(suggestedMax!) - pct(suggestedMin!)}%` }}
            title={`Faixa recomendada: R$ ${suggestedMin!.toLocaleString("pt-BR")} – R$ ${suggestedMax!.toLocaleString("pt-BR")}`}
          />
        )}
        <div className="salary-slider-selected" style={{ left: `${pct(valueMin)}%`, width: `${pct(valueMax) - pct(valueMin)}%` }} />
        <input
          type="range" className="salary-slider-input min" min={0} max={bounds} step={step} value={valueMin}
          onChange={(event) => handleMin(Number(event.target.value))}
          aria-label="Salário mínimo"
        />
        <input
          type="range" className="salary-slider-input max" min={0} max={bounds} step={step} value={valueMax}
          onChange={(event) => handleMax(Number(event.target.value))}
          aria-label="Salário máximo"
        />
      </div>
      {hasSuggestion && (
        <p className="salary-slider-legend">
          <span className="legend-swatch band" /> Recomendado pela IA: R$ {suggestedMin!.toLocaleString("pt-BR")} – R$ {suggestedMax!.toLocaleString("pt-BR")}
          <span className="legend-swatch selected" /> Sua faixa
        </p>
      )}
    </div>
  );
}

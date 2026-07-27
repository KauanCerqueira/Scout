import { KeyboardEvent, useId, useState } from "react";
import { split } from "../lib/format";

export function TagInput({ value, onChange, placeholder, suggestions, invalid, id }: {
  value: string;
  onChange: (next: string) => void;
  placeholder?: string;
  suggestions?: string[];
  invalid?: boolean;
  id?: string;
}) {
  const [draft, setDraft] = useState("");
  const autoId = useId();
  const inputId = id ?? autoId;
  const tags = split(value);

  function commit(raw: string) {
    const additions = split(raw);
    if (additions.length === 0) return;
    const next = Array.from(new Set([...tags, ...additions]));
    onChange(next.join(", "));
    setDraft("");
  }

  function removeAt(index: number) {
    const next = tags.filter((_, i) => i !== index);
    onChange(next.join(", "));
  }

  function handleKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key === "Enter" || event.key === ",") {
      event.preventDefault();
      commit(draft);
    } else if (event.key === "Backspace" && draft === "" && tags.length > 0) {
      removeAt(tags.length - 1);
    }
  }

  const normalizedTags = new Set(tags.map((tag) => tag.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLocaleLowerCase("pt-BR")));
  const availableSuggestions = (suggestions ?? []).filter(
    (suggestion) => !normalizedTags.has(suggestion.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLocaleLowerCase("pt-BR")),
  );

  return (
    <div>
      <div className={`tag-input${invalid ? " input-error" : ""}`} onClick={(event) => {
        if (event.target === event.currentTarget) (event.currentTarget.querySelector("input") as HTMLInputElement | null)?.focus();
      }}>
        {tags.map((tag, index) => (
          <span className="tag-chip" key={`${tag}-${index}`}>
            {tag}
            <button type="button" className="tag-chip-remove" onClick={() => removeAt(index)} aria-label={`Remover ${tag}`}>×</button>
          </span>
        ))}
        <input
          id={inputId}
          className="tag-input-field"
          value={draft}
          placeholder={tags.length === 0 ? placeholder : undefined}
          onChange={(event) => setDraft(event.target.value)}
          onKeyDown={handleKeyDown}
          onBlur={() => commit(draft)}
        />
      </div>
      {availableSuggestions.length > 0 && (
        <div className="tag-suggestions">
          {availableSuggestions.map((suggestion) => (
            <button type="button" key={suggestion} className="tag-suggestion" onClick={() => commit(suggestion)}>+ {suggestion}</button>
          ))}
        </div>
      )}
    </div>
  );
}

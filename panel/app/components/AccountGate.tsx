import { FormEvent } from "react";

export function AccountGate({
  name,
  email,
  password,
  onName,
  onEmail,
  onPassword,
  onSubmit,
  mode,
  onMode,
  pending,
}: {
  name: string;
  email: string;
  password: string;
  onName: (value: string) => void;
  onEmail: (value: string) => void;
  onPassword: (value: string) => void;
  onSubmit: (event: FormEvent) => void;
  mode: "register" | "login";
  onMode: (mode: "register" | "login") => void;
  pending: boolean;
}) {
  return (
    <section className="account-gate" aria-label="Liberar analise">
      <article className="account-gate-panel">
        <div className="account-gate-copy">
          <span className="marketing-kicker">{mode === "register" ? "Seu Scout começa aqui" : "Boas-vindas de volta"}</span>
          <h1>{mode === "register" ? "Crie sua conta individual para salvar sua busca." : "Entre para continuar de onde parou."}</h1>
          <p>
            Cada conta representa uma pessoa e possui um único perfil profissional, com dados,
            oportunidades e assinatura isolados.
          </p>
          <ul className="account-gate-points">
            <li>Seu perfil nunca fica visível para outro usuário.</li>
            <li>Você recebe as primeiras oportunidades antes de decidir assinar.</li>
            <li>Sem plano gratuito permanente ou cobrança surpresa.</li>
          </ul>
        </div>

        <form className="account-gate-form" onSubmit={onSubmit}>
          {mode === "register" && (
            <label>
              Nome
              <input required value={name} onChange={(event) => onName(event.target.value)} placeholder="Como você quer ser identificado" />
            </label>
          )}
          <label>
            Email
            <input required type="email" value={email} onChange={(event) => onEmail(event.target.value)} placeholder="voce@exemplo.com" />
          </label>
          <label>
            Senha
            <input required type="password" minLength={8} value={password} onChange={(event) => onPassword(event.target.value)} placeholder={mode === "register" ? "Crie uma senha segura" : "Sua senha"} />
          </label>
          <button disabled={pending}>{pending ? "Aguarde…" : mode === "register" ? "Criar minha conta" : "Entrar no Scout"}</button>
          <button type="button" className="text-button" onClick={() => onMode(mode === "register" ? "login" : "register")}>
            {mode === "register" ? "Já tenho uma conta" : "Quero criar uma conta"}
          </button>
        </form>
      </article>
    </section>
  );
}

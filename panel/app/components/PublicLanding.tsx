import { FormEvent } from "react";

export function PublicLanding({
  resumeFile,
  onResumeFile,
  uploading,
  onSendResume,
  hasProfiles,
  onOpenWorkspace,
}: {
  resumeFile: File | null;
  onResumeFile: (file: File | null) => void;
  uploading: boolean;
  onSendResume: (event: FormEvent) => void;
  hasProfiles: boolean;
  onOpenWorkspace: () => void;
}) {
  return (
    <div className="marketing-page">
      <section className="marketing-hero">
        <div className="marketing-hero-copy">
          <span className="marketing-kicker">Scout</span>
          <h1>Descubra quais vagas realmente fazem sentido para voce antes de perder tempo se candidatando.</h1>
          <p className="marketing-lead">
            Envie seu curriculo, entenda seu perfil, veja o fit de uma vaga real e gere materiais
            melhores sem inventar experiencia.
          </p>
          <div className="marketing-actions">
            <a className="marketing-primary" href="#testar-curriculo">Testar com curriculo</a>
            <a className="marketing-secondary" href="#como-funciona">Ver como funciona</a>
          </div>
          <p className="marketing-meta">
            Para quem esta procurando emprego e quer mais clareza sobre fit, faixa salarial e
            qualidade da candidatura.
          </p>
        </div>

        <div className="marketing-preview" aria-label="Previa do resultado do Scout">
          <div className="preview-stack">
            <article className="preview-card preview-card-muted">
              <span className="preview-tag">Outra vaga</span>
              <strong>Analista administrativo pleno</strong>
              <p>Fit medio · salario em revisao</p>
            </article>

            <article className="preview-card preview-card-main">
              <div className="preview-header">
                <span className="preview-tag preview-tag-strong">Vaga em foco</span>
                <span className="preview-score">84/100 · forte match</span>
              </div>
              <strong>Assistente juridico · contencioso civel</strong>
              <p className="preview-salary">Faixa inicial: R$ 3.800 a R$ 5.200</p>
              <div className="preview-columns">
                <div>
                  <span className="label">Oportunidades</span>
                  <ul>
                    <li>Experiencia compativel com rotina juridica</li>
                    <li>Boa aderencia aos requisitos centrais da vaga</li>
                  </ul>
                </div>
                <div>
                  <span className="label">Ponto de atencao</span>
                  <ul>
                    <li>Vale reforcar experiencia com peticoes e prazos</li>
                  </ul>
                </div>
              </div>
            </article>

            <article className="preview-card preview-card-muted">
              <span className="preview-tag">Outra vaga</span>
              <strong>Assistente comercial remoto</strong>
              <p>Baixo fit · gaps relevantes</p>
            </article>
          </div>
        </div>
      </section>

      <section className="marketing-section" id="como-funciona">
        <div className="marketing-section-head">
          <span className="marketing-kicker">Como funciona</span>
          <h2>Veja valor rapido, sem onboarding longo.</h2>
        </div>
        <div className="steps-grid">
          <article className="step-card">
            <span className="step-index">1</span>
            <h3>Envie seu curriculo</h3>
            <p>O Scout le seu curriculo para entender seu perfil e o que faz sentido para voce.</p>
          </article>
          <article className="step-card">
            <span className="step-index">2</span>
            <h3>Veja seu perfil e o fit da vaga</h3>
            <p>Voce entende melhor em quais vagas vale a pena investir tempo e qual faixa faz sentido considerar.</p>
          </article>
          <article className="step-card">
            <span className="step-index">3</span>
            <h3>Gere materiais melhores</h3>
            <p>Quando a vaga combina com voce, o Scout ajuda a montar uma candidatura melhor sem inventar experiencia.</p>
          </article>
        </div>
      </section>

      <section className="marketing-section">
        <div className="marketing-two-up">
          <article className="marketing-proof">
            <span className="marketing-kicker">O que voce ve</span>
            <h2>Uma resposta pratica antes de mais uma candidatura no escuro.</h2>
            <p>
              Em vez de sair se candidatando sem criterio, voce ve o fit da vaga, entende os
              pontos fortes do seu perfil e enxerga o que melhorar antes de enviar sua candidatura.
            </p>
          </article>

          <article className="marketing-pains">
            <span className="marketing-kicker">Dores reais</span>
            <h2>As duvidas que mais travam quem esta procurando emprego.</h2>
            <ul className="pain-list">
              <li>Voce nao sabe quanto pode pedir ou aceitar por vaga.</li>
              <li>Voce nao sabe se o curriculo esta ajudando ou atrapalhando.</li>
              <li>Voce nao sabe em quais vagas realmente vale a pena se candidatar.</li>
            </ul>
          </article>
        </div>
      </section>

      <section className="marketing-section">
        <div className="guardrails-grid">
          <article className="guardrail-card">
            <span className="marketing-kicker">Honestidade primeiro</span>
            <h2>Candidaturas melhores, sem inventar experiencia.</h2>
            <p>
              O Scout nao foi feito para inflar curriculo nem empurrar candidatura ruim. Ele ajuda
              voce a tomar decisoes melhores sobre onde vale a pena se candidatar e como se
              apresentar com honestidade.
            </p>
            <ul className="guardrail-list">
              <li>Nao inventa experiencia, competencia ou historico.</li>
              <li>Mostra quando a vaga nao faz sentido para o seu perfil.</li>
              <li>Sinaliza riscos e gaps antes de incentivar a candidatura.</li>
            </ul>
          </article>

          <article className="guardrail-card">
            <span className="marketing-kicker">Seguranca e controle</span>
            <h2>Clareza antes de automacao.</h2>
            <p>
              O Scout prioriza clareza e controle. Voce entende o que esta sendo avaliado, quando
              vale seguir e quando vale parar.
            </p>
            <ul className="guardrail-list">
              <li>Revisao humana nas etapas sensiveis.</li>
              <li>Sem transformar o produto em bot de candidatura em massa.</li>
              <li>Ativacao orientada a valor, nao a volume vazio.</li>
            </ul>
          </article>
        </div>
      </section>

      <section className="marketing-section">
        <div className="pricing-grid">
          <article className="pricing-card pricing-card-accent">
            <span className="marketing-kicker">Teste inicial</span>
            <h2>Comece testando o valor na pratica.</h2>
            <p>
              Envie seu curriculo, veja o fit de uma vaga real e gere sua primeira versao de
              material antes de decidir continuar.
            </p>
            <a className="marketing-primary" href="#testar-curriculo">Testar com curriculo</a>
          </article>

          <article className="pricing-card">
            <span className="marketing-kicker">Plano mensal</span>
            <h2>Continue quando fizer sentido para voce.</h2>
            <p>
              Depois do teste inicial, voce pode seguir com o fluxo completo de analise e geracao
              de materiais no Scout.
            </p>
            <p className="pricing-note">Pricing simples, sem freemium aberto e sem arquitetura de plano complicada cedo demais.</p>
          </article>
        </div>
      </section>

      <section className="marketing-section marketing-upload" id="testar-curriculo">
        <div className="marketing-upload-head">
          <span className="marketing-kicker">Comece aqui</span>
          <h2>Envie seu curriculo para iniciar sua primeira analise.</h2>
          <p>
            O Scout usa seu curriculo para entender seu perfil, avaliar o fit de uma vaga real e
            gerar materiais melhores sem inventar experiencia.
          </p>
        </div>
        <form onSubmit={onSendResume} className="marketing-upload-card">
          <label className="upload-label">
            Arquivo do curriculo (PDF ou DOCX)
            <span className="file-picker file-picker-inline">
              <input
                required
                type="file"
                accept=".pdf,.docx"
                aria-label="Arquivo do curriculo (PDF ou DOCX)"
                onChange={(event) => onResumeFile(event.target.files?.[0] ?? null)}
              />
              <span className="file-picker-button">Escolher arquivo</span>
              <span className="file-picker-name">{resumeFile ? resumeFile.name : "Nenhum arquivo selecionado"}</span>
            </span>
          </label>
          <p className="hint">Voce cria sua conta no proximo passo, quando sua analise estiver em andamento.</p>
          <button disabled={uploading} className="marketing-submit">
            {uploading && <span className="spinner" />}
            {uploading ? "Preparando sua analise..." : "Continuar"}
          </button>
        </form>
      </section>

      <section className="marketing-section">
        <div className="faq-grid">
          <div className="marketing-section-head">
            <span className="marketing-kicker">Duvidas frequentes</span>
            <h2>O que as pessoas mais precisam saber antes de testar.</h2>
          </div>
          <div className="faq-list">
            <details open>
              <summary>O Scout inventa experiencia ou altera meu curriculo?</summary>
              <p>Nao. O Scout foi desenhado para melhorar a candidatura sem fabricar experiencia ou inflar competencias que voce nao tem.</p>
            </details>
            <details>
              <summary>Como o Scout decide se uma vaga faz sentido para mim?</summary>
              <p>Ele usa as informacoes do seu curriculo para entender seu perfil e compara isso com os requisitos da vaga, destacando oportunidades, riscos e pontos de atencao.</p>
            </details>
            <details>
              <summary>O Scout envia candidatura automaticamente?</summary>
              <p>A experiencia inicial foca primeiro em clareza, fit e material. O produto nao se posiciona como bot generico de candidatura em massa.</p>
            </details>
            <details>
              <summary>O que esta incluido no teste inicial?</summary>
              <p>O teste inicial libera uma experiencia real de valor: entendimento do perfil, fit de uma vaga real e primeira geracao de material.</p>
            </details>
            <details>
              <summary>Quanto custa depois do teste?</summary>
              <p>Depois do teste inicial, voce pode continuar no Plano mensal, exibido de forma simples e sem complexidade desnecessaria.</p>
            </details>
          </div>
        </div>
      </section>

      {hasProfiles && (
        <section className="marketing-section marketing-return">
          <article className="marketing-return-card">
            <div>
              <span className="marketing-kicker">Ja existe trabalho em andamento</span>
              <h2>Abra o painel atual para continuar de onde parou.</h2>
            </div>
            <button type="button" className="secondary" onClick={onOpenWorkspace}>Abrir painel</button>
          </article>
        </section>
      )}
    </div>
  );
}

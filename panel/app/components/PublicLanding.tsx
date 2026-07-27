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
          <h1>Encontre as vagas que realmente combinam com você.</h1>
          <p className="marketing-lead">
            O Scout busca oportunidades em diferentes fontes, compara cada vaga com seu perfil
            e mostra onde vale a pena investir seu tempo.
          </p>
          <div className="marketing-actions">
            <a className="marketing-primary" href="#testar-curriculo">Criar meu perfil de busca</a>
            <a className="marketing-secondary" href="#como-funciona">Ver como funciona</a>
          </div>
          <p className="marketing-meta">
            Você continua no controle: nenhuma candidatura é enviada só porque uma vaga foi encontrada.
          </p>
        </div>

        <div className="marketing-preview" aria-label="Previa do resultado do Scout">
          <div className="preview-stack">
            <article className="preview-card preview-card-muted">
              <span className="preview-tag">Encontrada hoje</span>
              <strong>Analista administrativo pleno</strong>
              <p>Bom potencial · modelo híbrido</p>
            </article>

            <article className="preview-card preview-card-main">
              <div className="preview-header">
                <span className="preview-tag preview-tag-strong">Recomendada para você</span>
                <span className="preview-score">84/100</span>
              </div>
              <strong>Assistente jurídico · contencioso cível</strong>
              <p className="preview-salary">Empresa Aurora · R$ 3.800 a R$ 5.200</p>
              <div className="preview-columns">
                <div>
                  <span className="label">Por que vale olhar</span>
                  <ul>
                    <li>Experiência compatível com a rotina jurídica</li>
                    <li>4 requisitos centrais atendidos</li>
                  </ul>
                </div>
                <div>
                  <span className="label">Antes de seguir</span>
                  <ul>
                    <li>Revise sua experiência com petições e prazos</li>
                  </ul>
                </div>
              </div>
            </article>

            <article className="preview-card preview-card-muted">
              <span className="preview-tag">Encontrada ontem</span>
              <strong>Assistente comercial remoto</strong>
              <p>Baixa compatibilidade · gaps relevantes</p>
            </article>
          </div>
        </div>
      </section>

      <section className="marketing-section" id="como-funciona">
        <div className="marketing-section-head">
          <span className="marketing-kicker">Como funciona</span>
          <h2>Da busca à candidatura, sem perder o controle.</h2>
        </div>
        <div className="steps-grid">
          <article className="step-card">
            <span className="step-index">1</span>
            <h3>Defina o que você procura</h3>
            <p>Envie seu currículo e confirme cargos, localidades, modelos de trabalho e faixa salarial.</p>
          </article>
          <article className="step-card">
            <span className="step-index">2</span>
            <h3>Deixe o Scout procurar</h3>
            <p>Inicie uma busca quando quiser. O Scout consulta as fontes e organiza as melhores oportunidades.</p>
          </article>
          <article className="step-card">
            <span className="step-index">3</span>
            <h3>Decida com contexto</h3>
            <p>Entenda os pontos fortes, revise os riscos e prepare uma candidatura específica apenas quando valer a pena.</p>
          </article>
        </div>
      </section>

      <section className="marketing-section">
        <div className="marketing-two-up">
          <article className="marketing-proof">
            <span className="marketing-kicker">O que você recebe</span>
            <h2>Uma lista priorizada, não mais um mural infinito de vagas.</h2>
            <p>
              Cada oportunidade chega com empresa, faixa salarial quando disponível, compatibilidade,
              motivos para considerar e pontos que merecem revisão.
            </p>
          </article>

          <article className="marketing-pains">
            <span className="marketing-kicker">Menos trabalho vazio</span>
            <h2>O Scout reduz as decisões repetitivas da busca por emprego.</h2>
            <ul className="pain-list">
              <li>Você não precisa abrir dezenas de abas para comparar oportunidades.</li>
              <li>Você entende rapidamente por que uma vaga foi recomendada.</li>
              <li>Você acompanha o próximo passo de cada candidatura em um só lugar.</li>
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
          <h2>Crie seu perfil e encontre suas primeiras oportunidades.</h2>
          <p>
            O Scout usa seu currículo para iniciar seu perfil de busca. Você revisa tudo antes da
            primeira rodada e pode alterar suas preferências quando quiser.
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
          <p className="hint">No próximo passo você confirma o que deseja encontrar. Nenhuma candidatura será enviada.</p>
          <button disabled={uploading} className="marketing-submit">
            {uploading && <span className="spinner" />}
            {uploading ? "Preparando seu perfil..." : "Criar meu perfil de busca"}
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
              <p>Você escolhe entre revisão manual e modo automático, define um teto diário e pode pausar todos os envios a qualquer momento. Encontrar uma vaga nunca dispara uma candidatura por si só.</p>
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

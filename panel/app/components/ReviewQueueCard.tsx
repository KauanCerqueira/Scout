import type { Review } from "../lib/types";
import { reviewReasonLabel } from "../lib/format";

export function ReviewQueueCard({ reviews, onDecide }: {
  reviews: Review[];
  onDecide: (review: Review, approved: boolean) => void;
}) {
  return (
    <article className="card">
      <span className="title">Fila manual</span>
      <p className="hint">Aprovar libera o item para a próxima etapa (geração de material ou envio, conforme o modo do perfil). Rejeitar descarta.</p>
      {reviews.length ? (
        <div className="review-list">
          {reviews.map((review) => (
            <div className="review-item" key={review.id}>
              <div className="review-content">
                <p>{reviewReasonLabel(review.reason)}</p>
                <span className="review-meta">{new Date(review.created_at).toLocaleString("pt-BR")}</span>
                <span className={`pill ${review.status === "pendente" ? "pill-attention" : "pill-neutral"}`}>{review.status}</span>
              </div>
              {review.status === "pendente" && (
                <div className="actions">
                  <button className="secondary" onClick={() => onDecide(review, true)}>Aprovar</button>
                  <button className="danger" onClick={() => onDecide(review, false)}>Rejeitar</button>
                </div>
              )}
            </div>
          ))}
        </div>
      ) : <p className="hint">Fila vazia — nada precisa da sua decisão agora.</p>}
    </article>
  );
}

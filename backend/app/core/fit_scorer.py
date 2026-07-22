from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from .models import ApplicationMode, Job, ProfileStatus, ProfileVersion


def _normal(value: str) -> str:
    return " ".join(
        re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()).split()
    )


@dataclass(frozen=True)
class FitResult:
    score: int | None
    decision: str
    reason: str | None
    breakdown: dict[str, object]


def score_job(profile_status: ProfileStatus, version: ProfileVersion, mode: ApplicationMode, threshold: int, job: Job) -> FitResult:
    """Pure, conservative scorer. A confirmed gap always short-circuits scoring."""
    text = _normal(f"{job.title} {job.description or ''}")
    matched_gaps = [gap for gap in version.known_gaps if _normal(gap) and _normal(gap) in text]
    if matched_gaps:
        return FitResult(None, "revisao_manual", "gap_fabricacao", {"matched_gaps": matched_gaps})
    if profile_status != ProfileStatus.ACTIVE or version.confirmed_at is None:
        return FitResult(None, "revisao_manual", "perfil_nao_ativo", {})
    confirmed = _normal(" ".join([version.label, version.profession, *version.target_roles, *version.work_models, str(version.attributes)]))
    tokens = [token for token in re.findall(r"[a-z0-9]{4,}", _normal(job.description or job.title)) if token not in {"vaga", "para", "com", "uma", "this"}]
    relevant = sorted(set(tokens))[:20]
    matched = [token for token in relevant if token in confirmed]
    base = 70 if not relevant else round(100 * len(matched) / len(relevant))
    penalty = 0
    if job.salary_max_brl is not None and version.salary_min_brl is not None and job.salary_max_brl < version.salary_min_brl:
        penalty += 15
    if job.work_model and version.work_models and _normal(job.work_model) not in {_normal(item) for item in version.work_models}:
        penalty += 15
    score = max(0, min(100, base - penalty))
    decision = "automatico" if mode == ApplicationMode.AUTOMATIC and score >= threshold else "revisao_manual"
    return FitResult(score, decision, None, {"matched_terms": matched, "considered_terms": relevant, "penalty": penalty})

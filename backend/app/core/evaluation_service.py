from __future__ import annotations

import hashlib
import os
from io import BytesIO
from pathlib import Path

from docx import Document
from fastapi import HTTPException, status
from sqlmodel import Session, select

from .fit_scorer import score_job
from .models import (
    AuditLog,
    Evaluation,
    GeneratedResume,
    Job,
    ManualReviewItem,
    ManualReviewReason,
    ProfileSettings,
    ProfileVersion,
    ScreeningAnswerDraft,
    new_id,
)
from .schemas import EvaluationCreate, MaterialCreate
from .services import get_current_version_or_404, get_profile_or_404

DOCX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _job_hash(job: Job) -> str:
    value = "\n".join([job.source, job.url, job.title, job.company or "", job.location or "", job.work_model or "", job.description or "", str(job.salary_min_brl or ""), str(job.salary_max_brl or "")])
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def evaluate_job(session: Session, profile_id: str, data: EvaluationCreate) -> Evaluation:
    session.rollback()
    if session.get_bind().dialect.name == "sqlite":
        session.connection().exec_driver_sql("BEGIN IMMEDIATE")
    profile = get_profile_or_404(session, profile_id)
    version = get_current_version_or_404(session, profile)
    settings = session.get(ProfileSettings, profile_id)
    if settings is None:
        raise HTTPException(status_code=500, detail="Configuração do perfil ausente")
    job = session.exec(select(Job).where(Job.source == data.job.source, Job.url == data.job.url)).first()
    if job is None:
        job = Job(**data.job.model_dump())
    else:
        for field, value in data.job.model_dump().items():
            setattr(job, field, value)
    job.content_hash = _job_hash(job)
    session.add(job)
    session.flush()
    existing = session.exec(
        select(Evaluation).where(
            Evaluation.profile_id == profile_id,
            Evaluation.profile_version_id == version.id,
            Evaluation.job_id == job.id,
            Evaluation.scorer_version == "1",
            Evaluation.job_content_hash == job.content_hash,
        )
    ).first()
    if existing is not None:
        session.add(job)
        session.commit()
        session.refresh(existing)
        return existing
    result = score_job(profile.status, version, settings.application_mode, settings.score_threshold, job)
    evaluation = Evaluation(profile_id=profile_id, profile_version_id=version.id, job_id=job.id, score=result.score, decision=result.decision, reason=result.reason, breakdown=result.breakdown, job_content_hash=job.content_hash)
    session.add_all([job, evaluation])
    if result.decision == "revisao_manual":
        reason = ManualReviewReason.GAP_FABRICATION if result.reason == "gap_fabricacao" else ManualReviewReason.LOW_SCORE_RELEVANT
        session.add(ManualReviewItem(profile_id=profile_id, job_id=job.id, reason=reason, idempotency_key=f"evaluation:{evaluation.id}", details={"evaluation_id": evaluation.id, "score": result.score, "reason": result.reason}))
    session.add(AuditLog(profile_id=profile_id, profile_version_id=version.id, job_id=job.id, event_type="vaga_avaliada", payload={"evaluation_id": evaluation.id, "score": result.score, "decision": result.decision, "reason": result.reason, "scorer_version": "1"}))
    session.commit()
    session.refresh(evaluation)
    return evaluation


def _confirmed_lines(attributes: dict) -> list[str]:
    lines: list[str] = []
    for key, value in attributes.items():
        if isinstance(value, str) and value.strip():
            lines.append(f"{key}: {value.strip()}")
        elif isinstance(value, list):
            clean = [str(item).strip() for item in value if str(item).strip()]
            if clean:
                lines.append(f"{key}: {', '.join(clean)}")
    return lines


def build_resume_bytes(version: ProfileVersion, job: Job) -> bytes:
    document = Document()
    document.core_properties.title = f"Currículo - {version.label}"
    document.add_heading(version.label, level=1)
    document.add_paragraph(version.profession)
    if version.target_roles:
        document.add_heading("Objetivo", level=2)
        document.add_paragraph(", ".join(version.target_roles))
    document.add_heading("Experiência e qualificações confirmadas", level=2)
    lines = _confirmed_lines(version.attributes)
    job_terms = {term for term in (job.description or job.title).casefold().split() if len(term) >= 4}
    lines.sort(key=lambda line: sum(term in line.casefold() for term in job_terms), reverse=True)
    if lines:
        for line in lines:
            document.add_paragraph(line, style="List Bullet")
    else:
        document.add_paragraph("Detalhes disponÃ­veis mediante revisÃ£o do perfil.")
    stream = BytesIO()
    document.save(stream)
    return stream.getvalue()


def _answer(version: ProfileVersion, question: str) -> str:
    normalized = question.casefold()
    if "salÃ¡rio" in normalized or "pretens" in normalized:
        if version.salary_min_brl is None or version.salary_max_brl is None:
            return "Prefiro confirmar a pretensÃ£o salarial durante a revisÃ£o da candidatura."
        return f"Minha pretensÃ£o salarial estÃ¡ entre R$ {version.salary_min_brl:,.0f} e R$ {version.salary_max_brl:,.0f}, conforme o escopo da oportunidade."
    availability = version.attributes.get("disponibilidade")
    if ("dispon" in normalized or "inÃ­cio" in normalized) and isinstance(availability, str) and availability.strip():
        return f"Minha disponibilidade confirmada Ã©: {availability.strip()}."
    return "Esta resposta precisa de revisÃ£o manual porque o perfil confirmado nÃ£o contÃ©m informaÃ§Ã£o suficiente."


def generate_materials(session: Session, profile_id: str, evaluation_id: str, data: MaterialCreate) -> tuple[GeneratedResume, list[ScreeningAnswerDraft]]:
    evaluation = session.get(Evaluation, evaluation_id)
    if evaluation is None or evaluation.profile_id != profile_id:
        raise HTTPException(status_code=404, detail="AvaliaÃ§Ã£o nÃ£o encontrada")
    if evaluation.reason == "gap_fabricacao" or evaluation.score is None:
        raise HTTPException(status_code=409, detail="Material automÃ¡tico bloqueado por safety")
    version = session.get(ProfileVersion, evaluation.profile_version_id)
    if version is None or version.confirmed_at is None:
        raise HTTPException(status_code=409, detail="VersÃ£o de perfil nÃ£o confirmada")
    job = session.get(Job, evaluation.job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Vaga nÃ£o encontrada")
    if evaluation.job_content_hash != _job_hash(job):
        raise HTTPException(status_code=409, detail="A vaga mudou desde a avaliação; avalie novamente antes de gerar materiais")
    content = build_resume_bytes(version, job)
    digest = hashlib.sha256(content).hexdigest()
    storage_root = Path(os.getenv("SCOUT_STORAGE_DIR", ".scout-storage")).resolve()
    storage_root.mkdir(parents=True, exist_ok=True)
    storage_key = f"{new_id()}.docx"
    target = (storage_root / storage_key).resolve()
    if storage_root not in target.parents:
        raise HTTPException(status_code=500, detail="Caminho de armazenamento invÃ¡lido")
    target.write_bytes(content)
    resume = GeneratedResume(evaluation_id=evaluation.id, profile_id=profile_id, profile_version_id=version.id, job_id=evaluation.job_id, storage_key=storage_key, sha256=digest, byte_size=len(content))
    answers = []
    for question in data.screening_questions:
        answer = _answer(version, question)
        answers.append(ScreeningAnswerDraft(evaluation_id=evaluation.id, profile_id=profile_id, profile_version_id=version.id, job_id=evaluation.job_id, question=question, answer=answer, answer_hash=hashlib.sha256(answer.encode("utf-8")).hexdigest()))
    session.add(resume)
    session.add_all(answers)
    session.add(AuditLog(profile_id=profile_id, profile_version_id=version.id, job_id=evaluation.job_id, event_type="materiais_gerados", payload={"evaluation_id": evaluation.id, "resume_id": resume.id, "sha256": resume.sha256, "answer_ids": [item.id for item in answers]}))
    session.commit()
    session.refresh(resume)
    return resume, answers


def get_resume_for_profile(session: Session, profile_id: str, resume_id: str) -> tuple[GeneratedResume, Path]:
    resume = session.get(GeneratedResume, resume_id)
    if resume is None or resume.profile_id != profile_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Currículo não encontrado")
    storage_root = Path(os.getenv("SCOUT_STORAGE_DIR", ".scout-storage")).resolve()
    path = (storage_root / resume.storage_key).resolve()
    if storage_root not in path.parents or not path.is_file():
        raise HTTPException(status_code=404, detail="Arquivo de currÃ­culo nÃ£o encontrado")
    if hashlib.sha256(path.read_bytes()).hexdigest() != resume.sha256:
        raise HTTPException(status_code=409, detail="Integridade do currÃ­culo invÃ¡lida")
    return resume, path

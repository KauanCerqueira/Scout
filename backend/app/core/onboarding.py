from __future__ import annotations

from datetime import UTC, datetime
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile
import json

import httpx
from docx import Document
from fastapi import HTTPException, status
from pypdf import PdfReader
from sqlmodel import Session, col, delete, select

from .models import (
    Application,
    ApplicationMode,
    AuditLog,
    Evaluation,
    EvaluationAlias,
    GeneratedResume,
    Job,
    ManualReviewItem,
    OnboardingSession,
    OnboardingStage,
    Profile,
    ProfileSettings,
    ProfilePlatformConfig,
    ProfileStatus,
    ProfileVersion,
    ResumeUpload,
    ScreeningAnswerDraft,
    SubmissionAttempt,
    UsageEvent,
)
from .schemas import (
    OnboardingAnswerUpdate,
    OnboardingConfirm,
    OnboardingSessionCreate,
    SalaryResearchRequest,
)
from .services import get_profile_or_404
from .constants import SUPPORTED_PLATFORMS
from .external_ai import (
    ExternalAIUnavailable,
    estimate_salary_unverified,
    external_salary_research,
    extract_resume_proposal,
    generate_profile_questions,
    suggest_career_paths,
)

MAX_RESUME_BYTES = 8 * 1024 * 1024
ALLOWED_MEDIA_TYPES = {
    "application/pdf": "pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
}


def _read(session: OnboardingSession) -> dict:
    return {
        "id": session.id,
        "profile_id": session.profile_id,
        "stage": session.stage,
        "external_processing_notice_at": session.external_processing_notice_at,
        "extracted_proposal": session.extracted_proposal,
        "questions": session.questions,
        "answers": session.answers,
        "salary_research": session.salary_research,
        "last_error": session.last_error,
    }


def create_session(session: Session, data: OnboardingSessionCreate, user_id: str | None = None) -> dict:
    if user_id is not None:
        existing = session.exec(select(Profile).where(Profile.user_id == user_id)).first()
        if existing is not None:
            raise HTTPException(status_code=409, detail="Sua conta já possui um perfil")
    profile = Profile(user_id=user_id)
    # Placeholder atÃ© o currículo ser extraÃ­do e a pessoa confirmar nome/profissÃ£o reais no fim do wizard.
    version = ProfileVersion(profile_id=profile.id, number=1, label="Rascunho sem currículo", profession="A definir")
    profile.current_version_id = version.id
    session.add_all([profile, version, ProfileSettings(profile_id=profile.id)])
    session.flush()  # garante profile/version persistidos antes do FK de onboarding_sessions
    wizard = OnboardingSession(
        profile_id=profile.id,
        external_processing_notice_at=datetime.now(UTC) if data.external_processing_notice_shown else None,
    )
    session.add(wizard)
    session.commit()
    session.refresh(wizard)
    return _read(wizard)


def get_session_or_404(session: Session, profile_id: str, onboarding_id: str) -> OnboardingSession:
    get_profile_or_404(session, profile_id)
    wizard = session.get(OnboardingSession, onboarding_id)
    if wizard is None or wizard.profile_id != profile_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rascunho de onboarding nÃ£o encontrado")
    return wizard


def list_sessions(session: Session, profile_id: str) -> list[dict]:
    get_profile_or_404(session, profile_id)
    wizards = session.exec(
        select(OnboardingSession)
        .where(OnboardingSession.profile_id == profile_id)
        .order_by(OnboardingSession.updated_at.desc())
    ).all()
    return [_read(wizard) for wizard in wizards]


def _cascade_delete_profile(session: Session, profile: Profile) -> None:
    """Apaga um perfil e tudo que referencia profile_id, em cascata e na ordem dos FKs.

    Compartilhada entre descartar rascunho e apagar perfil (ativo ou rascunho) — a
    ordem de remoção é a mesma nos dois casos, só a validação de quando é permitido
    chamar isso muda entre os dois usos.
    """
    profile_id = profile.id
    onboarding_ids = [row.id for row in session.exec(select(OnboardingSession).where(OnboardingSession.profile_id == profile_id)).all()]
    evaluation_ids = [row.id for row in session.exec(select(Evaluation).where(Evaluation.profile_id == profile_id)).all()]
    application_ids = [row.id for row in session.exec(select(Application).where(Application.profile_id == profile_id)).all()]
    if application_ids:
        session.exec(delete(SubmissionAttempt).where(col(SubmissionAttempt.application_id).in_(application_ids)))
    session.exec(delete(Application).where(Application.profile_id == profile_id))
    if evaluation_ids:
        session.exec(delete(EvaluationAlias).where(col(EvaluationAlias.evaluation_id).in_(evaluation_ids)))
        session.exec(delete(ScreeningAnswerDraft).where(col(ScreeningAnswerDraft.evaluation_id).in_(evaluation_ids)))
        session.exec(delete(GeneratedResume).where(col(GeneratedResume.evaluation_id).in_(evaluation_ids)))
    session.exec(delete(Evaluation).where(Evaluation.profile_id == profile_id))
    session.exec(delete(ManualReviewItem).where(ManualReviewItem.profile_id == profile_id))
    session.exec(delete(AuditLog).where(AuditLog.profile_id == profile_id))
    session.exec(delete(ProfilePlatformConfig).where(ProfilePlatformConfig.profile_id == profile_id))
    if onboarding_ids:
        session.exec(delete(ResumeUpload).where(col(ResumeUpload.session_id).in_(onboarding_ids)))
    session.exec(delete(OnboardingSession).where(OnboardingSession.profile_id == profile_id))
    session.exec(delete(ProfileSettings).where(ProfileSettings.profile_id == profile_id))
    session.exec(delete(UsageEvent).where(UsageEvent.profile_id == profile_id))
    session.exec(delete(ProfileVersion).where(ProfileVersion.profile_id == profile_id))
    session.delete(profile)
    session.commit()


def discard_session(session: Session, profile_id: str, onboarding_id: str) -> None:
    """Descarta um rascunho de onboarding e apaga o perfil em preparação inteiro.

    O perfil criado pelo onboarding é um placeholder até a confirmação; por isso
    descartar o rascunho remove todas as linhas ligadas a ele. Perfis ativos nunca
    passam por aqui — ver `delete_profile` para apagar um perfil já confirmado.
    """
    wizard = get_session_or_404(session, profile_id, onboarding_id)
    if wizard.stage == OnboardingStage.CONFIRMED:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Este onboarding já foi confirmado e não pode ser descartado")
    profile = get_profile_or_404(session, profile_id)
    if profile.status != ProfileStatus.DRAFT:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Somente perfis em preparação podem ser descartados")
    _cascade_delete_profile(session, profile)


def delete_profile(session: Session, profile_id: str) -> None:
    """Apaga um perfil por completo, ativo ou rascunho, e tudo o que foi feito em nome dele.

    Ação irreversível: histórico de auditoria, candidaturas, avaliações e
    currículos gerados desse perfil somem junto. O painel exige confirmação
    explícita antes de chamar isso.
    """
    profile = get_profile_or_404(session, profile_id)
    _cascade_delete_profile(session, profile)


def extract_resume_text(filename: str, media_type: str, content: bytes) -> str:
    if len(content) == 0 or len(content) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=422, detail="Arquivo vazio ou maior que 8 MB")
    kind = ALLOWED_MEDIA_TYPES.get(media_type)
    if kind is None:
        raise HTTPException(status_code=422, detail="Envie somente currículo PDF ou DOCX")
    try:
        if kind == "pdf":
            if not content.startswith(b"%PDF"):
                raise ValueError("assinatura PDF invÃ¡lida")
            text = "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(content)).pages)
        else:
            if not content.startswith(b"PK"):
                raise ValueError("assinatura DOCX invÃ¡lida")
            text = "\n".join(paragraph.text for paragraph in Document(BytesIO(content)).paragraphs)
    except (BadZipFile, ValueError, OSError) as exc:
        raise HTTPException(status_code=422, detail="Não foi possível ler o currículo enviado") from exc
    text = text.strip()
    if not text:
        raise HTTPException(status_code=422, detail="O currículo nÃ£o possui texto extraÃ­vel")
    return text


def upload_resume(
    session: Session, profile_id: str, onboarding_id: str, filename: str, media_type: str, content: bytes
) -> dict:
    wizard = get_session_or_404(session, profile_id, onboarding_id)
    if wizard.external_processing_notice_at is None:
        raise HTTPException(status_code=409, detail="O aviso de processamento externo precisa ser exibido antes do upload")
    text = extract_resume_text(filename, media_type, content)
    # O arquivo bruto Ã© descartado imediatamente; ficam apenas hash/metadados e proposta revisÃ¡vel.
    session.add(ResumeUpload(session_id=wizard.id, sha256=sha256(content).hexdigest(), media_type=media_type, byte_size=len(content), extracted_characters=len(text)))
    proposal = {"source": "curriculo_local", "requires_human_review": True, "proposed_gaps": [], "extracted_characters": len(text)}
    # Sem perguntas de fallback: cargos-alvo, localidades, modelo de trabalho e gaps jÃ¡
    # tÃªm campo prÃ³prio dedicado mais adiante no wizard â€” perguntar de novo aqui seria
    # duplicado mesmo quando a IA estÃ¡ indisponÃ­vel.
    questions: list[dict] = []
    try:
        extracted = extract_resume_proposal(text)
        extracted["source"] = "curriculo_deepseek"
        extracted["requires_human_review"] = True
        proposal = extracted
        generated = generate_profile_questions(extracted)
        if generated:
            questions = generated
    except (ExternalAIUnavailable, httpx.HTTPError, ValueError, KeyError, json.JSONDecodeError):
        pass
    wizard.extracted_proposal = proposal
    wizard.questions = questions
    wizard.stage = OnboardingStage.QUESTIONS
    wizard.last_error = None
    wizard.updated_at = datetime.now(UTC)
    session.add(wizard)
    session.commit()
    session.refresh(wizard)
    return _read(wizard)


def save_answers(session: Session, profile_id: str, onboarding_id: str, data: OnboardingAnswerUpdate) -> dict:
    wizard = get_session_or_404(session, profile_id, onboarding_id)
    answers = {**wizard.answers, **data.answers}
    proposed = wizard.extracted_proposal.get("proposed_gaps", [])
    proposed_ids = {str(gap.get("id")) for gap in proposed if gap.get("id") is not None}
    confirmed_ids = set(data.confirmed_gap_ids)
    rejected_ids = set(data.rejected_gap_ids)
    if confirmed_ids & rejected_ids or not (confirmed_ids | rejected_ids).issubset(proposed_ids):
        raise HTTPException(status_code=422, detail="Decisoes de gaps invalidas")
    answers["confirmed_gap_ids"] = data.confirmed_gap_ids
    answers["rejected_gap_ids"] = data.rejected_gap_ids
    answers["gaps_confirmation_complete"] = (confirmed_ids | rejected_ids) == proposed_ids
    answers["known_gaps"] = [gap["label"] for gap in proposed if gap.get("id") in confirmed_ids] + data.confirmed_known_gaps
    wizard.answers = answers
    wizard.stage = OnboardingStage.SALARY
    wizard.updated_at = datetime.now(UTC)
    session.add(wizard)
    session.commit()
    session.refresh(wizard)
    return _read(wizard)


def _salary_for_role(session: Session, target_role: str, location: str | None) -> dict:
    jobs = session.exec(
        select(Job).where(Job.salary_min_brl.is_not(None), Job.salary_max_brl.is_not(None), Job.title.contains(target_role))
    ).all()
    evidence = [
        {"origin": "historico_scout", "source": job.source, "url": job.url, "title": job.title, "min_brl": job.salary_min_brl, "max_brl": job.salary_max_brl}
        for job in jobs
    ]
    independent_sources = {item["source"] for item in evidence}
    if len(independent_sources) >= 2:
        minimums = [item["min_brl"] for item in evidence if item["min_brl"] is not None]
        maximums = [item["max_brl"] for item in evidence if item["max_brl"] is not None]
        return {"origin": "historico_scout", "evidence": evidence, "suggested_min_brl": min(minimums), "suggested_max_brl": max(maximums), "manual_salary_required": False}
    try:
        result = external_salary_research(target_role, location)
    except (ExternalAIUnavailable, httpx.HTTPError, ValueError, KeyError, json.JSONDecodeError):
        result = {"origin": "insuficiente", "evidence": evidence, "suggested_min_brl": None, "suggested_max_brl": None, "manual_salary_required": True}
    if not result.get("manual_salary_required"):
        return result
    # Terceira camada: nem histÃ³rico nem busca com fonte sustentaram uma faixa.
    # A IA estima sem busca, mas a resposta vem marcada unverified=True para a
    # interface nunca confundir com um nÃºmero fundamentado em evidÃªncia real.
    try:
        return estimate_salary_unverified(target_role, location)
    except (ExternalAIUnavailable, httpx.HTTPError, ValueError, KeyError, json.JSONDecodeError):
        result["message"] = "EvidÃªncia insuficiente e estimativa da IA indisponÃ­vel. Configure DeepSeek ou informe a faixa manualmente."
        return result


def research_salary(session: Session, profile_id: str, onboarding_id: str, data: SalaryResearchRequest) -> dict:
    wizard = get_session_or_404(session, profile_id, onboarding_id)
    wizard.salary_research = _salary_for_role(session, data.target_role, data.location)
    wizard.stage = OnboardingStage.READY
    wizard.updated_at = datetime.now(UTC)
    session.add(wizard)
    session.commit()
    session.refresh(wizard)
    return _read(wizard)


def _aggregate_possible_gaps(suggestions: list[dict]) -> list[dict]:
    seen: dict[str, dict] = {}
    for suggestion in suggestions:
        for gap in suggestion.get("possible_gaps") or []:
            label = str(gap.get("label", "")).strip()
            if not label or label.casefold() in seen:
                continue
            seen[label.casefold()] = {"label": label, "reason": str(gap.get("reason", "")).strip() or None}
    return [{"id": f"gap-sugerido-{index}", **gap} for index, gap in enumerate(seen.values())]


def suggest_careers(session: Session, profile_id: str, onboarding_id: str) -> dict:
    wizard = get_session_or_404(session, profile_id, onboarding_id)
    proposal = dict(wizard.extracted_proposal)
    if not proposal.get("career_suggestions"):
        try:
            suggestions = suggest_career_paths(proposal)
        except (ExternalAIUnavailable, httpx.HTTPError, ValueError, KeyError, json.JSONDecodeError):
            suggestions = []
        for suggestion in suggestions:
            role = str(suggestion.get("role", "")).strip()
            if role:
                suggestion["salary_research"] = _salary_for_role(session, role, None)
        proposal["career_suggestions"] = suggestions
        if not proposal.get("proposed_gaps"):
            proposal["proposed_gaps"] = _aggregate_possible_gaps(suggestions)
        wizard.extracted_proposal = proposal
        wizard.updated_at = datetime.now(UTC)
        session.add(wizard)
        session.commit()
        session.refresh(wizard)
    return _read(wizard)


def confirm_session(session: Session, profile_id: str, onboarding_id: str, data: OnboardingConfirm) -> dict:
    wizard = get_session_or_404(session, profile_id, onboarding_id)
    if wizard.stage == OnboardingStage.CONFIRMED:
        return _read(wizard)
    if wizard.stage != OnboardingStage.READY:
        raise HTTPException(status_code=409, detail="Conclua a pesquisa salarial ou o fallback manual antes de ativar")
    if not wizard.answers.get("gaps_confirmation_complete"):
        raise HTTPException(status_code=409, detail="Confirme explicitamente os gaps conhecidos antes de ativar o perfil")
    if set(data.confirmed_gap_ids) != set(wizard.answers.get("confirmed_gap_ids", [])):
        raise HTTPException(status_code=409, detail="Os gaps confirmados diferem das respostas salvas")
    profile = get_profile_or_404(session, profile_id)
    current = session.get(ProfileVersion, profile.current_version_id)
    if current is None:
        raise HTTPException(status_code=500, detail="Perfil sem versÃ£o atual")
    proposed = wizard.extracted_proposal.get("proposed_gaps", [])
    proposed_by_id = {gap.get("id"): gap.get("label") for gap in proposed}
    known_gaps = list(dict.fromkeys([proposed_by_id[gap_id] for gap_id in data.confirmed_gap_ids if proposed_by_id.get(gap_id)] + list(wizard.answers.get("known_gaps", []))))
    version = ProfileVersion(profile_id=profile.id, number=current.number + 1, label=data.label, profession=data.profession, target_roles=data.target_roles, locations=data.locations, work_models=data.work_models, known_gaps=known_gaps, salary_min_brl=data.salary_min_brl, salary_max_brl=data.salary_max_brl, attributes=data.attributes, confirmed_at=datetime.now(UTC))
    settings = session.get(ProfileSettings, profile.id)
    if settings is None:
        raise HTTPException(status_code=500, detail="Configuração do perfil ausente")
    settings.application_mode = data.application_mode
    profile.status = ProfileStatus.ACTIVE
    profile.current_version_id = version.id
    profile.updated_at = datetime.now(UTC)
    wizard.stage = OnboardingStage.CONFIRMED
    wizard.updated_at = datetime.now(UTC)
    platform_configs = [
        ProfilePlatformConfig(profile_id=profile.id, platform=platform)
        for platform in SUPPORTED_PLATFORMS
        if session.exec(select(ProfilePlatformConfig).where(ProfilePlatformConfig.profile_id == profile.id, ProfilePlatformConfig.platform == platform)).first() is None
    ]
    session.add_all([version, settings, profile])
    session.flush()  # garante version persistida antes do FK do AuditLog
    session.add_all([wizard, *platform_configs, AuditLog(profile_id=profile.id, profile_version_id=version.id, event_type="onboarding_confirmado", payload={"onboarding_session_id": wizard.id})])
    session.commit()
    session.refresh(wizard)
    return _read(wizard)

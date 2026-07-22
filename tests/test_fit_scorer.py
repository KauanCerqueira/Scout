from datetime import UTC, datetime

from backend.app.core.fit_scorer import score_job
from backend.app.core.models import ApplicationMode, Job, ProfileStatus, ProfileVersion


def _version(**kwargs) -> ProfileVersion:
    return ProfileVersion(profile_id="p", number=1, label="Pessoa", profession="Dev", target_roles=["Desenvolvedor Python"], work_models=["remoto"], salary_min_brl=5000, confirmed_at=datetime.now(UTC), **kwargs)


def test_gap_short_circuits_score() -> None:
    result = score_job(ProfileStatus.ACTIVE, _version(known_gaps=["Kubernetes"]), ApplicationMode.AUTOMATIC, 70, Job(source="x", url="https://x/1", title="Dev", description="Exige Kubernetes"))
    assert result.score is None
    assert result.reason == "gap_fabricacao"
    assert result.decision == "revisao_manual"


def test_salary_absence_is_neutral_and_manual_mode_stays_manual() -> None:
    job = Job(source="x", url="https://x/2", title="Desenvolvedor Python", description="Python remoto")
    automatic = score_job(ProfileStatus.ACTIVE, _version(), ApplicationMode.AUTOMATIC, 70, job)
    manual = score_job(ProfileStatus.ACTIVE, _version(), ApplicationMode.MANUAL, 70, job)
    assert automatic.score == 100
    assert automatic.decision == "automatico"
    assert manual.decision == "revisao_manual"

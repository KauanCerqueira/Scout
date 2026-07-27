from __future__ import annotations

from urllib.parse import urlparse


GENERIC_JOB_TITLES = {
    "buscar vagas",
    "encontre vagas",
    "encontrar vagas",
    "mais vagas",
    "nosso negócio",
    "nossas vagas",
    "oportunidades",
    "pesquisar vagas",
    "todas as vagas",
    "trabalhe conosco",
    "ver vagas",
    "vagas",
}

GENERIC_JOB_PATHS = {
    "/job",
    "/jobs",
    "/vaga",
    "/vagas",
    "/job-search",
    "/pesquisa-vagas",
}


def looks_like_real_job(title: str, url: str) -> bool:
    normalized_title = " ".join(title.casefold().split())
    if normalized_title in GENERIC_JOB_TITLES:
        return False
    path = urlparse(url).path.rstrip("/").casefold()
    if path in GENERIC_JOB_PATHS:
        return False
    return len(normalized_title) >= 4

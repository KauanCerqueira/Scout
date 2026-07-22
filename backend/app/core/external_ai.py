from __future__ import annotations

import json
import re
from urllib.parse import urlparse

import httpx
import keyring


class ExternalAIUnavailable(RuntimeError):
    pass


def _secret(service: str) -> str | None:
    try:
        return keyring.get_password(service, "api_key")
    except keyring.errors.KeyringError:
        return None


def _deepseek_json(system: str, user: str) -> dict:
    api_key = _secret("scout_deepseek")
    if not api_key:
        raise ExternalAIUnavailable("DeepSeek nÃ£o configurado")
    response = httpx.post(
        "https://api.deepseek.com/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"model": "deepseek-chat", "response_format": {"type": "json_object"}, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "temperature": 0},
        timeout=45,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    parsed = json.loads(content)
    if not isinstance(parsed, dict):
        raise ValueError("Resposta estruturada invÃ¡lida")
    return parsed


def extract_resume_proposal(text: str) -> dict:
    return _deepseek_json(
        "Extraia somente fatos literalmente presentes no currÃ­culo. NÃ£o infira anos, competÃªncias, registros ou experiÃªncias. Retorne JSON com attributes, target_roles_suggested, locations_suggested, proposed_gaps vazio e missing_fields.",
        text,
    )


def generate_profile_questions(proposal: dict) -> list[dict]:
    parsed = _deepseek_json(
        "Gere perguntas objetivas em portuguÃªs para confirmar cargos, localidades, modelo de trabalho, faixa salarial e gaps. Retorne {questions:[{id,prompt,required}]} e nunca declare um gap como fato.",
        json.dumps(proposal, ensure_ascii=False),
    )
    questions = parsed.get("questions", [])
    return questions if isinstance(questions, list) else []


def external_salary_research(target_role: str, location: str | None) -> dict:
    tavily_key = _secret("scout_busca")
    if not tavily_key or not _secret("scout_deepseek"):
        raise ExternalAIUnavailable("Tavily/DeepSeek nÃ£o configurados")
    response = httpx.post(
        "https://api.tavily.com/search",
        json={"api_key": tavily_key, "query": f"faixa salarial {target_role} {location or 'Brasil'} BRL por mÃªs", "search_depth": "advanced", "max_results": 8},
        timeout=45,
    )
    response.raise_for_status()
    results = response.json().get("results", [])
    evidence = []
    for item in results:
        url = str(item.get("url", ""))
        domain = urlparse(url).netloc.casefold().removeprefix("www.")
        if not domain:
            continue
        evidence.append({"origin": "busca_externa", "source": domain, "url": url, "title": str(item.get("title", "")), "content": str(item.get("content", ""))[:3000]})
    domains = {item["source"] for item in evidence}
    if len(domains) < 2:
        return {"origin": "insuficiente", "evidence": evidence, "manual_salary_required": True, "suggested_min_brl": None, "suggested_max_brl": None}
    synthesis = _deepseek_json(
        "Use exclusivamente as evidÃªncias fornecidas. Retorne suggested_min_brl e suggested_max_brl mensais em BRL, e citations como URLs exatas. NÃ£o use conhecimento prÃ³prio.",
        json.dumps({"target_role": target_role, "location": location, "evidence": evidence}, ensure_ascii=False),
    )
    allowed_urls = {item["url"] for item in evidence}
    citations = synthesis.get("citations", [])
    minimum, maximum = synthesis.get("suggested_min_brl"), synthesis.get("suggested_max_brl")
    valid_numbers = isinstance(minimum, int) and isinstance(maximum, int) and 0 <= minimum <= maximum
    cited_domains = {urlparse(url).netloc.casefold().removeprefix("www.") for url in citations if url in allowed_urls}
    if not valid_numbers or len(cited_domains) < 2:
        return {"origin": "insuficiente", "evidence": evidence, "manual_salary_required": True, "suggested_min_brl": None, "suggested_max_brl": None}
    return {"origin": "busca_externa", "evidence": [{key: value for key, value in item.items() if key != "content"} for item in evidence], "manual_salary_required": False, "suggested_min_brl": minimum, "suggested_max_brl": maximum, "citations": citations}

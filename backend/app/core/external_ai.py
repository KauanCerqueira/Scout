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
        "Extraia fatos literalmente presentes no currÃ­culo para full_name (nome completo tal como escrito, ou null), "
        "profession_headline (tÃ­tulo/profissÃ£o como a pessoa se descreve, ou null) e attributes. NÃ£o infira anos, "
        "competÃªncias, registros ou experiÃªncias que nÃ£o estejam literalmente escritos para attributes e "
        "proposed_gaps (deixe proposed_gaps vazio). "
        "attributes deve ter NO MÃXIMO 15 itens curtos e diretos (poucas palavras cada, nÃ£o frases completas) â€” "
        "uma pessoa revisando precisa bater o olho e entender, nÃ£o ler um resumo. Priorize o que mais diferencia essa "
        "pessoa (senioridade, stack principal, formaÃ§Ã£o de maior peso); NUNCA liste o mesmo fato duas vezes com "
        "palavras diferentes, e prefira agrupar itens relacionados num sÃ³ (ex.: 'SQL Server, PostgreSQL' em vez de "
        "dois itens separados). Cursos avulsos e certificaÃ§Ãµes curtas sÃ³ entram se nÃ£o houver 15 fatos mais "
        "relevantes primeiro. "
        "JÃ¡ target_roles_suggested e locations_suggested SÃƒO sugestÃµes propositais, nÃ£o fatos: infira de 2 a 5 "
        "cargos plausÃ­veis a partir do cargo/experiÃªncia mais recente e a cidade/estado onde a pessoa mora ou "
        "trabalha hoje, mesmo que o currÃ­culo nÃ£o use as palavras exatas â€” a pessoa vai revisar e confirmar antes de "
        "qualquer coisa ser salva. Deixe vazio somente se o currÃ­culo nÃ£o der base nenhuma. Retorne um objeto JSON "
        "com full_name, profession_headline, attributes, target_roles_suggested, locations_suggested, proposed_gaps "
        "e missing_fields.",
        text,
    )


def suggest_career_paths(proposal: dict) -> list[dict]:
    parsed = _deepseek_json(
        "Com base exclusivamente nos fatos jÃ¡ extraÃ­dos do currÃ­culo (nunca invente competÃªncia, senioridade ou "
        "experiÃªncia que nÃ£o esteja presente), proponha de 3 a 5 cargos/profissÃµes plausÃ­veis para essa pessoa se "
        "candidatar. O campo reason NÃƒO Ã© um resumo do perfil profissional da pessoa â€” Ã© uma explicaÃ§Ã£o de por que "
        "ESSE cargo especÃ­fico combina com ela, conectando um requisito tÃ­pico desse cargo a um fato pontual do "
        "currÃ­culo (ex.: 'Esse cargo geralmente pede experiÃªncia com X; vocÃª jÃ¡ trabalhou com X em Y'). Cada reason "
        "deve ser diferente das outras â€” nunca repita o mesmo texto de resumo geral para cargos diferentes. Nunca "
        "proponha um cargo que exigiria a pessoa parecer ter algo que ela nÃ£o tem. AlÃ©m disso, para cada cargo, "
        "liste em possible_gaps de 0 a 3 requisitos TÃPICOS desse cargo especÃ­fico que NÃƒO aparecem no currÃ­culo "
        "(ex.: uma certificaÃ§Ã£o, idioma ou ferramenta comum nesse tipo de vaga que o currÃ­culo nÃ£o menciona) â€” "
        "nunca declare como fato que a pessoa nÃ£o tem essa competÃªncia, apenas que o currÃ­culo nÃ£o confirma. Retorne "
        'um objeto JSON no formato {"career_suggestions": [{"role": str, "reason": str, "possible_gaps": '
        '[{"label": str, "reason": str}]}]}.',
        json.dumps(proposal, ensure_ascii=False),
    )
    suggestions = parsed.get("career_suggestions", [])
    return suggestions if isinstance(suggestions, list) else []


def generate_profile_questions(proposal: dict) -> list[dict]:
    parsed = _deepseek_json(
        "Gere perguntas objetivas em portuguÃªs sobre o que NÃƒO pode ser respondido pelos campos jÃ¡ existentes no "
        "wizard. NÃƒO pergunte cargos-alvo, localidade/cidade, modelo de trabalho (presencial/hÃ­brido/remoto) nem "
        "faixa salarial pretendida â€” essas quatro coisas jÃ¡ tÃªm campo prÃ³prio em outra etapa do wizard e perguntar de "
        "novo Ã© duplicado. Pergunte somente sobre fatos ausentes no currÃ­culo (attributes/missing_fields) ou "
        "experiÃªncia especÃ­fica que precisa de confirmaÃ§Ã£o humana antes de virar um gap. Se nada mais precisar ser "
        "perguntado, retorne uma lista vazia. Retorne um objeto JSON no formato {questions:[{id,prompt,required}]} e "
        "nunca declare um gap como fato.",
        json.dumps(proposal, ensure_ascii=False),
    )
    questions = parsed.get("questions", [])
    return questions if isinstance(questions, list) else []


def _source_domain(url: str) -> str:
    hostname = urlparse(url).hostname or ""
    labels = hostname.casefold().split(".")
    if len(labels) >= 3 and ".".join(labels[-2:]) in {"com.br", "org.br", "net.br", "gov.br"}:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:]) if len(labels) >= 2 else hostname.casefold()


def _brl_observations(text: str) -> list[tuple[int, str]]:
    observations: list[tuple[int, str]] = []
    for match in re.finditer(r"[^.\n]{0,120}R\$\s*([0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+)(?:,[0-9]{2})?[^.\n]{0,120}", text, flags=re.IGNORECASE):
        excerpt = " ".join(match.group(0).split())
        normalized = excerpt.casefold()
        if not any(term in normalized for term in ("salário", "salario", "salarial", "mensal", "por mês", "remuneração", "remuneracao")):
            continue
        observations.append((int(match.group(1).replace(".", "")), excerpt[:300]))
    return observations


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
        domain = _source_domain(url)
        if not domain:
            continue
        evidence.append({"origin": "busca_externa", "source": domain, "url": url, "title": str(item.get("title", "")), "content": str(item.get("content", ""))[:3000]})
    domains = {item["source"] for item in evidence}
    if len(domains) < 2:
        return {"origin": "insuficiente", "evidence": evidence, "manual_salary_required": True, "suggested_min_brl": None, "suggested_max_brl": None}
    synthesis = _deepseek_json(
        "Use exclusivamente as evidÃªncias fornecidas. Retorne um objeto JSON com suggested_min_brl e suggested_max_brl mensais em BRL, e citations como URLs exatas. NÃ£o use conhecimento prÃ³prio.",
        json.dumps({"target_role": target_role, "location": location, "evidence": evidence}, ensure_ascii=False),
    )
    allowed_urls = {item["url"] for item in evidence}
    citations = synthesis.get("citations", [])
    minimum, maximum = synthesis.get("suggested_min_brl"), synthesis.get("suggested_max_brl")
    valid_numbers = isinstance(minimum, int) and isinstance(maximum, int) and 0 <= minimum <= maximum
    cited_items = [item for item in evidence if item["url"] in citations]
    cited_domains = {item["source"] for item in cited_items}
    observations = {item["url"]: _brl_observations(item["content"]) for item in cited_items}
    supporting_domains = {
        item["source"]
        for item in cited_items
        if any(amount in {minimum, maximum} for amount, _excerpt in observations[item["url"]])
    }
    cited_amounts = {amount for items in observations.values() for amount, _excerpt in items}
    bounds_anchored = valid_numbers and minimum in cited_amounts and maximum in cited_amounts
    if not bounds_anchored or len(cited_domains) < 2 or len(supporting_domains) < 2:
        return {"origin": "insuficiente", "evidence": evidence, "manual_salary_required": True, "suggested_min_brl": None, "suggested_max_brl": None}
    safe_evidence = []
    for item in evidence:
        safe_item = {key: value for key, value in item.items() if key != "content"}
        safe_item["salary_excerpts"] = [excerpt for _amount, excerpt in _brl_observations(item["content"])]
        safe_evidence.append(safe_item)
    return {"origin": "busca_externa", "evidence": safe_evidence, "manual_salary_required": False, "suggested_min_brl": minimum, "suggested_max_brl": maximum, "citations": citations}


def estimate_salary_unverified(target_role: str, location: str | None) -> dict:
    """Ultimo recurso quando nem o historico do Scout nem a busca com Tavily
    sustentam uma faixa com evidencia real. O DeepSeek estima a partir do
    proprio conhecimento (sem busca), e o resultado e marcado unverified=True
    para a interface nunca confundi-lo com uma faixa fundamentada em fonte."""
    result = _deepseek_json(
        "Estime uma faixa salarial mensal em BRL, tipica de mercado no Brasil, para o cargo e localidade informados. "
        "Isto e um palpite sem busca, nao uma citacao de fonte real. Retorne um objeto JSON com suggested_min_brl e "
        "suggested_max_brl (inteiros).",
        json.dumps({"target_role": target_role, "location": location}, ensure_ascii=False),
    )
    minimum, maximum = result.get("suggested_min_brl"), result.get("suggested_max_brl")
    if not (isinstance(minimum, int) and isinstance(maximum, int) and 0 <= minimum <= maximum):
        raise ValueError("Estimativa invÃ¡lida")
    return {
        "origin": "estimativa_ia",
        "evidence": [],
        "manual_salary_required": False,
        "unverified": True,
        "suggested_min_brl": minimum,
        "suggested_max_brl": maximum,
    }

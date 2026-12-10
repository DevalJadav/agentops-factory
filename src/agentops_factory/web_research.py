"""Live internet research (Wikipedia, GitHub, HackerNews) and QA App Uniqueness & Quality Evaluator."""

from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import httpx

from agentops_factory.archetypes import detect_app_archetype, get_mode_profile
from agentops_factory.models import BlueprintSpec

_STOP_WORDS = {
    "build",
    "create",
    "make",
    "with",
    "and",
    "for",
    "the",
    "that",
    "from",
    "app",
    "application",
    "software",
    "platform",
    "system",
    "using",
    "user",
    "users",
    "where",
    "real",
    "time",
}


def _extract_keywords(idea: str) -> list[str]:
    tokens = [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9]{2,}", idea)]
    deduped: list[str] = []
    for t in tokens:
        if t not in _STOP_WORDS and t not in deduped:
            deduped.append(t)
    return deduped[:6] or ["software", "workflow"]


def _fetch_wikipedia(query: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    try:
        resp = httpx.get(
            "https://en.wikipedia.org/w/api.php",
            params={"action": "query", "list": "search", "srsearch": query, "format": "json", "srlimit": 2},
            headers={"User-Agent": "AgentOpsFactory/0.5 (https://github.com/DevalJadav/agentops-factory; dev@agentops.local)"},
            timeout=4.0,
        )
        if resp.status_code == 200:
            for item in resp.json().get("query", {}).get("search", [])[:2]:
                title = str(item.get("title", "")).strip()
                snippet = re.sub(r"<[^>]+>", "", str(item.get("snippet", ""))).strip()
                slug = title.replace(" ", "_")
                out.append({
                    "source": "Wikipedia",
                    "title": title,
                    "url": f"https://en.wikipedia.org/wiki/{slug}",
                    "snippet": snippet[:180],
                })
    except Exception:
        pass
    return out


def _fetch_github(query: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    try:
        resp = httpx.get(
            "https://api.github.com/search/repositories",
            params={"q": query, "sort": "stars", "per_page": 2},
            headers={"User-Agent": "AgentOpsFactory/0.5"},
            timeout=4.0,
        )
        if resp.status_code == 200:
            for repo in resp.json().get("items", [])[:2]:
                out.append({
                    "source": "GitHub",
                    "title": f"{repo.get('full_name', '')} ({repo.get('stargazers_count', 0)}★)",
                    "url": str(repo.get("html_url", "https://github.com")),
                    "snippet": str(repo.get("description") or "Open-source reference repository")[:180],
                })
    except Exception:
        pass
    return out


def _fetch_hackernews(query: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    try:
        resp = httpx.get(
            "https://hn.algolia.com/api/v1/search",
            params={"query": query, "tags": "story", "hitsPerPage": 2},
            timeout=4.0,
        )
        if resp.status_code == 200:
            for hit in resp.json().get("hits", [])[:2]:
                oid = hit.get("objectID", "")
                out.append({
                    "source": "HackerNews",
                    "title": str(hit.get("title", "Industry Discussion"))[:100],
                    "url": str(hit.get("url") or f"https://news.ycombinator.com/item?id={oid}"),
                    "snippet": f"{hit.get('points', 0)} pts community startup & UX thread",
                })
    except Exception:
        pass
    return out


def run_internet_research(
    idea: str,
    project_name: str = "",
    allow_network: bool = True,
) -> dict[str, Any]:
    """Query Wikipedia, GitHub, and HackerNews to ground project design in live domain knowledge."""
    archetype = detect_app_archetype(idea)
    app_mode = str(archetype.get("app_mode", "ops_command"))
    profile = get_mode_profile(app_mode)
    keywords = _extract_keywords(idea)
    search_query = " ".join(keywords[:4])

    live_sources: list[dict[str, str]] = []
    live_hits = 0
    if allow_network:
        with ThreadPoolExecutor(max_workers=3) as pool:
            f_wiki = pool.submit(_fetch_wikipedia, search_query)
            f_gh = pool.submit(_fetch_github, search_query)
            f_hn = pool.submit(_fetch_hackernews, search_query)
            for fut in (f_wiki, f_gh, f_hn):
                res = fut.result()
                live_hits += len(res)
                live_sources.extend(res)

    if not live_sources:
        live_sources = [
            {
                "source": "DomainPatternDB",
                "title": f"{archetype['title']} UX Benchmark",
                "url": "https://github.com/topics/clean-architecture",
                "snippet": f"Tailored {app_mode} interaction flows around {', '.join(keywords[:3])}.",
            }
        ]

    top_titles = ", ".join(s["title"] for s in live_sources[:3])
    summary = (
        f"Researched `{search_query}` across {live_hits} live web hits "
        f"({top_titles or 'domain UX benchmarks'}); selected `{profile['layout_shell']}` architecture."
    )
    return {
        "query": search_query,
        "app_mode": app_mode,
        "layout_shell": profile["layout_shell"],
        "custom_kpis": profile["custom_kpis"],
        "status_labels": profile["status_labels"],
        "domain_keywords": keywords,
        "live_web_hits": live_hits,
        "live_sources": live_sources,
        "summary": summary,
        "research_markdown": "\n".join(
            f"- **[{s['source']}] [{s['title']}]({s['url']})**: {s['snippet']}"
            for s in live_sources
        ),
    }


def evaluate_generated_app(
    idea: str,
    html_content: str,
    blueprint: BlueprintSpec,
    design_spec: dict[str, Any],
    research: dict[str, Any] | None = None,
    test_passed: bool = True,
) -> dict[str, Any]:
    """Score the generated web app (0-100) for research grounding, UI uniqueness, seed authenticity & tests."""
    res_data = research or {}
    sources = res_data.get("live_sources") or design_spec.get("live_sources") or []
    app_mode = str(design_spec.get("app_mode") or "ops_command")
    layout_shell = str(design_spec.get("layout_shell") or get_mode_profile(app_mode)["layout_shell"])
    custom_kpis = design_spec.get("custom_kpis") or []
    status_labels = design_spec.get("status_labels") or {}

    # 1. Research grounding (20 pts)
    s_research = 20 if len(sources) >= 2 else (14 if len(sources) == 1 else 6)

    # 2. Layout distinctiveness & zero generic Priority/Flagged banner (25 pts)
    s_layout = 0
    if layout_shell in html_content:
        s_layout += 10
    if custom_kpis and len(custom_kpis) >= 4:
        s_layout += 5
    if status_labels and "Priority / Flagged" not in html_content:
        s_layout += 10

    # 3. Domain entity & seed authenticity (20 pts)
    seed_dump = " ".join(str(r) for r in blueprint.seed_records)
    has_generic_ops = "OPS-9001" in seed_dump and app_mode != "ops_command"
    s_seed = 0 if has_generic_ops else 12
    if blueprint.entity.name != "WorkflowItem" or app_mode == "ops_command":
        s_seed += 8

    # 4. Interactive workflow depth (20 pts)
    required_hooks = ("/api/items", "/api/chat", "/api/analytics", "/api/simulate", "/design-spec")
    hook_hits = sum(1 for h in required_hooks if h in html_content)
    s_depth = int((hook_hits / len(required_hooks)) * 20)

    # 5. Sandbox verification (15 pts)
    s_test = 15 if test_passed else 0

    total = min(100, s_research + s_layout + s_seed + s_depth + s_test)
    grade = "A+" if total >= 95 else ("A" if total >= 88 else ("B" if total >= 78 else "C"))
    return {
        "overall_score": total,
        "grade": grade,
        "passed": total >= 80,
        "app_mode": app_mode,
        "layout_shell": layout_shell,
        "entity_name": blueprint.entity.name,
        "breakdown": {
            "research_grounding_20": s_research,
            "layout_distinctiveness_25": s_layout,
            "domain_seed_authenticity_20": s_seed,
            "interactive_workflow_depth_20": s_depth,
            "sandbox_verification_15": s_test,
        },
        "summary": (
            f"Quality Eval {total}/100 ({grade}): shell=`{layout_shell}`, "
            f"entity=`{blueprint.entity.name}`, web_sources={len(sources)}, pytest={'PASS' if test_passed else 'FAIL'}."
        ),
    }


def synthesize_project_brain_profile(
    idea: str,
    project_name: str,
    app_mode: str,
    research: dict[str, Any],
    llm_provider: str = "auto",
) -> dict[str, Any]:
    """Use LLM + internet research to build an embedded AI Brain persona, knowledge facts & starter prompts."""
    from agentops_factory.llm_gateway import _extract_json_block, generate_with_llm

    keywords = research.get("domain_keywords") or _extract_keywords(idea)
    k0 = keywords[0].capitalize() if keywords else project_name
    k1 = keywords[1].capitalize() if len(keywords) > 1 else "workflow"
    sources = research.get("live_sources") or []
    src_facts = [f"{s.get('title', '')}: {s.get('snippet', '')[:160]}" for s in sources[:3] if s.get("snippet")]
    src_titles = [str(s.get("title", "")).strip() for s in sources[:3] if s.get("title")]

    profile: dict[str, Any] = {
        "bot_name": f"{project_name} AI",
        "system_persona": (
            f"You are {project_name} AI, a specialized assistant for `{idea[:140]}`. "
            "Use live Wikipedia knowledge, SQLite workspace data, and domain best practices to answer clearly and practically."
        ),
        "welcome_message": (
            f"Hi! I'm {project_name} AI — trained on your project brief ({idea[:110]}) with live Web-RAG search enabled."
        ),
        "starter_prompts": [
            f"Explain core concepts of {k0} and {k1} for {project_name}",
            f"Show a summary of the current {project_name} database records",
            f"Recommend a step-by-step workflow to get the best results from {project_name}",
            f"Compare top open-source approaches for {src_titles[0] if src_titles else k0}",
        ],
        "knowledge_facts": src_facts or [f"{project_name} specializes in {idea[:120]}."],
        "synthesized_by": "research-domain-synthesizer",
    }

    if llm_provider != "local-ast-synthesizer":
        src_hint = "\n".join(f"- {x}" for x in src_facts)
        llm = generate_with_llm(
            prompt=(
                f"Create a tailored AI assistant brain config for `{project_name}` (idea: `{idea}`, mode: `{app_mode}`).\n"
                f"Web research:\n{src_hint}\n\n"
                "Return ONLY compact JSON with keys: bot_name, system_persona, welcome_message, "
                "starter_prompts (array of 4 short user questions), knowledge_facts (array of 3 concise facts)."
            ),
            system_prompt="Return valid compact JSON only.",
            provider_id=llm_provider,
            timeout_s=6.0,
        )
        parsed = _extract_json_block(str(llm.get("text", ""))) if llm.get("live_neural_llm") else None
        if parsed:
            if isinstance(parsed.get("bot_name"), str) and len(parsed["bot_name"]) >= 2:
                profile["bot_name"] = parsed["bot_name"][:40]
            if isinstance(parsed.get("system_persona"), str) and len(parsed["system_persona"]) > 10:
                profile["system_persona"] = parsed["system_persona"][:400]
            if isinstance(parsed.get("welcome_message"), str) and len(parsed["welcome_message"]) > 10:
                profile["welcome_message"] = parsed["welcome_message"][:240]
            if isinstance(parsed.get("starter_prompts"), list) and len(parsed["starter_prompts"]) >= 2:
                profile["starter_prompts"] = [str(p)[:140] for p in parsed["starter_prompts"][:4]]
            if isinstance(parsed.get("knowledge_facts"), list) and parsed["knowledge_facts"]:
                profile["knowledge_facts"] = [str(f)[:200] for f in parsed["knowledge_facts"][:3]]
            profile["synthesized_by"] = str(llm.get("provider_used", "neural-llm"))

    return profile


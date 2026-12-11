"""Multi-provider Zero-Card LLM Gateway (Pollinations Keyless Cloud, Local Qwen2.5-Coder, Groq, Gemini, OpenAI, Claude)."""

from __future__ import annotations

import json
import os
import re
import threading
import time
from typing import Any

import httpx

from agentops_factory.blueprints import extract_blueprint_from_idea
from agentops_factory.database import get_db
from agentops_factory.models import BlueprintSpec, DomainEntity, EntityField

_POLLINATIONS_LOCK = threading.Lock()
_LAST_POLLINATIONS_TS: float = 0.0

PROVIDER_CATALOG: list[dict[str, Any]] = [
    {
        "provider_id": "pollinations-free",
        "name": "Pollinations.ai Zero-Key Cloud AI",
        "default_model": "openai",
        "env_var": "",
        "requires_key": False,
        "cost_tier": "$0.00 / No Signup / No Card / Instant",
        "description": "Free public OpenAI-compatible cloud inference endpoint (`text.pollinations.ai`) requiring zero keys or debit cards.",
    },
    {
        "provider_id": "ollama-local",
        "name": "Local Coding AI (Ollama CPU/GPU)",
        "default_model": "qwen2.5-coder:1.5b",
        "env_var": "OLLAMA_HOST",
        "requires_key": False,
        "default_base_url": "http://host.docker.internal:11434",
        "cost_tier": "$0.00 / Offline 986MB Weights / No Card",
        "description": "Runs `qwen2.5-coder:1.5b` (986MB) locally on laptop CPU/GPU via Ollama (`ollama pull qwen2.5-coder:1.5b`).",
    },
    {
        "provider_id": "groq-cloud",
        "name": "Groq LPU Free Tier (Email Only)",
        "default_model": "llama-3.3-70b-versatile",
        "env_var": "GROQ_API_KEY",
        "requires_key": True,
        "cost_tier": "Free Email Signup / No Credit Card",
        "description": "Fast Llama-3.3-70B inference on Groq (console.groq.com — no debit/credit card asked).",
    },
    {
        "provider_id": "microsoft-github",
        "name": "Microsoft Phi-4 & GitHub Models (No Card)",
        "default_model": "Phi-4",
        "env_var": "GITHUB_MODELS_TOKEN",
        "requires_key": True,
        "cost_tier": "Free GitHub Account / No Credit Card",
        "description": "Microsoft Phi-4, Phi-3.5, MAI-DS-R1 & Azure AI models using a free GitHub Personal Access Token.",
    },
    {
        "provider_id": "google-gemini",
        "name": "Google Gemini AI Studio (Email Only)",
        "default_model": "gemini-2.5-flash",
        "env_var": "GEMINI_API_KEY",
        "requires_key": True,
        "cost_tier": "Free Google Account / No Credit Card",
        "description": "Google Gemini 2.5 Flash free tier via aistudio.google.com (no card required for free quota).",
    },
    {
        "provider_id": "local-ast-synthesizer",
        "name": "Local Multi-Archetype Engine",
        "default_model": "multi-archetype-ast-v3",
        "env_var": "",
        "requires_key": False,
        "cost_tier": "$0.00 / Always Offline-Ready",
        "description": "Zero-latency offline fallback generating 6 distinct full-stack app archetypes with 100% pytest pass guarantee.",
    },
    {
        "provider_id": "openai",
        "name": "OpenAI (Optional BYOK)",
        "default_model": "gpt-4o-mini",
        "env_var": "OPENAI_API_KEY",
        "requires_key": True,
        "cost_tier": "Paid BYOK",
        "description": "Optional OpenAI GPT-4o / GPT-4o-mini API key.",
    },
    {
        "provider_id": "anthropic",
        "name": "Anthropic Claude (Optional BYOK)",
        "default_model": "claude-3-5-sonnet-latest",
        "env_var": "ANTHROPIC_API_KEY",
        "requires_key": True,
        "cost_tier": "Paid BYOK",
        "description": "Optional Anthropic Claude 3.5 Sonnet API key.",
    },
]


def _resolve_provider_credentials(provider_id: str, inline_key: str | None = None) -> tuple[str, str, str]:
    db_cfgs = get_db().get_llm_configs(include_raw_secrets=True)
    cfg = db_cfgs.get(provider_id, {})
    spec = next((p for p in PROVIDER_CATALOG if p["provider_id"] == provider_id), {})

    key = (inline_key or "").strip() or cfg.get("api_key", "")
    if not key:
        if provider_id == "google-gemini":
            key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY", "")
        elif spec.get("env_var") and provider_id not in {"ollama-local", "pollinations-free"}:
            key = os.environ.get(str(spec["env_var"]), "")

    model = cfg.get("model_name") or str(spec.get("default_model", ""))
    base_url = cfg.get("base_url") or os.environ.get("OLLAMA_HOST") or str(spec.get("default_base_url", ""))
    return key.strip(), model.strip(), base_url.strip()


def list_llm_providers() -> list[dict[str, Any]]:
    """List zero-card, local Ollama, and optional BYOK providers."""
    out: list[dict[str, Any]] = []
    for p in PROVIDER_CATALOG:
        pid = str(p["provider_id"])
        key, model, base_url = _resolve_provider_credentials(pid)
        configured = (not p["requires_key"]) or bool(key)
        out.append({
            **p,
            "active_model": model,
            "base_url": base_url,
            "configured": configured,
            "key_present": bool(key),
        })
    return out


def _candidate_provider_chain(requested_provider: str, inline_key: str | None) -> list[str]:
    """Build ordered failover list of neural providers before falling back to local AST synthesis."""
    if requested_provider == "local-ast-synthesizer":
        return ["local-ast-synthesizer"]

    db_cfgs = get_db().get_llm_configs(include_raw_secrets=True)
    chain: list[str] = []
    if requested_provider and requested_provider not in {"auto", "multi-failover", "local-ast-synthesizer"}:
        chain.append(requested_provider)

    for pid in ("microsoft-github", "groq-cloud", "google-gemini", "ollama-local", "openai", "anthropic"):
        if pid in chain:
            continue
        if pid == "ollama-local":
            if (
                requested_provider in {"ollama-local", "multi-failover"}
                or pid in db_cfgs
                or bool(os.environ.get("OLLAMA_HOST"))
            ):
                chain.append(pid)
            continue
        key, _, _ = _resolve_provider_credentials(pid, inline_key=inline_key if pid == requested_provider else None)
        if key:
            chain.append(pid)

    if requested_provider in {"pollinations-free", "multi-failover"} and "pollinations-free" not in chain:
        chain.append("pollinations-free")

    return chain


def _choose_auto_provider(requested_provider: str, inline_key: str | None) -> str:
    chain = _candidate_provider_chain(requested_provider, inline_key)
    return chain[0] if chain else "local-ast-synthesizer"


def generate_with_llm(
    prompt: str,
    system_prompt: str,
    provider_id: str = "auto",
    model_name: str | None = None,
    api_key: str | None = None,
    timeout_s: float = 8.0,
) -> dict[str, Any]:
    """Invoke neural LLMs with automatic multi-provider failover (Groq -> Gemini -> Ollama -> Pollinations -> Local)."""
    global _LAST_POLLINATIONS_TS
    t0 = time.perf_counter()
    chain = _candidate_provider_chain(provider_id, api_key)
    tried: list[str] = []
    reasons: list[str] = []

    if chain == ["local-ast-synthesizer"] or not chain:
        return {
            "provider_used": "local-ast-synthesizer",
            "model_used": "multi-archetype-ast-v3",
            "live_neural_llm": False,
            "text": "",
            "fallback_reason": "Zero-COGS offline multi-archetype engine active.",
            "failover_chain_tried": ["local-ast-synthesizer"],
            "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        }

    for idx, chosen in enumerate(chain):
        tried.append(chosen)
        use_inline = api_key if idx == 0 else None
        key, resolved_model, base_url = _resolve_provider_credentials(chosen, inline_key=use_inline)
        if idx == 0 and model_name and model_name.strip():
            resolved_model = model_name.strip()

        spec = next((p for p in PROVIDER_CATALOG if p["provider_id"] == chosen), None)
        if spec and spec["requires_key"] and not key:
            reasons.append(f"{chosen}: no API key configured")
            continue

        if chosen == "pollinations-free":
            with _POLLINATIONS_LOCK:
                since = time.time() - _LAST_POLLINATIONS_TS
                if since < 46.0 and _LAST_POLLINATIONS_TS > 0.0:
                    reasons.append("pollinations-free: 45s rate window")
                    continue
                _LAST_POLLINATIONS_TS = time.time()

        try:
            text = ""
            eff_timeout = min(timeout_s, 3.0) if chosen == "ollama-local" else timeout_s
            with httpx.Client(timeout=eff_timeout) as client:
                if chosen == "pollinations-free":
                    from urllib.parse import quote

                    resp = client.post(
                        "https://text.pollinations.ai/openai",
                        headers={"Referer": "https://agentops-company.local", "Content-Type": "application/json"},
                        json={
                            "model": resolved_model or "openai",
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": prompt},
                            ],
                        },
                    )
                    if resp.status_code in {402, 429}:
                        get_url = f"https://text.pollinations.ai/{quote((system_prompt + ' ' + prompt)[:500])}"
                        get_resp = client.get(get_url, headers={"Referer": "https://agentops-company.local"})
                        if get_resp.status_code in {402, 429}:
                            raise RuntimeError("Pollinations anonymous cooldown active (retry after 45s)")
                        get_resp.raise_for_status()
                        text = get_resp.text
                    else:
                        resp.raise_for_status()
                        text = resp.json()["choices"][0]["message"]["content"]

                elif chosen == "google-gemini":
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{resolved_model}:generateContent"
                    resp = client.post(
                        url,
                        params={"key": key},
                        json={
                            "systemInstruction": {"parts": [{"text": system_prompt}]},
                            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                            "generationConfig": {"temperature": 0.2},
                        },
                    )
                    resp.raise_for_status()
                    text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]

                elif chosen in {"microsoft-github", "groq-cloud", "openai"}:
                    if chosen == "microsoft-github":
                        endpoints = [
                            "https://models.inference.ai.azure.com/chat/completions",
                            "https://models.github.ai/inference/chat/completions",
                        ]
                        last_ms_err: Exception | None = None
                        for endpoint in endpoints:
                            try:
                                resp = client.post(
                                    endpoint,
                                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                                    json={
                                        "model": resolved_model,
                                        "temperature": 0.2,
                                        "messages": [
                                            {"role": "system", "content": system_prompt},
                                            {"role": "user", "content": prompt},
                                        ],
                                    },
                                )
                                resp.raise_for_status()
                                text = resp.json()["choices"][0]["message"]["content"]
                                break
                            except Exception as exc:
                                last_ms_err = exc
                        if not text and last_ms_err:
                            raise last_ms_err
                    else:
                        endpoint = (
                            "https://api.groq.com/openai/v1/chat/completions"
                            if chosen == "groq-cloud"
                            else "https://api.openai.com/v1/chat/completions"
                        )
                        resp = client.post(
                            endpoint,
                            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                            json={
                                "model": resolved_model,
                                "temperature": 0.2,
                                "messages": [
                                    {"role": "system", "content": system_prompt},
                                    {"role": "user", "content": prompt},
                                ],
                            },
                        )
                        resp.raise_for_status()
                        text = resp.json()["choices"][0]["message"]["content"]

                elif chosen == "anthropic":
                    resp = client.post(
                        "https://api.anthropic.com/v1/messages",
                        headers={
                            "x-api-key": key,
                            "anthropic-version": "2023-06-01",
                            "Content-Type": "application/json",
                        },
                        json={
                            "model": resolved_model,
                            "max_tokens": 1800,
                            "system": system_prompt,
                            "messages": [{"role": "user", "content": prompt}],
                        },
                    )
                    resp.raise_for_status()
                    text = resp.json()["content"][0]["text"]

                elif chosen == "ollama-local":
                    hosts = [base_url or "http://host.docker.internal:11434", "http://localhost:11434"]
                    last_err: Exception | None = None
                    for host in dict.fromkeys(hosts):
                        try:
                            resp = client.post(
                                f"{host.rstrip('/')}/api/chat",
                                json={
                                    "model": resolved_model,
                                    "stream": False,
                                    "messages": [
                                        {"role": "system", "content": system_prompt},
                                        {"role": "user", "content": prompt},
                                    ],
                                },
                            )
                            resp.raise_for_status()
                            text = resp.json()["message"]["content"]
                            break
                        except Exception as exc:
                            last_err = exc
                    if not text and last_err:
                        raise last_err

            if not text.strip():
                raise RuntimeError(f"{chosen} returned empty completion")

            return {
                "provider_used": chosen,
                "model_used": resolved_model,
                "live_neural_llm": True,
                "text": text,
                "fallback_reason": " -> ".join(reasons) if reasons else "",
                "failover_chain_tried": tried,
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            }
        except Exception as exc:
            reasons.append(f"{chosen} ({type(exc).__name__}: {str(exc)[:80]})")
            continue

    tried.append("local-ast-synthesizer")
    return {
        "provider_used": "local-ast-synthesizer",
        "model_used": "multi-archetype-ast-v3",
        "live_neural_llm": False,
        "text": "",
        "fallback_reason": "; ".join(reasons) or "Fell back seamlessly to local engine.",
        "failover_chain_tried": tried,
        "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
    }


def _extract_json_block(text: str) -> dict[str, Any] | None:
    if not text:
        return None
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    candidate = fenced.group(1) if fenced else text.strip()
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    try:
        parsed = json.loads(candidate[start : end + 1])
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        return None


def synthesize_blueprint_with_llm(
    idea: str,
    blueprint_id: str | None = None,
    project_name: str | None = None,
    provider_id: str = "auto",
    model_name: str | None = None,
    api_key: str | None = None,
) -> tuple[BlueprintSpec, dict[str, Any]]:
    """Invoke live neural model (e.g. Pollinations keyless, Ollama Qwen2.5-Coder, Groq, Gemini) when active."""
    base_bp = extract_blueprint_from_idea(idea=idea, blueprint_id=blueprint_id, project_name=project_name)
    system_prompt = (
        "You are a Software Company CTO & Product Architect. Return ONLY compact valid JSON with keys: "
        "project_name, tagline, domain_category, target_users (3 strings), user_stories (3 strings), "
        "business_rules (3 strings), entity_name (PascalCase), metric_name (snake_case), metric_label, "
        "and numeric_fields (4 objects with name, field_type in ['int','float'], description, example, unit)."
    )
    llm_res = generate_with_llm(
        prompt=f"Design the architecture specification for:\n{idea}",
        system_prompt=system_prompt,
        provider_id=provider_id,
        model_name=model_name,
        api_key=api_key,
    )

    if not llm_res["live_neural_llm"]:
        return base_bp, llm_res

    parsed = _extract_json_block(llm_res.get("text", ""))
    if not parsed:
        return base_bp, llm_res

    try:
        if isinstance(parsed.get("project_name"), str) and not project_name:
            clean_name = re.sub(r"[^a-zA-Z0-9]", "", parsed["project_name"])[:24]
            if clean_name:
                base_bp.project_name = clean_name
                base_bp.package_slug = re.sub(r"[^a-zA-Z0-9]+", "_", clean_name.lower()).strip("_") or base_bp.package_slug
        if isinstance(parsed.get("tagline"), str) and len(parsed["tagline"]) > 6:
            base_bp.tagline = parsed["tagline"][:140]
        if isinstance(parsed.get("domain_category"), str):
            base_bp.domain_category = parsed["domain_category"][:60]
        if isinstance(parsed.get("target_users"), list) and len(parsed["target_users"]) >= 2:
            base_bp.target_users = [str(x) for x in parsed["target_users"][:4]]
        if isinstance(parsed.get("user_stories"), list) and len(parsed["user_stories"]) >= 2:
            base_bp.user_stories = [str(x) for x in parsed["user_stories"][:4]]
        if isinstance(parsed.get("business_rules"), list) and len(parsed["business_rules"]) >= 2:
            base_bp.business_rules = [str(x) for x in parsed["business_rules"][:4]]

        nf = parsed.get("numeric_fields")
        if blueprint_id is None and isinstance(nf, list) and len(nf) == 4:
            id_field = base_bp.entity.fields[0]
            built_fields = [id_field]
            valid = True
            for raw_f in nf:
                fname = re.sub(r"[^a-z0-9_]", "_", str(raw_f.get("name", "")).lower()).strip("_")
                ftype = str(raw_f.get("field_type", "float"))
                if not fname or not fname[0].isalpha() or ftype not in {"int", "float"}:
                    valid = False
                    break
                ex_raw = raw_f.get("example", 50)
                ex_val: int | float = int(ex_raw) if ftype == "int" else float(ex_raw)
                built_fields.append(
                    EntityField(
                        name=fname,
                        field_type=ftype,
                        description=str(raw_f.get("description", fname))[:120],
                        example=max(1, ex_val) if ftype == "int" else max(1.0, ex_val),
                        unit=str(raw_f.get("unit", ""))[:16],
                        min_value=0.0,
                        max_value=1000000.0,
                    )
                )
            if valid and len({f.name for f in built_fields}) == 5:
                ename = re.sub(r"[^a-zA-Z0-9]", "", str(parsed.get("entity_name", base_bp.entity.name))) or base_bp.entity.name
                mname = re.sub(r"[^a-z0-9_]", "_", str(parsed.get("metric_name", base_bp.entity.primary_metric))).strip("_") or base_bp.entity.primary_metric
                fnames = [f.name for f in built_fields]
                base_bp.entity = DomainEntity(
                    name=ename[:28],
                    slug=base_bp.entity.slug,
                    description=base_bp.entity.description,
                    fields=built_fields,
                    primary_metric=mname[:28],
                    metric_label=str(parsed.get("metric_label", base_bp.entity.metric_label))[:50],
                    high_threshold=68.0,
                )
                high_rec = {
                    fnames[0]: "ITEM-HIGH-01",
                    fnames[1]: 20000 if built_fields[1].field_type == "int" else 20000.0,
                    fnames[2]: 30 if built_fields[2].field_type == "int" else 30.0,
                    fnames[3]: 2000 if built_fields[3].field_type == "int" else 2000.0,
                    fnames[4]: 10 if built_fields[4].field_type == "int" else 10.0,
                    "label": "High-severity neural case",
                }
                low_rec = {
                    fnames[0]: "ITEM-SAFE-02",
                    fnames[1]: 100 if built_fields[1].field_type == "int" else 100.0,
                    fnames[2]: 1 if built_fields[2].field_type == "int" else 1.0,
                    fnames[3]: 20 if built_fields[3].field_type == "int" else 20.0,
                    fnames[4]: 95 if built_fields[4].field_type == "int" else 95.0,
                    "label": "Nominal baseline",
                }
                base_bp.seed_records = [high_rec, low_rec]
                base_bp.scoring_mode = "weighted_risk"
                base_bp.blueprint_id = "llm-neural-custom"
    except Exception:
        pass

    return base_bp, llm_res

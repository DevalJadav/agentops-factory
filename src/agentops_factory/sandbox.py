"""Subprocess sandbox runner and dynamic FastAPI test-client bridge for generated repositories."""

from __future__ import annotations

import importlib
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

_IMPORT_LOCK = threading.Lock()


def get_workspaces_dir() -> Path:
    default_dir = Path(tempfile.gettempdir()) / "agentops_factory_workspaces"
    path = Path(os.environ.get("AGENTOPS_FACTORY_WORKSPACE_DIR", str(default_dir)))
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_reports_dir() -> Path:
    repo_reports = Path(__file__).resolve().parents[2] / "reports"
    path = Path(os.environ.get("AGENTOPS_FACTORY_REPORTS_DIR", str(repo_reports)))
    path.mkdir(parents=True, exist_ok=True)
    return path


def parse_pytest_summary(stdout: str) -> tuple[int, int, int]:
    """Return (total, passed, failed) extracted from pytest output."""
    passed_match = re.search(r"(\d+)\s+passed", stdout)
    failed_match = re.search(r"(\d+)\s+(?:failed|error|errors)", stdout)
    passed = int(passed_match.group(1)) if passed_match else 0
    failed = int(failed_match.group(1)) if failed_match else 0
    total = passed + failed
    if total == 0:
        collected = re.search(r"collected\s+(\d+)\s+item", stdout)
        if collected:
            total = int(collected.group(1))
    return total, passed, failed


def run_sandbox_checks(workspace_dir: Path) -> dict[str, Any]:
    """Execute real ruff check and pytest inside the generated repository directory."""
    t0 = time.perf_counter()
    env = os.environ.copy()
    src_path = str(workspace_dir / "src")
    ws_path = str(workspace_dir)
    existing_pp = env.get("PYTHONPATH", "")
    base_pp = f"{src_path}{os.pathsep}{ws_path}"
    env["PYTHONPATH"] = f"{base_pp}{os.pathsep}{existing_pp}" if existing_pp else base_pp

    ruff_proc = subprocess.run(
        [sys.executable, "-m", "ruff", "check", ".", "--no-cache"],
        cwd=str(workspace_dir),
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    ruff_out = (ruff_proc.stdout + "\n" + ruff_proc.stderr).strip()
    ruff_clean = ruff_proc.returncode == 0

    pytest_proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-v", "--tb=short", "-p", "no:cacheprovider"],
        cwd=str(workspace_dir),
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    pytest_out = (pytest_proc.stdout + "\n" + pytest_proc.stderr).strip()
    total_tests, passed_tests, failed_tests = parse_pytest_summary(pytest_out)
    passed = pytest_proc.returncode == 0 and passed_tests > 0 and failed_tests == 0

    duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    return {
        "passed": passed,
        "total_tests": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": failed_tests,
        "ruff_clean": ruff_clean,
        "duration_ms": duration_ms,
        "pytest_stdout": pytest_out,
        "ruff_stdout": ruff_out or "All checks passed!",
    }


def _clear_pkg_modules(package_slug: str) -> None:
    stale = [
        name
        for name in list(sys.modules.keys())
        if name == package_slug or name.startswith(f"{package_slug}.")
    ]
    for name in stale:
        sys.modules.pop(name, None)


def load_generated_app(workspace_dir: Path, package_slug: str) -> Any:
    """Safely load the FastAPI app from a generated workspace on disk."""
    src_str = str(workspace_dir / "src")
    with _IMPORT_LOCK:
        _clear_pkg_modules(package_slug)
        sys.path.insert(0, src_str)
        try:
            importlib.invalidate_caches()
            mod = importlib.import_module(f"{package_slug}.api")
            return mod.app
        finally:
            if sys.path and sys.path[0] == src_str:
                sys.path.pop(0)


def _sync_factory_llm_env() -> None:
    try:
        from agentops_factory.database import get_db

        cfgs = get_db().get_llm_configs(include_raw_secrets=True)
        mapping = {
            "microsoft-github": ("GITHUB_MODELS_TOKEN", "api_key"),
            "groq-cloud": ("GROQ_API_KEY", "api_key"),
            "google-gemini": ("GEMINI_API_KEY", "api_key"),
            "openai": ("OPENAI_API_KEY", "api_key"),
            "ollama-local": ("OLLAMA_HOST", "base_url"),
        }
        for pid, (env_name, field) in mapping.items():
            val = str((cfgs.get(pid) or {}).get(field, "")).strip()
            if val:
                os.environ[env_name] = val
        ms_model = str((cfgs.get("microsoft-github") or {}).get("model_name", "")).strip()
        if ms_model:
            os.environ["GITHUB_MODELS_NAME"] = ms_model
    except Exception:
        pass


def invoke_generated_endpoint(
    workspace_dir: Path,
    package_slug: str,
    method: str = "GET",
    path: str = "/health",
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Execute an HTTP call against a generated application via FastAPI TestClient."""
    _sync_factory_llm_env()
    app = load_generated_app(workspace_dir, package_slug)
    clean_method = method.upper().strip()
    clean_path = path if path.startswith("/") else f"/{path}"
    t0 = time.perf_counter()
    with TestClient(app) as client:
        if clean_method == "GET":
            resp = client.get(clean_path)
        elif clean_method == "POST":
            resp = client.post(clean_path, json=payload or {})
        elif clean_method == "DELETE":
            resp = client.delete(clean_path)
        else:
            resp = client.request(clean_method, clean_path, json=payload)
    latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    try:
        body: Any = resp.json()
    except Exception:
        body = resp.text
    return {
        "status_code": resp.status_code,
        "latency_ms": latency_ms,
        "method": clean_method,
        "path": clean_path,
        "response": body,
        "content_type": resp.headers.get("content-type", "application/json"),
    }

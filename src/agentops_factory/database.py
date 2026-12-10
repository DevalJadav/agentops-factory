"""Persistent SQLite relational database, versioned file vault, and semantic agent memory store."""

from __future__ import annotations

import json
import os
import re
import sqlite3
import threading
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from agentops_factory.models import FactoryBuildResult, GeneratedFile
from agentops_factory.sandbox import get_reports_dir

_SCHEMA_SQL = """
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;

CREATE TABLE IF NOT EXISTS projects (
    build_id TEXT PRIMARY KEY,
    project_name TEXT NOT NULL,
    package_slug TEXT NOT NULL,
    domain_category TEXT NOT NULL,
    llm_provider TEXT NOT NULL,
    llm_model TEXT NOT NULL,
    total_loc INTEGER NOT NULL,
    overall_score INTEGER NOT NULL,
    grade TEXT NOT NULL,
    self_healed INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    result_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS project_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    build_id TEXT NOT NULL,
    path TEXT NOT NULL,
    version INTEGER NOT NULL,
    language TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    lines_of_code INTEGER NOT NULL,
    author_agent TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_files_build_path ON project_files(build_id, path, version);

CREATE TABLE IF NOT EXISTS agent_memories (
    memory_id TEXT PRIMARY KEY,
    build_id TEXT NOT NULL,
    agent_name TEXT NOT NULL,
    memory_type TEXT NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    tags TEXT NOT NULL,
    importance REAL NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sdlc_work_items (
    ticket_id TEXT PRIMARY KEY,
    build_id TEXT NOT NULL,
    ticket_key TEXT NOT NULL,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    status TEXT NOT NULL,
    priority TEXT NOT NULL,
    story_points INTEGER NOT NULL,
    assignee_agent TEXT NOT NULL,
    acceptance_criteria TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_tickets_build ON sdlc_work_items(build_id);

CREATE TABLE IF NOT EXISTS adr_records (
    adr_id TEXT PRIMARY KEY,
    build_id TEXT NOT NULL,
    adr_number TEXT NOT NULL,
    title TEXT NOT NULL,
    status TEXT NOT NULL,
    context TEXT NOT NULL,
    decision TEXT NOT NULL,
    consequences TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    actor TEXT NOT NULL,
    event_type TEXT NOT NULL,
    build_id TEXT NOT NULL,
    summary TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS llm_configs (
    provider_id TEXT PRIMARY KEY,
    model_name TEXT NOT NULL,
    base_url TEXT NOT NULL,
    api_key TEXT NOT NULL,
    enabled INTEGER NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS war_room_messages (
    msg_id TEXT PRIMARY KEY,
    build_id TEXT NOT NULL,
    project_name TEXT NOT NULL,
    agent_id TEXT NOT NULL,
    agent_name TEXT NOT NULL,
    role TEXT NOT NULL,
    department TEXT NOT NULL,
    avatar TEXT NOT NULL,
    message TEXT NOT NULL,
    artifact_badge TEXT NOT NULL,
    channel TEXT NOT NULL DEFAULT 'general',
    recipient TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_war_room_build ON war_room_messages(build_id, created_at);
CREATE INDEX IF NOT EXISTS idx_war_room_channel ON war_room_messages(build_id, channel, created_at);
"""

_SEED_MEMORIES = [
    (
        "mem_seed_clean_arch",
        "system",
        "ArchitectAgent",
        "architecture_pattern",
        "Clean Architecture Three-Layer Separation",
        "Isolate HTTP transport (api.py), Pydantic schemas (models.py), and pure business scoring + SQLite persistence (engine.py) so domain tests run without external servers.",
        ["architecture", "fastapi", "clean-code"],
        0.95,
    ),
    (
        "mem_seed_security_ast",
        "system",
        "ReviewerAgent",
        "security_rule",
        "AST Ban on Dynamic Execution & Non-Root Containers",
        "Enforce zero eval(), exec(), os.system(), or shell=True via Python AST inspection and non-root USER appuser in slim Dockerfiles.",
        ["security", "ast", "docker", "owasp"],
        0.98,
    ),
    (
        "mem_seed_sqlite_wal",
        "system",
        "CoderAgent",
        "database_pattern",
        "SQLite WAL Mode with Deterministic Migrations",
        "Always ship migrations/001_init.sql DDL and enable PRAGMA journal_mode=WAL for multi-worker concurrency in FastAPI microservices.",
        ["sqlite", "database", "migrations", "wal"],
        0.92,
    ),
    (
        "mem_seed_polarity_heal",
        "system",
        "TesterAgent",
        "self_healing_lesson",
        "Check Polarity Inversion on Boundary Clamps",
        "When risk/acuity scores clamp to 0.0 during high-severity pytest invariants, inspect for accidental negation (-raw_score) before clamping.",
        ["pytest", "self-healing", "invariants"],
        0.94,
    ),
    (
        "mem_seed_inverse_sim",
        "system",
        "PlannerAgent",
        "domain_modeling",
        "Inverse-Polarity Scaling in Stress Simulations",
        "Metrics where lower numbers mean higher risk (SpO2, battery SoC, stock on hand, device trust) must scale inversely (1/multiplier) during peak stress tests.",
        ["simulation", "risk", "modeling"],
        0.90,
    ),
]


def _tokenize(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-zA-Z0-9_]{2,}", text.lower())}


def _mask_secret(secret: str) -> str:
    clean = secret.strip()
    if not clean:
        return ""
    if len(clean) <= 8:
        return "****"
    return f"{clean[:4]}...{clean[-4:]}"


class FactoryDatabase:
    """Thread-safe SQLite database backing builds, versioned files, agent memory, tickets, ADRs & LLM config."""

    def __init__(self, db_path: Path | None = None) -> None:
        if db_path is None:
            env_path = os.environ.get("AGENTOPS_FACTORY_DB_PATH")
            db_path = Path(env_path) if env_path else (get_reports_dir() / "agentops_factory.db")
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._lock, self._connect() as conn:
            conn.executescript(_SCHEMA_SQL)
            for col_sql in (
                "ALTER TABLE war_room_messages ADD COLUMN channel TEXT NOT NULL DEFAULT 'general'",
                "ALTER TABLE war_room_messages ADD COLUMN recipient TEXT NOT NULL DEFAULT ''",
            ):
                try:
                    conn.execute(col_sql)
                except sqlite3.OperationalError:
                    pass
            count = conn.execute("SELECT COUNT(*) FROM agent_memories").fetchone()[0]
            if count == 0:
                now = datetime.now(UTC).isoformat()
                for mid, bid, agent, mtype, title, body, tags, imp in _SEED_MEMORIES:
                    conn.execute(
                        """
                        INSERT INTO agent_memories
                        (memory_id, build_id, agent_name, memory_type, title, content, tags, importance, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (mid, bid, agent, mtype, title, body, json.dumps(tags), imp, now),
                    )
            conn.commit()

    def log_event(self, actor: str, event_type: str, build_id: str, summary: str) -> None:
        now = datetime.now(UTC).isoformat()
        with self._lock, self._connect() as conn:
            conn.execute(
                "INSERT INTO audit_logs (timestamp, actor, event_type, build_id, summary) VALUES (?, ?, ?, ?, ?)",
                (now, actor, event_type, build_id, summary),
            )
            conn.commit()

    def record_file_version(self, build_id: str, gf: GeneratedFile, author_agent: str) -> int:
        now = datetime.now(UTC).isoformat()
        with self._lock, self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(MAX(version), 0) AS max_v FROM project_files WHERE build_id = ? AND path = ?",
                (build_id, gf.path),
            ).fetchone()
            next_v = int(row["max_v"]) + 1 if row else 1
            conn.execute(
                """
                INSERT INTO project_files
                (build_id, path, version, language, sha256, lines_of_code, author_agent, content, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    build_id,
                    gf.path,
                    next_v,
                    gf.language,
                    gf.sha256,
                    gf.lines_of_code,
                    author_agent,
                    gf.content,
                    now,
                ),
            )
            conn.commit()
            return next_v

    def get_file_history(self, build_id: str, path: str | None = None) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            if path:
                rows = conn.execute(
                    """
                    SELECT id, build_id, path, version, language, sha256, lines_of_code, author_agent, content, created_at
                    FROM project_files WHERE build_id = ? AND path = ? ORDER BY version DESC
                    """,
                    (build_id, path),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT id, build_id, path, version, language, sha256, lines_of_code, author_agent, created_at
                    FROM project_files WHERE build_id = ? ORDER BY version DESC, id DESC
                    """,
                    (build_id,),
                ).fetchall()
            return [dict(r) for r in rows]

    def save_build(self, result: FactoryBuildResult, author_agent: str = "CoderAgent") -> None:
        now = datetime.now(UTC).isoformat()
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO projects
                (build_id, project_name, package_slug, domain_category, llm_provider, llm_model,
                 total_loc, overall_score, grade, self_healed, created_at, result_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    result.build_id,
                    result.prd.project_name,
                    result.prd.package_slug,
                    result.prd.domain_category,
                    result.llm_provider_used,
                    result.llm_model_used,
                    result.total_loc,
                    result.scorecard.overall_score,
                    result.scorecard.grade,
                    1 if result.test_report.self_healed else 0,
                    result.created_at,
                    result.model_dump_json(),
                ),
            )

            existing_files = conn.execute(
                "SELECT COUNT(*) FROM project_files WHERE build_id = ?",
                (result.build_id,),
            ).fetchone()[0]
            if existing_files == 0:
                for gf in result.files:
                    conn.execute(
                        """
                        INSERT INTO project_files
                        (build_id, path, version, language, sha256, lines_of_code, author_agent, content, created_at)
                        VALUES (?, ?, 1, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            result.build_id,
                            gf.path,
                            gf.language,
                            gf.sha256,
                            gf.lines_of_code,
                            author_agent,
                            gf.content,
                            now,
                        ),
                    )

            for tk in result.sprint_tickets:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO sdlc_work_items
                    (ticket_id, build_id, ticket_key, title, category, status, priority, story_points,
                     assignee_agent, acceptance_criteria, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        tk.ticket_id,
                        result.build_id,
                        tk.ticket_key,
                        tk.title,
                        tk.category,
                        tk.status,
                        tk.priority,
                        tk.story_points,
                        tk.assignee_agent,
                        tk.acceptance_criteria,
                        now,
                    ),
                )

            for adr in result.adr_records:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO adr_records
                    (adr_id, build_id, adr_number, title, status, context, decision, consequences, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        adr.adr_id,
                        result.build_id,
                        adr.adr_number,
                        adr.title,
                        adr.status,
                        adr.context,
                        adr.decision,
                        adr.consequences,
                        now,
                    ),
                )

            conn.execute(
                "INSERT INTO audit_logs (timestamp, actor, event_type, build_id, summary) VALUES (?, ?, ?, ?, ?)",
                (
                    now,
                    author_agent,
                    "BUILD_COMMITTED",
                    result.build_id,
                    f"Saved `{result.prd.project_name}` ({len(result.files)} files, grade {result.scorecard.grade}, llm={result.llm_provider_used})",
                ),
            )
            conn.commit()

        if result.test_report.self_healed and result.test_report.healing_events:
            ev = result.test_report.healing_events[0]
            self.add_memory(
                build_id=result.build_id,
                agent_name="TesterAgent",
                memory_type="self_healing_lesson",
                title=f"Fixed {ev.fault_type} in {result.prd.project_name}",
                content=f"{ev.fix_applied}. Trace: {ev.error_snippet[:160]}",
                tags=["self-healing", result.prd.package_slug, "pytest"],
                importance=0.96,
            )

    def load_all_builds(self, limit: int = 25) -> list[FactoryBuildResult]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT result_json FROM projects ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        out: list[FactoryBuildResult] = []
        for r in rows:
            try:
                out.append(FactoryBuildResult.model_validate_json(r["result_json"]))
            except Exception:
                continue
        return out

    def add_memory(
        self,
        build_id: str,
        agent_name: str,
        memory_type: str,
        title: str,
        content: str,
        tags: list[str] | None = None,
        importance: float = 0.85,
    ) -> dict[str, Any]:
        mem_id = f"mem_{uuid.uuid4().hex[:8]}"
        now = datetime.now(UTC).isoformat()
        clean_tags = tags or []
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO agent_memories
                (memory_id, build_id, agent_name, memory_type, title, content, tags, importance, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (mem_id, build_id, agent_name, memory_type, title, content, json.dumps(clean_tags), importance, now),
            )
            conn.commit()
        return {
            "memory_id": mem_id,
            "build_id": build_id,
            "agent_name": agent_name,
            "memory_type": memory_type,
            "title": title,
            "content": content,
            "tags": clean_tags,
            "importance": importance,
            "created_at": now,
        }

    def search_memories(self, query: str = "", limit: int = 12) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM agent_memories ORDER BY importance DESC, created_at DESC"
            ).fetchall()

        q_tokens = _tokenize(query)
        scored: list[tuple[float, dict[str, Any]]] = []
        for r in rows:
            tags = json.loads(r["tags"] or "[]")
            item = {
                "memory_id": r["memory_id"],
                "build_id": r["build_id"],
                "agent_name": r["agent_name"],
                "memory_type": r["memory_type"],
                "title": r["title"],
                "content": r["content"],
                "tags": tags,
                "importance": r["importance"],
                "created_at": r["created_at"],
            }
            if not q_tokens:
                scored.append((float(r["importance"]), item))
            else:
                doc_tokens = _tokenize(f"{r['title']} {r['content']} {' '.join(tags)} {r['agent_name']}")
                overlap = len(q_tokens & doc_tokens)
                score = overlap * 1.5 + float(r["importance"]) * 0.25
                item["relevance_score"] = round(score, 2)
                if overlap > 0:
                    scored.append((score, item))

        if q_tokens and not scored:
            # Return top foundational memories if zero lexical overlap
            for r in rows[:limit]:
                scored.append((
                    float(r["importance"]),
                    {
                        "memory_id": r["memory_id"],
                        "build_id": r["build_id"],
                        "agent_name": r["agent_name"],
                        "memory_type": r["memory_type"],
                        "title": r["title"],
                        "content": r["content"],
                        "tags": json.loads(r["tags"] or "[]"),
                        "importance": r["importance"],
                        "created_at": r["created_at"],
                        "relevance_score": round(float(r["importance"]) * 0.25, 2),
                    },
                ))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [pair[1] for pair in scored[:limit]]

    def list_tickets(self, build_id: str) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sdlc_work_items WHERE build_id = ? ORDER BY ticket_key ASC",
                (build_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def upsert_ticket(self, build_id: str, data: dict[str, Any]) -> dict[str, Any]:
        now = datetime.now(UTC).isoformat()
        tid = data.get("ticket_id") or f"tkt_{uuid.uuid4().hex[:8]}"
        with self._lock, self._connect() as conn:
            existing = conn.execute("SELECT * FROM sdlc_work_items WHERE ticket_id = ?", (tid,)).fetchone()
            if existing:
                new_status = data.get("status") or existing["status"]
                new_prio = data.get("priority") or existing["priority"]
                new_title = data.get("title") or existing["title"]
                conn.execute(
                    "UPDATE sdlc_work_items SET title = ?, status = ?, priority = ? WHERE ticket_id = ?",
                    (new_title, new_status, new_prio, tid),
                )
            else:
                cnt = conn.execute(
                    "SELECT COUNT(*) FROM sdlc_work_items WHERE build_id = ?", (build_id,)
                ).fetchone()[0]
                tkey = f"ENG-{101 + int(cnt)}"
                conn.execute(
                    """
                    INSERT INTO sdlc_work_items
                    (ticket_id, build_id, ticket_key, title, category, status, priority,
                     story_points, assignee_agent, acceptance_criteria, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        tid,
                        build_id,
                        tkey,
                        data.get("title", "Custom engineering work item"),
                        data.get("category", "Feature"),
                        data.get("status", "IN_PROGRESS"),
                        data.get("priority", "P1"),
                        int(data.get("story_points", 3)),
                        data.get("assignee_agent", "CoderAgent"),
                        data.get("acceptance_criteria", "Passes ruff check and pytest verification."),
                        now,
                    ),
                )
            conn.commit()
            updated = conn.execute("SELECT * FROM sdlc_work_items WHERE ticket_id = ?", (tid,)).fetchone()
            return dict(updated) if updated else {}

    def list_adrs(self, build_id: str) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM adr_records WHERE build_id = ? ORDER BY adr_number ASC",
                (build_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def save_llm_config(
        self,
        provider_id: str,
        model_name: str = "",
        api_key: str = "",
        base_url: str = "",
        enabled: bool = True,
    ) -> dict[str, Any]:
        now = datetime.now(UTC).isoformat()
        with self._lock, self._connect() as conn:
            existing = conn.execute("SELECT * FROM llm_configs WHERE provider_id = ?", (provider_id,)).fetchone()
            final_key = api_key.strip() if api_key.strip() else (existing["api_key"] if existing else "")
            final_model = model_name.strip() if model_name.strip() else (existing["model_name"] if existing else "")
            final_url = base_url.strip() if base_url.strip() else (existing["base_url"] if existing else "")
            conn.execute(
                """
                INSERT OR REPLACE INTO llm_configs
                (provider_id, model_name, base_url, api_key, enabled, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (provider_id, final_model, final_url, final_key, 1 if enabled else 0, now),
            )
            conn.commit()
        return {
            "provider_id": provider_id,
            "model_name": final_model,
            "base_url": final_url,
            "api_key_configured": bool(final_key),
            "api_key_masked": _mask_secret(final_key),
            "enabled": enabled,
            "updated_at": now,
        }

    def get_llm_configs(self, include_raw_secrets: bool = False) -> dict[str, dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute("SELECT * FROM llm_configs").fetchall()
        out: dict[str, dict[str, Any]] = {}
        for r in rows:
            item = {
                "provider_id": r["provider_id"],
                "model_name": r["model_name"],
                "base_url": r["base_url"],
                "api_key_configured": bool(r["api_key"]),
                "api_key_masked": _mask_secret(r["api_key"]),
                "enabled": bool(r["enabled"]),
                "updated_at": r["updated_at"],
            }
            if include_raw_secrets:
                item["api_key"] = r["api_key"]
            out[r["provider_id"]] = item
        return out

    def add_war_room_message(
        self,
        build_id: str,
        project_name: str,
        agent_id: str,
        agent_name: str,
        role: str,
        department: str,
        avatar: str,
        message: str,
        artifact_badge: str = "",
        channel: str = "general",
        recipient: str = "",
    ) -> dict[str, Any]:
        msg_id = f"msg_{uuid.uuid4().hex[:10]}"
        now = datetime.now(UTC).isoformat()
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO war_room_messages
                (msg_id, build_id, project_name, agent_id, agent_name, role, department, avatar, message, artifact_badge, channel, recipient, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    msg_id,
                    build_id,
                    project_name,
                    agent_id,
                    agent_name,
                    role,
                    department,
                    avatar,
                    message,
                    artifact_badge,
                    channel or "general",
                    recipient or "",
                    now,
                ),
            )
            conn.commit()
        return {
            "msg_id": msg_id,
            "build_id": build_id,
            "project_name": project_name,
            "agent_id": agent_id,
            "agent_name": agent_name,
            "role": role,
            "department": department,
            "avatar": avatar,
            "message": message,
            "artifact_badge": artifact_badge,
            "channel": channel or "general",
            "recipient": recipient or "",
            "created_at": now,
        }

    def list_war_room_messages(
        self,
        build_id: str | None = None,
        channel: str | None = None,
        limit: int = 150,
    ) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            clauses: list[str] = []
            params: list[Any] = []
            if build_id:
                clauses.append("build_id = ?")
                params.append(build_id)
            if channel:
                clauses.append("channel = ?")
                params.append(channel)
            where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
            if build_id or channel:
                rows = conn.execute(
                    f"SELECT * FROM (SELECT * FROM war_room_messages {where_sql} ORDER BY created_at DESC, rowid DESC LIMIT ?) sub ORDER BY created_at ASC, rowid ASC",
                    (*params, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM (SELECT * FROM war_room_messages ORDER BY created_at DESC, rowid DESC LIMIT ?) sub ORDER BY created_at ASC, rowid ASC",
                    (limit,),
                ).fetchall()
            return [dict(r) for r in rows]

    def get_database_overview(self) -> dict[str, Any]:
        with self._lock, self._connect() as conn:
            counts = {
                "projects": conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0],
                "project_files": conn.execute("SELECT COUNT(*) FROM project_files").fetchone()[0],
                "agent_memories": conn.execute("SELECT COUNT(*) FROM agent_memories").fetchone()[0],
                "sdlc_work_items": conn.execute("SELECT COUNT(*) FROM sdlc_work_items").fetchone()[0],
                "adr_records": conn.execute("SELECT COUNT(*) FROM adr_records").fetchone()[0],
                "war_room_messages": conn.execute("SELECT COUNT(*) FROM war_room_messages").fetchone()[0],
                "audit_logs": conn.execute("SELECT COUNT(*) FROM audit_logs").fetchone()[0],
                "llm_configs": conn.execute("SELECT COUNT(*) FROM llm_configs").fetchone()[0],
            }
            recent_logs = [
                dict(r)
                for r in conn.execute(
                    "SELECT * FROM audit_logs ORDER BY log_id DESC LIMIT 15"
                ).fetchall()
            ]
            recent_versions = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT build_id, path, version, author_agent, lines_of_code, sha256, created_at
                    FROM project_files ORDER BY id DESC LIMIT 20
                    """
                ).fetchall()
            ]
        size_kb = round(self.db_path.stat().st_size / 1024.0, 1) if self.db_path.exists() else 0.0
        return {
            "engine": "SQLite 3 (WAL mode)",
            "db_path": str(self.db_path),
            "db_size_kb": size_kb,
            "table_counts": counts,
            "recent_audit_logs": recent_logs,
            "recent_file_versions": recent_versions,
            "recent_memories": self.search_memories("", limit=10),
        }


_DEFAULT_DB: FactoryDatabase | None = None


def get_db() -> FactoryDatabase:
    global _DEFAULT_DB
    if _DEFAULT_DB is None:
        _DEFAULT_DB = FactoryDatabase()
    return _DEFAULT_DB

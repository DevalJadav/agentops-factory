"""Pydantic v2 domain and enterprise SDLC models for AgentOps Software Factory."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class EntityField(BaseModel):
    name: str
    field_type: str
    description: str
    example: Any
    unit: str = ""
    min_value: float | None = None
    max_value: float | None = None


class DomainEntity(BaseModel):
    name: str
    slug: str
    description: str
    fields: list[EntityField]
    primary_metric: str
    metric_label: str = "Domain Score"
    high_threshold: float = 70.0


class EndpointSpec(BaseModel):
    method: str
    path: str
    summary: str
    request_model: str | None = None
    response_summary: str


class PRDSpec(BaseModel):
    project_name: str
    package_slug: str
    tagline: str
    domain_category: str
    target_users: list[str]
    user_stories: list[str]
    entities: list[DomainEntity]
    endpoints: list[EndpointSpec]
    business_rules: list[str]
    slos: dict[str, str]


class ArchitectureSpec(BaseModel):
    layout_tree: list[str]
    mermaid_diagram: str
    tech_stack: dict[str, str]
    design_patterns: list[str]
    threat_model: list[dict[str, str]]
    data_invariants: list[str]


class GeneratedFile(BaseModel):
    path: str
    language: str
    description: str
    lines_of_code: int
    sha256: str
    content: str


class HealingEvent(BaseModel):
    iteration: int
    fault_type: str
    file_path: str
    error_snippet: str
    fix_applied: str
    diff_preview: str


class TestExecutionReport(BaseModel):
    passed: bool
    total_tests: int
    passed_tests: int
    failed_tests: int
    ruff_clean: bool
    duration_ms: float
    pytest_stdout: str
    ruff_stdout: str
    self_healed: bool = False
    healing_events: list[HealingEvent] = Field(default_factory=list)


class SecurityFinding(BaseModel):
    rule_id: str
    severity: str
    category: str
    status: str
    detail: str


class ReadinessScorecard(BaseModel):
    overall_score: int
    grade: str
    security_score: int
    test_score: int
    type_coverage_pct: float
    doc_score: int
    findings: list[SecurityFinding]
    release_approved: bool


class AgentStageTrace(BaseModel):
    stage_id: str
    agent_name: str
    role: str
    status: str
    duration_ms: float
    summary: str
    artifacts_produced: list[str] = Field(default_factory=list)


class SprintTicket(BaseModel):
    ticket_id: str
    ticket_key: str
    title: str
    category: str
    status: str
    priority: str
    story_points: int
    assignee_agent: str
    acceptance_criteria: str


class ADRRecord(BaseModel):
    adr_id: str
    adr_number: str
    title: str
    status: str
    context: str
    decision: str
    consequences: str


class SBOMComponent(BaseModel):
    name: str
    version: str
    purl: str
    license: str
    scope: str


class DORAMetrics(BaseModel):
    deployment_frequency: str
    lead_time_for_changes: str
    change_failure_rate_pct: float
    mttr_minutes: float
    elite_tier: bool


class FounderQuestionOption(BaseModel):
    option_id: str
    label: str
    is_recommended: bool = False
    rationale: str = ""


class FounderQuestion(BaseModel):
    question_id: str
    category: str
    asked_by: str
    asked_by_role: str
    avatar: str
    question: str
    options: list[FounderQuestionOption]
    recommended_option_id: str
    selected_option_id: str | None = None


class AgentDesignSpec(BaseModel):
    app_mode: str = "analytics_dashboard"
    theme_palette: str = "indigo_glass"
    nav_tabs: list[str] = Field(default_factory=list)
    core_modules: list[str] = Field(default_factory=list)
    db_tables: list[dict[str, Any]] = Field(default_factory=list)
    api_contracts: list[dict[str, str]] = Field(default_factory=list)
    founder_decisions: dict[str, str] = Field(default_factory=dict)
    architecture_summary: str = ""
    ux_wireframe_notes: str = ""


class FactoryBuildRequest(BaseModel):
    idea: str = Field(
        default="Build a real-time payment fraud detection and double-entry ledger API with velocity scoring.",
        min_length=5,
        description="Natural-language software product idea or specification",
    )
    blueprint_id: str | None = None
    project_name: str | None = None
    app_archetype: str | None = None
    inject_fault_demo: bool = False
    stack_profile: str = "fastapi-clean-arch"
    tenant_id: str = "starter-free"
    llm_provider: str = "auto"
    llm_model: str | None = None
    api_key: str | None = None
    design_spec: dict[str, Any] | None = None
    founder_decisions: dict[str, str] | None = None


class FactoryBuildResult(BaseModel):
    build_id: str
    created_at: str
    request: FactoryBuildRequest
    prd: PRDSpec
    architecture: ArchitectureSpec
    files: list[GeneratedFile]
    test_report: TestExecutionReport
    scorecard: ReadinessScorecard
    stages: list[AgentStageTrace]
    zip_download_url: str
    live_preview_url: str
    total_loc: int
    total_duration_ms: float
    estimated_cloud_cost_saved_usd: float
    estimated_eng_hours_saved: float
    app_archetype: str = "analytics_dashboard"
    assigned_squad: list[dict[str, str]] = Field(default_factory=list)
    design_spec: dict[str, Any] = Field(default_factory=dict)
    llm_provider_used: str = "local-ast-synthesizer"
    llm_model_used: str = "deterministic-clean-arch-v2"
    live_neural_llm: bool = False
    sprint_tickets: list[SprintTicket] = Field(default_factory=list)
    adr_records: list[ADRRecord] = Field(default_factory=list)
    sbom: list[SBOMComponent] = Field(default_factory=list)
    dora_metrics: DORAMetrics | None = None
    recalled_memories: list[dict[str, Any]] = Field(default_factory=list)


class LaunchProjectSpec(BaseModel):
    project_name: str | None = None
    idea: str = Field(min_length=5)
    await_founder_approval: bool = False


class LaunchBatchRequest(BaseModel):
    projects: list[LaunchProjectSpec] = Field(min_length=1, max_length=5)
    llm_provider: str = "auto"
    run_async: bool = False
    await_founder_approval: bool = False


class ProjectKickoffRequest(BaseModel):
    projects: list[LaunchProjectSpec] = Field(min_length=1, max_length=5)
    llm_provider: str = "auto"
    auto_approve_seconds: int = 180


class FounderAnswerRequest(BaseModel):
    answers: dict[str, str] = Field(default_factory=dict)
    use_recommendations: bool = False
    llm_provider: str = "auto"
    run_async: bool = False


class MidProjectQuestionRequest(BaseModel):
    topic: str = ""
    llm_provider: str = "auto"


class WarRoomChatRequest(BaseModel):
    build_id: str | None = None
    message: str = Field(min_length=2)
    llm_provider: str = "auto"
    channel: str = "general"
    target_agent: str | None = None


class FileEditRequest(BaseModel):
    path: str
    content: str


class TryEndpointRequest(BaseModel):
    method: str = "GET"
    path: str = "/health"
    payload: dict[str, Any] | None = None


class MCPToolCallRequest(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class CopilotRequest(BaseModel):
    instruction: str = Field(min_length=3)
    target_file: str | None = None
    llm_provider: str = "auto"
    api_key: str | None = None


class LLMConfigRequest(BaseModel):
    provider_id: str
    model_name: str = ""
    api_key: str = ""
    base_url: str = ""


class LLMBatchConfigRequest(BaseModel):
    configs: list[LLMConfigRequest] = Field(min_length=1)


class MemoryCreateRequest(BaseModel):
    agent_name: str = "StaffEngineer"
    memory_type: str = "architecture_pattern"
    title: str = Field(min_length=3)
    content: str = Field(min_length=5)
    tags: list[str] = Field(default_factory=list)


class TicketUpdateRequest(BaseModel):
    ticket_id: str | None = None
    title: str | None = None
    status: str = "DONE"
    priority: str = "P1"
    category: str = "Feature"
    story_points: int = 3
    assignee_agent: str = "CoderAgent"
    acceptance_criteria: str = "Passes ruff check and pytest verification."


class ProjectImportRequest(BaseModel):
    project_name: str = Field(min_length=2)
    description: str = "Imported existing codebase"
    files: dict[str, str]


class BlueprintSpec(BaseModel):
    blueprint_id: str
    name: str
    project_name: str
    package_slug: str
    tagline: str
    domain_category: str
    default_idea: str
    target_users: list[str]
    user_stories: list[str]
    entity: DomainEntity
    business_rules: list[str]
    seed_records: list[dict[str, Any]]
    scoring_mode: str
    simulation_presets: list[dict[str, Any]]
    accent_color: str = "#6366f1"

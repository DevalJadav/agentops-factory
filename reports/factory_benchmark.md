# AgentOps Enterprise Software Factory — 20-Case Benchmark Report

- **Pass Rate:** 20/20 (100.0%)
- **Mandatory Owner API Cost:** $0.00
- **Total Execution Time:** 35747.27 ms

| Case | Category | Test Name | Status | Detail |
|---|---|---|---|---|
| `FAC-01` | Blueprint Synthesis | 12-file repo + SQLite + pytest gate: SentinelPay | **PASS** | files=14, loc=1043, pytest=6/6, ruff=True |
| `FAC-02` | Blueprint Synthesis | 12-file repo + SQLite + pytest gate: MediPulse | **PASS** | files=14, loc=1043, pytest=6/6, ruff=True |
| `FAC-03` | Blueprint Synthesis | 12-file repo + SQLite + pytest gate: QuantGrid | **PASS** | files=14, loc=1044, pytest=6/6, ruff=True |
| `FAC-04` | Blueprint Synthesis | 12-file repo + SQLite + pytest gate: ShieldGate | **PASS** | files=14, loc=1043, pytest=6/6, ruff=True |
| `FAC-05` | Blueprint Synthesis | 12-file repo + SQLite + pytest gate: AeroDispatch | **PASS** | files=14, loc=1043, pytest=6/6, ruff=True |
| `FAC-06` | NLP Synthesis | Custom crypto arbitrage prompt -> tested SQLite microservice | **PASS** | project=NovaArbitrage, pkg=novaarbitrage, pytest=6/6 |
| `FAC-07` | Self-Healing Loop | Fault injection -> failing pytest -> automated AST patch -> green | **PASS** | self_healed=True, events=1, final_pass=True |
| `FAC-08` | SecOps AST Gate | Detects & blocks dangerous eval() primitive via Python AST | **PASS** | score=77, approved=False |
| `FAC-09` | SecOps AST Gate | Approves clean repo with >= 95 score and A+ grade | **PASS** | score=99, grade=A+, type_cov=100.0% |
| `FAC-10` | Live Runtime | Dynamic TestClient GET /api/items returns SQLite-seeded records | **PASS** | status=200, items=4 |
| `FAC-11` | Live Runtime | POST /api/items evaluates risk & persists across SQLite reload | **PASS** | status=200, persisted=True |
| `FAC-12` | Live Edit & Sim | Policy simulation endpoint + live file edit & sandbox re-test | **PASS** | sim_status=200, post_edit_pytest=6/6 |
| `FAC-13` | MCP Tool Hub | 12-tool catalog + synthesize_prd_spec & design_clean_architecture | **PASS** | tools=12, endpoints=5 |
| `FAC-14` | MCP Tool Hub | self_heal diff + SQL migration/ADR generator + ROI tool | **PASS** | repaired=True, sql_ddl=True, cogs=$0.0 |
| `FAC-15` | Artifact Bundle | Verify .zip archive contains all 14 files incl. SQL, business plan & ADR | **PASS** | zip_entries=14, archive=bld_248043e5_sentinel_pay.zip |
| `FAC-16` | SQLite DB Vault | Persisted builds, v1/v2 file history, 6 tickets & 2 ADRs | **PASS** | projects=7, versions=2, tickets=6, adrs=2 |
| `FAC-17` | Semantic Memory | Persist engineering lesson & retrieve top-1 via keyword TF-IDF | **PASS** | matches=1, top=Enforce HMAC Webhook Signatures |
| `FAC-18` | Project Import | Import external codebase -> ruff + pytest + AST + SBOM audit | **PASS** | files=5, pytest=1/1, score=100 |
| `FAC-19` | AI Co-Pilot | Natural-language Co-Pilot adds /api/version -> v2 DB + 6/6 pytest | **PASS** | endpoint_status=200, file_versions=2, pytest=6/6 |
| `FAC-20` | LLM Hub & SDLC | 6 LLM providers catalog + CycloneDX SBOM + DORA Elite metrics | **PASS** | providers=8, sbom_pkgs=8, dora_elite=True |

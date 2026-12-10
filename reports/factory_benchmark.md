# AgentOps Software Factory — 15-Case Benchmark Report

- **Pass Rate:** 15/15 (100.0%)
- **Mandatory Owner API Cost:** $0.00
- **Total Execution Time:** 24616.45 ms

| Case | Category | Test Name | Status | Detail |
|---|---|---|---|---|
| `FAC-01` | Blueprint Synthesis | Full 6-agent build & pytest gate: SentinelPay | **PASS** | files=9, loc=478, pytest=6/6, ruff=True |
| `FAC-02` | Blueprint Synthesis | Full 6-agent build & pytest gate: MediPulse | **PASS** | files=9, loc=478, pytest=6/6, ruff=True |
| `FAC-03` | Blueprint Synthesis | Full 6-agent build & pytest gate: QuantGrid | **PASS** | files=9, loc=479, pytest=6/6, ruff=True |
| `FAC-04` | Blueprint Synthesis | Full 6-agent build & pytest gate: ShieldGate | **PASS** | files=9, loc=478, pytest=6/6, ruff=True |
| `FAC-05` | Blueprint Synthesis | Full 6-agent build & pytest gate: AeroDispatch | **PASS** | files=9, loc=478, pytest=6/6, ruff=True |
| `FAC-06` | NLP Synthesis | Custom crypto arbitrage prompt -> tested microservice | **PASS** | project=NovaArbitrage, pkg=novaarbitrage, pytest=6/6 |
| `FAC-07` | Self-Healing Loop | Fault injection -> failing pytest -> automated AST/polarity patch -> green | **PASS** | self_healed=True, events=1, final_pass=True |
| `FAC-08` | SecOps AST Gate | Detects & blocks dangerous eval() primitive via Python AST | **PASS** | score=77, approved=False |
| `FAC-09` | SecOps AST Gate | Approves clean repo with >= 95 score and A+ grade | **PASS** | score=100, grade=A+, type_cov=100.0% |
| `FAC-10` | Live Runtime | Dynamic TestClient GET /api/items returns seeded domain records | **PASS** | status=200, items=3 |
| `FAC-11` | Live Runtime | Dynamic TestClient POST /api/items evaluates & persists high-risk score | **PASS** | status=200, score=91.97 |
| `FAC-12` | Live Edit & Sim | Policy simulation endpoint + live file edit & sandbox re-test | **PASS** | sim_status=200, post_edit_pytest=6/6 |
| `FAC-13` | MCP Tool Hub | 8-tool catalog + synthesize_prd_spec & design_clean_architecture | **PASS** | tools=8, endpoints=5 |
| `FAC-14` | MCP Tool Hub | self_heal_code_fault diff + zero-COGS build economics ROI tool | **PASS** | repaired=True, cogs=$0.0 |
| `FAC-15` | Artifact Bundle | Verify exported .zip archive contains all 9 clean project files | **PASS** | zip_entries=9, archive=bld_44d22359_sentinel_pay.zip |

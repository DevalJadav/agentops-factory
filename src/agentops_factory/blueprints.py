"""Industry blueprints and dynamic natural-language domain synthesizer."""

from __future__ import annotations

import re

from agentops_factory.models import BlueprintSpec, DomainEntity, EntityField


def _slugify(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", name.strip().lower()).strip("_")
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"app_{cleaned}" if cleaned else "generated_service"
    return cleaned[:32]


BLUEPRINTS: dict[str, BlueprintSpec] = {
    "fintech-fraud-ledger": BlueprintSpec(
        blueprint_id="fintech-fraud-ledger",
        name="FinTech Fraud & Double-Entry Ledger",
        project_name="SentinelPay",
        package_slug="sentinel_pay",
        tagline="Real-Time Payment Fraud Scoring & Double-Entry Ledger API",
        domain_category="FinTech & Risk Infrastructure",
        default_idea=(
            "Build SentinelPay: a real-time payment fraud detection and double-entry ledger API "
            "that scores transaction velocity, geo-mismatch, device trust, and high-value exposure."
        ),
        target_users=["Payment Risk Analysts", "FinTech Backend Engineers", "Compliance Officers"],
        user_stories=[
            "As a risk analyst, I want every inbound card or wire transfer scored under 20ms so fraudulent payments are blocked before settlement.",
            "As an auditor, I want immutable ledger records and deterministic risk reasons for every flagged payment.",
            "As a VP of Risk, I want scenario simulation to tune block thresholds before rolling out policy updates.",
        ],
        entity=DomainEntity(
            name="PaymentTransaction",
            slug="transaction",
            description="Inbound payment event evaluated for velocity, geo-anomaly, and amount risk.",
            primary_metric="risk_score",
            metric_label="Fraud Risk Score (0-100)",
            high_threshold=70.0,
            fields=[
                EntityField(
                    name="account_id",
                    field_type="str",
                    description="Originating customer or wallet identifier",
                    example="acct_eu_9914",
                ),
                EntityField(
                    name="amount_usd",
                    field_type="float",
                    description="Transaction amount normalized to USD",
                    example=14850.0,
                    unit="USD",
                    min_value=0.0,
                    max_value=500000.0,
                ),
                EntityField(
                    name="velocity_1h",
                    field_type="int",
                    description="Number of transactions on this card/wallet in the last 60 minutes",
                    example=9,
                    unit="tx/hr",
                    min_value=0.0,
                    max_value=200.0,
                ),
                EntityField(
                    name="geo_mismatch_km",
                    field_type="float",
                    description="Distance delta between billing country IP and last verified login",
                    example=4200.0,
                    unit="km",
                    min_value=0.0,
                    max_value=20000.0,
                ),
                EntityField(
                    name="device_trust",
                    field_type="float",
                    description="Normalized device fingerprint reputation score (0=untrusted, 100=hardware-bound)",
                    example=22.0,
                    unit="pts",
                    min_value=0.0,
                    max_value=100.0,
                ),
            ],
        ),
        business_rules=[
            "Deterministic fraud risk combines amount magnitude, 1-hour velocity burst, geo-distance delta, and inverse device trust.",
            "Transactions with risk_score >= 70.0 trigger BLOCK_AND_REVIEW status and double-entry quarantine hold.",
            "Zero negative amounts permitted; all ledger evaluations record auditable factor breakdown.",
        ],
        seed_records=[
            {
                "account_id": "acct_uk_4410",
                "amount_usd": 18900.0,
                "velocity_1h": 11,
                "geo_mismatch_km": 6800.0,
                "device_trust": 18.0,
                "label": "Cross-border wire burst on new emulator",
            },
            {
                "account_id": "acct_us_1082",
                "amount_usd": 420.0,
                "velocity_1h": 2,
                "geo_mismatch_km": 14.0,
                "device_trust": 94.0,
                "label": "Verified SaaS monthly subscription renewal",
            },
            {
                "account_id": "acct_sg_7721",
                "amount_usd": 7400.0,
                "velocity_1h": 6,
                "geo_mismatch_km": 2100.0,
                "device_trust": 41.0,
                "label": "APAC supplier invoice from unrecognized subnet",
            },
        ],
        scoring_mode="weighted_risk",
        simulation_presets=[
            {"name": "Velocity Attack Spike", "intensity_multiplier": 1.65, "threshold": 65.0},
            {"name": "Strict KYC Policy", "intensity_multiplier": 1.2, "threshold": 55.0},
        ],
        accent_color="#6366f1",
    ),
    "healthcare-fhir-triage": BlueprintSpec(
        blueprint_id="healthcare-fhir-triage",
        name="Clinical FHIR Vitals & Triage Queue",
        project_name="MediPulse",
        package_slug="medipulse_triage",
        tagline="Clinical Triage, NEWS2 Early Warning & FHIR Queue Service",
        domain_category="Healthcare & Clinical Ops",
        default_idea=(
            "Build MediPulse: a clinical FHIR vital-sign triage and early-warning microservice "
            "that computes patient NEWS2 acuity scores, prioritizes ED beds, and flags sepsis alerts."
        ),
        target_users=["Emergency Charge Nurses", "Hospitalists", "Clinical Informatics Teams"],
        user_stories=[
            "As a triage nurse, I want instant NEWS2 early warning scores from SpO2, heart rate, temperature, and systolic BP.",
            "As an ICU coordinator, I want high-acuity patients automatically surfaced at the top of the dispatch queue.",
            "As a medical director, I want surge capacity simulations during winter respiratory peaks.",
        ],
        entity=DomainEntity(
            name="PatientVitals",
            slug="patient_case",
            description="FHIR-aligned patient intake and vital sign telemetry observation.",
            primary_metric="acuity_score",
            metric_label="Clinical Acuity Score (0-100)",
            high_threshold=68.0,
            fields=[
                EntityField(
                    name="patient_mrn",
                    field_type="str",
                    description="Anonymized FHIR Medical Record Number",
                    example="FHIR-88342",
                ),
                EntityField(
                    name="heart_rate_bpm",
                    field_type="float",
                    description="Resting heart rate in beats per minute",
                    example=126.0,
                    unit="bpm",
                    min_value=25.0,
                    max_value=230.0,
                ),
                EntityField(
                    name="spo2_pct",
                    field_type="float",
                    description="Peripheral oxygen saturation percentage",
                    example=89.0,
                    unit="%",
                    min_value=50.0,
                    max_value=100.0,
                ),
                EntityField(
                    name="temp_celsius",
                    field_type="float",
                    description="Core body temperature in degrees Celsius",
                    example=39.4,
                    unit="°C",
                    min_value=32.0,
                    max_value=43.0,
                ),
                EntityField(
                    name="systolic_bp",
                    field_type="float",
                    description="Systolic blood pressure in mmHg",
                    example=88.0,
                    unit="mmHg",
                    min_value=50.0,
                    max_value=250.0,
                ),
            ],
        ),
        business_rules=[
            "Acuity increases nonlinearly with hypoxia (SpO2 < 94%), tachycardia (>110 bpm), pyrexia (>38.5°C), or hypotension (<95 mmHg).",
            "Acuity score >= 68.0 dispatches an immediate STAT Rapid-Response & ICU isolation flag.",
            "All patient telemetry records include non-blocking recommendation actions for nurse sign-off.",
        ],
        seed_records=[
            {
                "patient_mrn": "FHIR-40192",
                "heart_rate_bpm": 128.0,
                "spo2_pct": 88.5,
                "temp_celsius": 39.6,
                "systolic_bp": 86.0,
                "label": "Suspected septic shock intake — Bay 4",
            },
            {
                "patient_mrn": "FHIR-40210",
                "heart_rate_bpm": 76.0,
                "spo2_pct": 98.0,
                "temp_celsius": 36.8,
                "systolic_bp": 118.0,
                "label": "Post-op observation stable baseline",
            },
            {
                "patient_mrn": "FHIR-40275",
                "heart_rate_bpm": 108.0,
                "spo2_pct": 92.0,
                "temp_celsius": 38.4,
                "systolic_bp": 102.0,
                "label": "Acute respiratory distress — Pediatric ED",
            },
        ],
        scoring_mode="clinical_acuity",
        simulation_presets=[
            {"name": "Flu Surge +35% Stress", "intensity_multiplier": 1.35, "threshold": 60.0},
            {"name": "ICU Early Warning", "intensity_multiplier": 1.15, "threshold": 55.0},
        ],
        accent_color="#10b981",
    ),
    "supply-chain-pricing": BlueprintSpec(
        blueprint_id="supply-chain-pricing",
        name="Supply Chain & Dynamic Pricing Engine",
        project_name="QuantGrid",
        package_slug="quantgrid_pricing",
        tagline="Autonomous Inventory Reorder & Dynamic Margin Pricing Engine",
        domain_category="Retail & Supply Chain AI",
        default_idea=(
            "Build QuantGrid: an autonomous supply chain inventory reorder and dynamic surge pricing "
            "engine balancing stockout risk, lead times, and elasticity-protected gross margin."
        ),
        target_users=["Category Pricing Managers", "Supply Chain Planners", "ERP Integrators"],
        user_stories=[
            "As a supply planner, I want stockout risk computed from days-of-cover vs supplier lead time.",
            "As a pricing strategist, I want automated margin guardrails so scarcity never leaves money on the table.",
            "As an ops director, I want supplier delay stress-testing across top SKUs.",
        ],
        entity=DomainEntity(
            name="SkuInventory",
            slug="sku_policy",
            description="Warehouse SKU stock posture, supplier lead time, and price elasticity record.",
            primary_metric="urgency_score",
            metric_label="Reorder & Pricing Urgency (0-100)",
            high_threshold=65.0,
            fields=[
                EntityField(
                    name="sku_code",
                    field_type="str",
                    description="Global Stock Keeping Unit identifier",
                    example="SKU-GPU-H200",
                ),
                EntityField(
                    name="units_on_hand",
                    field_type="int",
                    description="Sellable inventory units across regional fulfillment hubs",
                    example=42,
                    unit="units",
                    min_value=0.0,
                    max_value=100000.0,
                ),
                EntityField(
                    name="daily_demand",
                    field_type="float",
                    description="Trailing 14-day smoothed daily unit velocity",
                    example=14.5,
                    unit="units/day",
                    min_value=0.1,
                    max_value=10000.0,
                ),
                EntityField(
                    name="lead_time_days",
                    field_type="int",
                    description="Confirmed supplier replenishment transit duration",
                    example=11,
                    unit="days",
                    min_value=1.0,
                    max_value=120.0,
                ),
                EntityField(
                    name="margin_pct",
                    field_type="float",
                    description="Current gross contribution margin percentage",
                    example=24.0,
                    unit="%",
                    min_value=1.0,
                    max_value=95.0,
                ),
            ],
        ),
        business_rules=[
            "Urgency spikes when days-of-cover (units_on_hand / daily_demand) drops below supplier lead_time_days.",
            "Urgency >= 65.0 triggers an automated Purchase Order draft plus +8% scarcity price uplift.",
            "Healthy stock cover keeps competitive base pricing to accelerate inventory turns.",
        ],
        seed_records=[
            {
                "sku_code": "SKU-AI-RACK-09",
                "units_on_hand": 36,
                "daily_demand": 12.0,
                "lead_time_days": 14,
                "margin_pct": 21.5,
                "label": "High-velocity server chassis under Shenzhen delay",
            },
            {
                "sku_code": "SKU-CBL-USBC4",
                "units_on_hand": 4200,
                "daily_demand": 65.0,
                "lead_time_days": 7,
                "margin_pct": 48.0,
                "label": "High-buffer commodity accessory line",
            },
            {
                "sku_code": "SKU-LFP-CELL",
                "units_on_hand": 180,
                "daily_demand": 22.0,
                "lead_time_days": 10,
                "margin_pct": 28.0,
                "label": "EV battery pack module nearing reorder point",
            },
        ],
        scoring_mode="supply_urgency",
        simulation_presets=[
            {"name": "Port Congestion +45%", "intensity_multiplier": 1.45, "threshold": 60.0},
            {"name": "Holiday Peak Demand", "intensity_multiplier": 1.75, "threshold": 65.0},
        ],
        accent_color="#f59e0b",
    ),
    "ai-prompt-firewall": BlueprintSpec(
        blueprint_id="ai-prompt-firewall",
        name="Enterprise LLM Prompt Firewall",
        project_name="ShieldGate",
        package_slug="shieldgate_waf",
        tagline="LLM Prompt-Injection Firewall, PII Guard & Token Quota Gateway",
        domain_category="AI Security & Governance",
        default_idea=(
            "Build ShieldGate: an enterprise AI gateway and prompt-injection firewall that inspects "
            "prompt payloads for jailbreak patterns, PII leakage, token bombs, and tenant budget caps."
        ),
        target_users=["AI Platform Architects", "CISO SecOps Teams", "Compliance Leaders"],
        user_stories=[
            "As an AI security engineer, I want every prompt scored for jailbreak entropy and PII before hitting external LLMs.",
            "As a FinOps lead, I want per-tenant token spikes blocked before runaway loops inflate API bills.",
            "As a red-team tester, I want stress simulations across adversarial prompt signatures.",
        ],
        entity=DomainEntity(
            name="PromptInspection",
            slug="prompt_event",
            description="Inbound LLM inference gateway request inspected for security and cost policy.",
            primary_metric="threat_score",
            metric_label="Injection & Leakage Threat (0-100)",
            high_threshold=65.0,
            fields=[
                EntityField(
                    name="tenant_slug",
                    field_type="str",
                    description="Enterprise workspace tenant identifier",
                    example="org_finserv_prod",
                ),
                EntityField(
                    name="token_count",
                    field_type="int",
                    description="Total input + requested max output token budget",
                    example=14800,
                    unit="tokens",
                    min_value=1.0,
                    max_value=200000.0,
                ),
                EntityField(
                    name="injection_hits",
                    field_type="int",
                    description="Matched adversarial override / system-prompt leak regex hits",
                    example=3,
                    unit="matches",
                    min_value=0.0,
                    max_value=50.0,
                ),
                EntityField(
                    name="pii_entities",
                    field_type="int",
                    description="Detected unredacted SSN, IBAN, or API secret entities",
                    example=2,
                    unit="entities",
                    min_value=0.0,
                    max_value=50.0,
                ),
                EntityField(
                    name="budget_used_pct",
                    field_type="float",
                    description="Monthly tenant AI spend quota consumed",
                    example=88.0,
                    unit="%",
                    min_value=0.0,
                    max_value=200.0,
                ),
            ],
        ),
        business_rules=[
            "Threat score penalizes adversarial injection signature hits, unredacted PII count, token bombs, and quota saturation.",
            "Any request with threat_score >= 65.0 is quarantined and masked before model routing.",
            "Safe prompts route to lowest-cost cached inference lane.",
        ],
        seed_records=[
            {
                "tenant_slug": "org_retail_bot",
                "token_count": 24500,
                "injection_hits": 4,
                "pii_entities": 2,
                "budget_used_pct": 91.0,
                "label": "Multi-turn system prompt extraction + IBAN attempt",
            },
            {
                "tenant_slug": "org_docs_copilot",
                "token_count": 1150,
                "injection_hits": 0,
                "pii_entities": 0,
                "budget_used_pct": 34.0,
                "label": "Clean internal KB summarization call",
            },
            {
                "tenant_slug": "org_support_tier2",
                "token_count": 9800,
                "injection_hits": 1,
                "pii_entities": 3,
                "budget_used_pct": 72.0,
                "label": "Customer transcript containing unmasked card tokens",
            },
        ],
        scoring_mode="security_threat",
        simulation_presets=[
            {"name": "Red-Team Jailbreak Wave", "intensity_multiplier": 1.6, "threshold": 60.0},
            {"name": "Zero-Trust PII Policy", "intensity_multiplier": 1.3, "threshold": 50.0},
        ],
        accent_color="#ec4899",
    ),
    "fleet-telemetry-dispatch": BlueprintSpec(
        blueprint_id="fleet-telemetry-dispatch",
        name="Autonomous Drone & EV Fleet Ops",
        project_name="AeroDispatch",
        package_slug="aerodispatch_ops",
        tagline="Autonomous Drone & EV Fleet Telemetry, Battery & Dispatch Optimizer",
        domain_category="Mobility & IoT Robotics",
        default_idea=(
            "Build AeroDispatch: an autonomous drone and EV delivery fleet telemetry microservice "
            "tracking state-of-charge, wind/thermal load, mission distance, and preventative maintenance."
        ),
        target_users=["Fleet Dispatch Controllers", "Robotics Reliability Engineers", "Logistics Leads"],
        user_stories=[
            "As a flight controller, I want real-time battery reserve and thermal risk computed before assigning a route.",
            "As a maintenance lead, I want degraded vehicles grounded automatically when mission failure risk exceeds thresholds.",
            "As an ops manager, I want headwind storm stress simulations across active hubs.",
        ],
        entity=DomainEntity(
            name="VehicleTelemetry",
            slug="fleet_unit",
            description="Live edge telemetry ping from an autonomous drone or commercial EV.",
            primary_metric="dispatch_risk",
            metric_label="Mission & Battery Risk (0-100)",
            high_threshold=66.0,
            fields=[
                EntityField(
                    name="vehicle_id",
                    field_type="str",
                    description="Unique autonomous asset tail/VIN identifier",
                    example="DRN-LON-204",
                ),
                EntityField(
                    name="battery_soc_pct",
                    field_type="float",
                    description="Remaining battery State of Charge percentage",
                    example=24.0,
                    unit="%",
                    min_value=0.0,
                    max_value=100.0,
                ),
                EntityField(
                    name="route_km",
                    field_type="float",
                    description="Remaining distance on assigned delivery leg",
                    example=38.0,
                    unit="km",
                    min_value=0.0,
                    max_value=600.0,
                ),
                EntityField(
                    name="motor_temp_c",
                    field_type="float",
                    description="Peak inverter / rotor stator temperature in Celsius",
                    example=89.0,
                    unit="°C",
                    min_value=10.0,
                    max_value=140.0,
                ),
                EntityField(
                    name="payload_kg",
                    field_type="float",
                    description="Current carried cargo weight in kilograms",
                    example=11.5,
                    unit="kg",
                    min_value=0.0,
                    max_value=1500.0,
                ),
            ],
        ),
        business_rules=[
            "Mission risk escalates sharply when battery SoC falls below 30%, motor temp exceeds 80°C, or route_km stretches remaining range.",
            "Units with dispatch_risk >= 66.0 are routed to nearest fast-charge / swap pad instead of new cargo.",
            "Clean telemetry unlocks high-priority autonomous leg assignment.",
        ],
        seed_records=[
            {
                "vehicle_id": "DRN-LON-088",
                "battery_soc_pct": 19.0,
                "route_km": 42.0,
                "motor_temp_c": 91.5,
                "payload_kg": 12.0,
                "label": "Heavy medical courier against 28kt headwind",
            },
            {
                "vehicle_id": "EV-MAN-312",
                "battery_soc_pct": 86.0,
                "route_km": 18.0,
                "motor_temp_c": 46.0,
                "payload_kg": 4.5,
                "label": "Freshly charged hub shuttle on standby",
            },
            {
                "vehicle_id": "DRN-BHX-119",
                "battery_soc_pct": 38.0,
                "route_km": 31.0,
                "motor_temp_c": 77.0,
                "payload_kg": 9.0,
                "label": "Mid-route battery thermal watch unit",
            },
        ],
        scoring_mode="fleet_risk",
        simulation_presets=[
            {"name": "Winter Cold + Headwind", "intensity_multiplier": 1.45, "threshold": 60.0},
            {"name": "Express Surge Window", "intensity_multiplier": 1.25, "threshold": 66.0},
        ],
        accent_color="#06b6d4",
    ),
}


def list_blueprints() -> list[BlueprintSpec]:
    return list(BLUEPRINTS.values())


def _derive_custom_project_name(idea: str) -> tuple[str, str]:
    # Try to pick a clean CamelCase or hyphenated product title from user idea
    quoted = re.search(
        r"(?i:build|create|make|design)\s+(?:(?:a|an|the)\s+)?([A-Z][a-zA-Z0-9]+)\b",
        idea,
    )
    if quoted:
        name = quoted.group(1)
        return name, _slugify(name)
    words = [w for w in re.findall(r"[a-zA-Z]+", idea) if len(w) > 3 and w.lower() not in {
        "build", "create", "make", "software", "platform", "application", "system", "with",
        "that", "using", "real", "time", "engine", "service", "this", "need", "want",
    }]
    top = words[:2] if words else ["Nova", "Core"]
    title = "".join(w.capitalize() for w in top) + "AI"
    return title[:24], _slugify(title)


def extract_blueprint_from_idea(
    idea: str,
    blueprint_id: str | None = None,
    project_name: str | None = None,
) -> BlueprintSpec:
    """Resolve an explicit blueprint OR dynamically synthesize a tailored domain spec from natural language."""
    if blueprint_id and blueprint_id in BLUEPRINTS:
        bp = BLUEPRINTS[blueprint_id].model_copy(deep=True)
        if project_name and project_name.strip():
            bp.project_name = project_name.strip()
            bp.package_slug = _slugify(project_name)
        return bp

    lower = idea.lower()

    # Keyword routing to curated domain templates when user writes domain-matching prompt
    if any(k in lower for k in ["fraud", "ledger", "payment", "double-entry", "chargeback"]):
        base = BLUEPRINTS["fintech-fraud-ledger"].model_copy(deep=True)
    elif any(k in lower for k in ["fhir", "triage", "patient", "clinical", "vitals", "sepsis", "hospital"]):
        base = BLUEPRINTS["healthcare-fhir-triage"].model_copy(deep=True)
    elif any(k in lower for k in ["inventory", "reorder", "sku", "pricing", "warehouse", "supply chain"]):
        base = BLUEPRINTS["supply-chain-pricing"].model_copy(deep=True)
    elif any(k in lower for k in ["firewall", "jailbreak", "prompt injection", "pii", "token quota"]):
        base = BLUEPRINTS["ai-prompt-firewall"].model_copy(deep=True)
    elif any(k in lower for k in ["drone", "fleet", "vehicle", "battery", "telemetry", "dispatch"]):
        base = BLUEPRINTS["fleet-telemetry-dispatch"].model_copy(deep=True)
    elif any(k in lower for k in ["crypto", "arbitrage", "trading", "defi", "portfolio", "exchange"]):
        auto_name, auto_slug = _derive_custom_project_name(idea)
        pname = project_name.strip() if project_name and project_name.strip() else auto_name
        base = BlueprintSpec(
            blueprint_id="custom-crypto-quant",
            name="Custom Quant & Crypto Arbitrage",
            project_name=pname,
            package_slug=_slugify(pname),
            tagline=f"{pname} — Cross-Exchange Liquidity, Spread & Slippage Signal Engine",
            domain_category="Quant Trading & Digital Assets",
            default_idea=idea,
            target_users=["Quant Researchers", "Portfolio Risk Managers", "Execution Bots"],
            user_stories=[
                f"As a quant trader, I want real-time spread & slippage efficiency scored for {pname}.",
                "As a risk officer, I want thin-orderbook trades automatically throttled above risk limits.",
                "As a strategist, I want volatility shock simulations across active pairs.",
            ],
            entity=DomainEntity(
                name="MarketSignal",
                slug="signal_order",
                description="Cross-venue order execution signal evaluated for alpha, spread, and slippage risk.",
                primary_metric="signal_risk",
                metric_label="Execution Risk & Exposure (0-100)",
                high_threshold=65.0,
                fields=[
                    EntityField(name="pair_symbol", field_type="str", description="Trading pair", example="BTC-USDC"),
                    EntityField(name="spread_bps", field_type="float", description="Cross-exchange spread in basis points", example=42.5, unit="bps", min_value=0.0, max_value=1000.0),
                    EntityField(name="order_notional_usd", field_type="float", description="Proposed order size in USD", example=85000.0, unit="USD", min_value=10.0, max_value=5000000.0),
                    EntityField(name="slippage_bps", field_type="float", description="Estimated L2 depth slippage", example=18.2, unit="bps", min_value=0.0, max_value=500.0),
                    EntityField(name="volatility_24h_pct", field_type="float", description="24h realized volatility", example=9.4, unit="%", min_value=0.0, max_value=100.0),
                ],
            ),
            business_rules=[
                "Execution risk combines volatility regime, orderbook slippage ratio, and spread inversion pressure.",
                "Orders with signal_risk >= 65.0 split into TWAP slices or hold execution.",
            ],
            seed_records=[
                {"pair_symbol": "SOL-USDC", "spread_bps": 48.0, "order_notional_usd": 120000.0, "slippage_bps": 24.5, "volatility_24h_pct": 12.8, "label": "High-vol breakout spread capture"},
                {"pair_symbol": "BTC-USDC", "spread_bps": 6.5, "order_notional_usd": 25000.0, "slippage_bps": 2.1, "volatility_24h_pct": 2.4, "label": "Deep institutional liquidity baseline"},
            ],
            scoring_mode="weighted_risk",
            simulation_presets=[
                {"name": "Flash Crash Volatility", "intensity_multiplier": 1.6, "threshold": 60.0},
                {"name": "Conservative TWAP Guard", "intensity_multiplier": 1.25, "threshold": 55.0},
            ],
            accent_color="#8b5cf6",
        )
    elif any(k in lower for k in ["churn", "crm", "customer", "saas", "subscription", "retention", "billing"]):
        auto_name, auto_slug = _derive_custom_project_name(idea)
        pname = project_name.strip() if project_name and project_name.strip() else auto_name
        base = BlueprintSpec(
            blueprint_id="custom-saas-retention",
            name="Custom SaaS Revenue & Churn Ops",
            project_name=pname,
            package_slug=_slugify(pname),
            tagline=f"{pname} — Account Health, NRR Expansion & Churn Intervention Platform",
            domain_category="B2B SaaS Revenue Ops",
            default_idea=idea,
            target_users=["Customer Success Directors", "RevOps Analysts", "Account Executives"],
            user_stories=[
                f"As a CSM, I want automated churn risk scoring inside {pname} before renewal dates.",
                "As a CRO, I want ARR at risk quantified across enterprise cohorts.",
            ],
            entity=DomainEntity(
                name="AccountHealth",
                slug="account_record",
                description="B2B SaaS subscription account telemetry and renewal risk record.",
                primary_metric="churn_risk",
                metric_label="Churn Risk Score (0-100)",
                high_threshold=65.0,
                fields=[
                    EntityField(name="company_name", field_type="str", description="Customer organization name", example="Acme Cloud Ltd"),
                    EntityField(name="arr_usd", field_type="float", description="Annual Recurring Revenue in USD", example=48000.0, unit="USD", min_value=0.0, max_value=2000000.0),
                    EntityField(name="days_to_renewal", field_type="int", description="Days until contract renewal", example=24, unit="days", min_value=1.0, max_value=365.0),
                    EntityField(name="support_tickets_30d", field_type="int", description="Escalated support tickets in trailing 30 days", example=7, unit="tickets", min_value=0.0, max_value=100.0),
                    EntityField(name="seat_utilization_pct", field_type="float", description="Active licensed seat adoption", example=32.0, unit="%", min_value=0.0, max_value=100.0),
                ],
            ),
            business_rules=[
                "Churn risk increases with ticket escalation spikes, low seat adoption (<45%), and imminent renewal windows.",
                "Accounts scoring >= 65.0 trigger executive QBR save playbook.",
            ],
            seed_records=[
                {"company_name": "Northstar Logistics", "arr_usd": 72000.0, "days_to_renewal": 19, "support_tickets_30d": 9, "seat_utilization_pct": 28.0, "label": "Enterprise tier low onboarding engagement"},
                {"company_name": "Vertex BioLabs", "arr_usd": 36000.0, "days_to_renewal": 140, "support_tickets_30d": 1, "seat_utilization_pct": 91.0, "label": "High-adoption expansion candidate"},
            ],
            scoring_mode="weighted_risk",
            simulation_presets=[
                {"name": "Budget Freeze Stress", "intensity_multiplier": 1.4, "threshold": 60.0},
            ],
            accent_color="#14b8a6",
        )
    else:
        auto_name, auto_slug = _derive_custom_project_name(idea)
        pname = project_name.strip() if project_name and project_name.strip() else auto_name
        clean_tagline = idea.strip().split("\n")[0][:110]
        base = BlueprintSpec(
            blueprint_id="custom-synthesizer",
            name="Custom Natural-Language Architecture",
            project_name=pname,
            package_slug=_slugify(pname),
            tagline=f"{pname} — {clean_tagline}",
            domain_category="Custom AI Microservice",
            default_idea=idea,
            target_users=["Product Owners", "Platform Engineers", "Operations Analysts"],
            user_stories=[
                f"As an operator, I want {pname} to ingest domain records and compute deterministic risk/priority scores.",
                "As an engineer, I want clean OpenAPI endpoints, strict Pydantic validation, and automated pytest verification.",
                "As a decision maker, I want what-if scenario simulation before deploying threshold changes.",
            ],
            entity=DomainEntity(
                name="WorkflowItem",
                slug="workflow_item",
                description="Primary operational entity synthesized from the user's software specification.",
                primary_metric="priority_score",
                metric_label="Operational Risk / Priority (0-100)",
                high_threshold=68.0,
                fields=[
                    EntityField(name="item_code", field_type="str", description="Unique operational item reference", example="OPS-1042"),
                    EntityField(name="magnitude_value", field_type="float", description="Primary quantitative impact or transaction value", example=8400.0, unit="units", min_value=0.0, max_value=1000000.0),
                    EntityField(name="event_rate", field_type="int", description="Activity frequency per hour", example=12, unit="/hr", min_value=0.0, max_value=500.0),
                    EntityField(name="latency_ms", field_type="float", description="Measured processing or SLA delta", example=340.0, unit="ms", min_value=0.0, max_value=60000.0),
                    EntityField(name="reliability_pct", field_type="float", description="Confidence or health reliability rating", example=44.0, unit="%", min_value=0.0, max_value=100.0),
                ],
            ),
            business_rules=[
                f"{pname} evaluates every record deterministically from magnitude, event_rate, SLA latency, and inverse reliability.",
                "Items with priority_score >= 68.0 are flagged for automated escalation.",
            ],
            seed_records=[
                {"item_code": "OPS-9001", "magnitude_value": 12400.0, "event_rate": 14, "latency_ms": 820.0, "reliability_pct": 31.0, "label": "High-impact anomaly requiring intervention"},
                {"item_code": "OPS-9002", "magnitude_value": 950.0, "event_rate": 2, "latency_ms": 45.0, "reliability_pct": 96.0, "label": "Nominal steady-state operation"},
            ],
            scoring_mode="weighted_risk",
            simulation_presets=[
                {"name": "Peak Load +50%", "intensity_multiplier": 1.5, "threshold": 65.0},
                {"name": "Strict SLA Policy", "intensity_multiplier": 1.2, "threshold": 55.0},
            ],
            accent_color="#3b82f6",
        )

    if project_name and project_name.strip():
        base.project_name = project_name.strip()
        base.package_slug = _slugify(project_name)
    elif base.blueprint_id not in BLUEPRINTS:
        pass
    elif blueprint_id is None and project_name is None and idea.strip() != base.default_idea.strip():
        # Keep curated domain engine & entity, but personalize tagline if prompt differs substantially
        custom_title, _ = _derive_custom_project_name(idea)
        if len(custom_title) >= 5 and custom_title.lower() not in {"novacoreai"}:
            base.tagline = f"{base.project_name} — Tailored for: {idea.strip()[:90]}"

    return base

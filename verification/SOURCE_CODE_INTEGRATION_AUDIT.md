# J.A.R.V.I.S. MARK LVII — OpenJarvis Source-Code Integration & Provenance Audit

**Report Identifier:** `JARVIS-M57-SOURCE-INTEGRATION-20261128`  
**Date:** 2026-11-28 22:37:30 IST  
**Main Project:** `D:\Mark-LVII-jarivs` (Git baseline: `c3217c8` on `main`)  
**Reference Repository:** `D:\OpenJarvis_reference` (`open-jarvis/OpenJarvis`)  
**Pinned Upstream Revision:** `9c03f6c9a37f0131f2c11272e48a68aed8840bc3`  
**License Compliance:** Apache License 2.0 (Attribution headers in all adapted source modules)  
**Overall Status:** **VERIFIED — 5 CORE ADAPTATIONS, ZERO OLLAMA, FULL ATTRIBUTION**

---

## 1. Upstream Module Provenance & Adaptation Details

### Module 1: Hardware-Aware Model Catalog
- **Target File:** `core/model_catalog.py`
- **Upstream Source:** `D:\OpenJarvis_reference\src\openjarvis\intelligence\model_catalog.py`
- **Upstream Revision:** `9c03f6c` (Apache License 2.0)
- **Adapted Classes & Functions:**
  - `ModelSpec` dataclass (model_id, parameters_b, context_tokens, min_ram_gb, min_vram_gb, capabilities, recommended_tier, is_paid)
  - `MODEL_CATALOG` dictionary mapping
  - `recommend_models_for_hardware(host_hw: HardwareProfile)`
  - `get_model_spec(model_id: str)`
- **Attribution & License:** Header contains Apache 2.0 attribution to OpenJarvis.
- **Dependencies:** Standard library (`dataclasses`, `typing`, `pathlib`) + `core/hardware_profiler.py`.
- **MARK LVII Adaptations & Differences:**
  - **Zero Ollama Purge:** All references to Ollama models, daemon endpoints (`11434`), and Ollama CLI downloaders were completely removed.
  - **Gemini Cloud Priority:** Integrated Google Gemini 2.5 Flash and Pro with generous free-tier tags.
  - **Hardware Profiler Integration:** Fixed schema access to use `host_hw.cpu_cores_logical` and `vram_mb`.
- **Runtime & Test Evidence:** Verified in `tests/test_end_to_end_verification.py::test_08_hardware_aware_model_catalog` (Passed).

### Module 2: Multi-Agent Specialist Router & Orchestrator
- **Target File:** `core/agent_orchestrator.py`
- **Upstream Source:** `D:\OpenJarvis_reference\src\openjarvis\agents\orchestrator.py` and `router.py`
- **Upstream Revision:** `9c03f6c` (Apache License 2.0)
- **Adapted Classes & Functions:**
  - `PersonaType` enum (`JARVIS`, `FRIDAY`, `ANALYST`, `CODER`)
  - `PersonaSpec` dataclass (tone, specialization, system_prompt_addon, default_avatar, preferred_voice)
  - `OrchestrationPlan` dataclass
  - `AgentOrchestrator.classify_intent(instruction: str)`
  - `AgentOrchestrator.create_execution_plan(instruction: str)`
- **Attribution & License:** Header contains Apache 2.0 attribution to OpenJarvis.
- **Dependencies:** Standard library (`enum`, `dataclasses`, `re`) + `core/profile_manager.py`.
- **MARK LVII Adaptations & Differences:**
  - **Mandatory Confirmation Barrier:** Sensitive operations (email, messages, deletions, system power) automatically set `requires_confirmation = True`.
  - **Avatar & Voice Profile Binding:** Each persona automatically maps to MARK LVII's expressive avatars and voice catalog (e.g. JARVIS -> Swara, FRIDAY -> Ava, Analyst -> Sonia, Coder -> Madhur).
- **Runtime & Test Evidence:** Verified in `tests/test_end_to_end_verification.py::test_07_agent_orchestrator_persona_routing` (Passed).

### Module 3: Channel Integrations (Webhooks, Discord, Telegram)
- **Target File:** `actions/channel_integrations.py`
- **Upstream Source:** `D:\OpenJarvis_reference\src\openjarvis\channels\webhook.py` and `discord_channel.py`
- **Upstream Revision:** `9c03f6c` (Apache License 2.0)
- **Adapted Classes & Functions:**
  - `ChannelDispatcher`
  - `dispatch_webhook(endpoint_url, payload, secret, timeout)`
  - `send_discord_alert(webhook_url, message, title, color_hex, confirmed)`
  - `send_telegram_notification(bot_token, chat_id, message, confirmed)`
- **Attribution & License:** Header contains Apache 2.0 attribution to OpenJarvis.
- **Dependencies:** Standard library `urllib.request`, `hmac`, `hashlib` + `core/credential_vault.py`.
- **MARK LVII Adaptations & Differences:**
  - Added HMAC-SHA256 signature verification (`X-JARVIS-Signature`).
  - Integrated with MARK LVII AES-GCM credential vault for zero hardcoded secrets.
  - Implemented mass mention gating (`@everyone` / `@here` blocked without explicit confirmation).
- **Runtime & Test Evidence:** Verified in `tests/test_mark_lvii_master.py::test_14_channel_integrations` (Passed).

### Module 4: Developer Workspace Suite (GitHub & Notion)
- **Target File:** `actions/developer_suite.py`
- **Upstream Source:** `D:\OpenJarvis_reference\src\openjarvis\connectors\github_notifications.py` and `notion.py`
- **Upstream Revision:** `9c03f6c` (Apache License 2.0)
- **Adapted Classes & Functions:**
  - `GitHubConnector.get_notifications(unread_only)`
  - `GitHubConnector.search_issues(repo, query)`
  - `GitHubConnector.create_issue_with_confirmation(...)`
  - `NotionConnector.query_database(...)`
- **Attribution & License:** Header contains Apache 2.0 attribution to OpenJarvis.
- **Dependencies:** Standard library `urllib.request` + `core/credential_vault.py`.
- **MARK LVII Adaptations & Differences:**
  - Read-only queries by default.
  - Write mutations (creating issues, database mutations) require interactive confirmation.
- **Runtime & Test Evidence:** Verified in `tests/test_end_to_end_verification.py::test_08_developer_suite_github_notion` (Passed).

### Module 5: Standalone Local Inference Engine
- **Target File:** `core/standalone_local_engine.py`
- **Upstream Source:** `D:\OpenJarvis_reference\src\openjarvis\engine\gemma_cpp.py` and `openai_compat_engines.py`
- **Upstream Revision:** `9c03f6c` (Apache License 2.0)
- **Adapted Classes & Functions:**
  - `StandaloneLocalEngine`
  - `discover_local_models()`
  - `calculate_optimal_params()`
  - `get_status()`
- **Attribution & License:** Header contains Apache 2.0 attribution to OpenJarvis.
- **Dependencies:** Standard library + `core/hardware_profiler.py`.
- **MARK LVII Adaptations & Differences:**
  - **Zero Ollama Compliance:** Strictly designed for standalone llama-server / llama.cpp and OpenAI-compatible local servers without Ollama daemon dependencies.
  - Scans local `models/` on Drive `D:`.
  - Dynamically calculates CPU thread budgets and GPU layer offloads (`-ngl`).
- **Runtime & Test Evidence:** Verified in `tests/test_end_to_end_verification.py::test_07_standalone_local_model_inference` (Passed).

---

## 2. Incompatible or Excluded Upstream Modules

| Excluded Upstream Module | Rationale for Exclusion | Policy / Constraint |
| :--- | :--- | :--- |
| `src/openjarvis/engine/ollama.py` | Mandated **Zero Ollama Exclusion**. Ollama auto-starts background services and locks port 11434. | Policy Constraint |
| `rust/` & `_rust_bridge.py` | Requires external Cargo/Rust compiler toolchains, breaking lightweight standalone distribution. | Platform & Portability |
| `src/openjarvis/channels/bluebubbles.py` | macOS proprietary iMessage integration, non-functional on Windows workstations. | Platform Incompatibility |
| Multi-gigabyte model weights | Bundle size limit; models must be user-provided on Drive `D:` to protect disk space. | Resource Constraint |

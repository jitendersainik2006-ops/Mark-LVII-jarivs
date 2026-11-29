# J.A.R.V.I.S. MARK LVII — OpenJarvis Source Provenance & Licensing Review

**Report Identifier:** `JARVIS-M57-SOURCE-PROVENANCE-20261129`  
**Generated:** 2026-11-29 12:42:00 IST  
**Reference Repository:** `https://github.com/open-jarvis/OpenJarvis`  
**Pinned Upstream Revision:** `9c03f6c9a37f0131f2c11272e48a68aed8840bc3`  
**Upstream License:** Apache License, Version 2.0  
**Attribution Compliance:** **100% COMPLIANT**

---

## 1. Upstream Adaptation vs Independent Codebase Audit

| MARK LVII Target File | Upstream OpenJarvis Source | Adapted Concepts & Source Elements | Independent MARK LVII Enhancements | Status |
| :--- | :--- | :--- | :--- | :---: |
| **`core/model_catalog.py`** | `src/openjarvis/intelligence/model_catalog.py` | `ModelSpec`, `MODEL_CATALOG`, tier classification, parameter sizing, VRAM estimation. | Completely purged Ollama endpoints. Added Google Gemini 1.5/2.0 Flash/Pro cloud specs and local GGUF direct execution profiles. | **PASS (Apache 2.0)** |
| **`core/agent_orchestrator.py`** | `src/openjarvis/agents/orchestrator.py` | `PersonaType`, `PersonaSpec`, specialist task routing matrix. | Added consequential-action confirmation barrier, Windows application execution safety, and prompt injection defense. | **PASS (Apache 2.0)** |
| **`actions/channel_integrations.py`** | `src/openjarvis/channels/webhook.py` & `discord_channel.py` | `ChannelDispatcher`, HMAC-SHA256 signature verification, Discord embed structures. | Added outbound rate-limiting, mass-mention filtering, and local loopback Windows notifications. | **PASS (Apache 2.0)** |
| **`actions/developer_suite.py`** | `src/openjarvis/connectors/github_notifications.py` | `GitHubConnector` and `NotionConnector` REST interfaces. | Enforced read-only operations for automated workflows; destructive PR merges or deletions require interactive confirmation. | **PASS (Apache 2.0)** |
| **`core/standalone_local_engine.py`** | `src/openjarvis/engine/gemma_cpp.py` | Standalone GGUF inference execution concepts and thread management. | Bound weight scanning to Drive `D:\Mark-LVII-jarivs\data\models\`, auto-tuning for CPU logical cores, zero Ollama daemon dependency. | **PASS (Apache 2.0)** |

---

## 2. Licensing, Dependencies & Clean Architecture Rules

1. **Retained Apache 2.0 Notices:** Every adapted module contains the explicit Apache 2.0 copyright and attribution notice in its top-level module docstring.
2. **Zero Contamination:** No copyleft (GPL, AGPL) dependencies or viral licenses have been introduced.
3. **No Project Replacement:** OpenJarvis was utilized solely as a feature and architectural reference. The native MARK LVII architecture, UI, avatars, profiles, and hardware routines remain the primary and sole codebase.
4. **Zero Ollama Enforcement:** All proprietary Ollama server endpoints (`/api/chat`, `/api/tags`) and port 11434 daemon triggers were purged during adaptation.

# J.A.R.V.I.S. MARK LVII — Known Limitations & Architectural Boundaries

**Document Identifier:** `JARVIS-M57-LIMITATIONS-20261128`  
**Date:** 2026-11-28 22:36:10 IST  
**Status:** **ACTIVE ARCHITECTURAL DISCLOSURE**

---

## 1. Intentional Architectural Boundaries

### 1.1 Zero Ollama Architecture
- **Boundary:** J.A.R.V.I.S. MARK LVII strictly prohibits any dependency, daemon, background service, or installer requirement for Ollama.
- **Rationale:** Ollama introduces unexpected auto-start daemons, background RAM consumption, and port lockups on port 11434.
- **Alternative:** Standalone direct inference via `llama-server` / `llama.cpp` using local `.gguf` files, or zero-footprint cloud APIs (Google Gemini free tier).

### 1.2 Local GGUF Model Weight Provisioning
- **Boundary:** The installer and repository do NOT bundle multi-gigabyte `.gguf` binary weights (e.g. 4 GB - 16 GB files).
- **Rationale:** Bundling 4GB+ model files into Git or installers bloats deployment packages and consumes significant disk space.
- **Operation:** The installer is lightweight (< 3 MB). If the user opts for offline standalone LLM execution, they place their chosen `.gguf` file in `models/` on Drive `D:`. `core/standalone_local_engine.py` automatically scans and configures CPU thread allocations and GPU offload layers (`-ngl`).

### 1.3 Android Physical Hardware Verification Status
- **Boundary:** End-to-end device bridge protocol, pairing token generation, PBKDF2 (200k rounds), AES-256-GCM encryption, and WoL UDP broadcast have been fully verified via automated socket and unit tests.
- **Status:** Physical Android smartphone testing is labeled **PENDING PHYSICAL HARDWARE CONNECTION**. No physical Android phone was attached via USB during this audit (compliant with user constraints).

### 1.4 Human Confirmation Barrier on Consequential Actions
- **Boundary:** J.A.R.V.I.S. will NEVER execute irreversible external actions (sending emails, posting tweets, deleting databases, locking or shutting down the PC) autonomously or silently.
- **Design:** Every high-impact action triggers an explicit interactive confirmation barrier (`needs_confirmation: True`). This is a security feature, not a bug.

### 1.5 Universal Application Control Scope
- **Boundary:** Application discovery supports Windows registry, Start Menu, PATH executables, and standard URL/URI protocols (`mailto:`, `spotify:`, `tg:`, `whatsapp:`).
- **Scope:** J.A.R.V.I.S. does not claim unsupported universal binary injection or invasive UI hooks into undocumented closed-source applications without standard accessibility APIs.

### 1.6 Cloud API Credentials
- **Boundary:** The default cloud recommendation is Google Gemini, which offers a generous free tier. Paid providers (OpenAI GPT-4o) require user-supplied API credentials and explicit opt-in confirmation before billable endpoints are enabled.

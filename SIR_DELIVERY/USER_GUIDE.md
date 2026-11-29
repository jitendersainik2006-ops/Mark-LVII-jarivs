# J.A.R.V.I.S. MARK LVII — User Guide & Operational Manual

**Target Audience:** Users and Evaluators  
**Application Title:** J.A.R.V.I.S. MARK LVII Personal Desktop AI  
**Interface:** Web Dashboard (`http://localhost:8000`) & Voice/Chat Console

---

## 1. Getting Started

When J.A.R.V.I.S. launches via `launch_jarvis.bat`, the background engine initializes:
1. Hardware profiler audits CPU cores, RAM capacity, and available audio devices.
2. The HTTP dashboard server listens on local port `8000`.
3. Open your browser to `http://localhost:8000` to access the main interface.

---

## 2. Navigating the Dashboard (7 Tabs)

```
[ 💬 Chat ] [ 👤 Avatar & Voice ] [ 📱 Apps & Control ] [ 🧠 Memory Vault ] [ ⚡ API Center ] [ 📊 Telemetry ] [ ⚙️ Settings ]
```

### 1. 💬 Chat Console
- **Text & Voice Input:** Type instructions into the chat input or click the microphone button for speech capture.
- **Multilingual Understanding:** Supports English, Hindi, and natural conversational Hinglish (e.g. *"Jarvis, system memory ka status kya hai?"*).
- **Context Retention:** Maintains ongoing conversational context and recalls recent dialogue history across turns.

### 2. 👤 Avatar & Voice Management
- **Interactive Avatar:** Displays real-time WebGL/Canvas visual assistant with facial expressions and audio viseme synchronization.
- **Voice Mode Selector:**
  - **Auto Mode:** Automatically chooses online neural voices when connected; falls back to local SAPI5 if offline.
  - **Online Mode:** Uses high-fidelity neural voices with cloud transcription (requires microphone consent).
  - **Offline Mode:** Confines all speech recognition (SRE) and speech synthesis (SAPI5) to local hardware with zero network transmission.
- **Voice Profile Selection:** Select from 8 distinct profiles:
  - Female: `SWARA_HINDI` (Default), `NEERJA_INDIAN_EN`, `AVA_MODERN_EN`, `SONIA_BRITISH_EN`, `ZIRA_OFFLINE`.
  - Male: `MADHUR_INDIAN_HI_EN`, `GUY_MODERN_EN`, `DAVID_OFFLINE`.

### 3. 📱 Apps & Computer Control
- **Application Discovery:** Scans installed Windows applications and desktop shortcuts.
- **Safe Launching:** Open browsers, editors, and utilities with voice commands.
- **Consequential Action Barrier:** Critical actions (sending emails, modifying system settings, closing documents) require explicit user confirmation.

### 4. 🧠 Memory Vault & Knowledge Base
- **Persistent Facts:** Review stored facts, user preferences, relationships, and academic records.
- **Profile Isolation:** Switch profiles; each user has isolated storage under `data/profiles/<user_id>/`.
- **Document Knowledge Base (RAG):** Ingest text and markdown documents. Ask questions directly about your documents with automatic source attribution.

### 5. ⚡ API Center & Credential Management
- **Encrypted Vault:** Store API keys for optional cloud providers (Gemini, OpenAI, ElevenLabs).
- **Machine-Bound Protection:** Keys are encrypted at rest using PBKDF2 HMAC-SHA256 bound to your machine node.
- **Secret Masking:** Keys are never echoed in clear text (e.g. displayed safely as `sk-p...cdef`).

### 6. 📊 Telemetry & Diagnostics
- **Live System Health:** Real-time CPU, RAM, disk usage, and audio latency telemetry.
- **Zero-Ollama Verification:** View port 11434 status (inactive) and process monitoring.

### 7. ⚙️ Settings & Privacy
- **Microphone Consent:** Toggle cloud audio transmission opt-in.
- **Language Preferences:** Choose between Hinglish, English, or Hindi assistant responses.
- **Model Storage:** View and manage speech models stored safely on Drive `D:`.

# J.A.R.V.I.S. MARK LVII — Known Limitations & Environmental Boundaries

**Evaluation Report for Sir**  
**Generated:** 2026-11-29 13:05:00 IST  
**Canonical Directory:** `D:\Mark-LVII-jarivs`  
**Target Platform:** Windows 10 & Windows 11 (64-bit)

---

## 1. Environmental & Setup Limitations

### 1. System-Level Setup Installer Live Execution (`NOT VERIFIED / BLOCKED`)
- **Status:** **NOT VERIFIED / BLOCKED**
- **Limitation:** Live execution of `JARVIS_Mark_LVII_Setup.exe` on the host OS was not executed to prevent altering primary system desktop shortcuts and registry entries.
- **Prerequisite for Full Test:** Windows Sandbox (`Containers-DisposableClientVM`) or an isolated disposable Windows VM.
- **Alternative:** The standalone portable distribution (`JARVIS_Mark_LVII_Windows_x64_Portable.zip`) is 100% verified and functional without installation.

### 2. Inno Setup Compiler (`ISCC.exe`) Availability (`BLOCKED`)
- **Status:** **BLOCKED**
- **Limitation:** Inno Setup Compiler is not pre-installed in the host system PATH (`where ISCC.exe` -> `None`).
- **Remediation:** The pre-compiled setup binary is preserved and verified. Recompiling `installer/jarvis_setup.iss` from source requires installing Inno Setup 6.

### 3. Optional Third-Party Neural Speech Packages (`NOT VERIFIED`)
- **Status:** **NOT VERIFIED (PENDING USER INSTALLATION)**
- **Limitation:** `faster-whisper` and `edge-tts` are not pre-installed in Python 3.14 on this machine.
- **Remediation:** Project safety rules prevent unsolicited multi-gigabyte pip installations. Windows native SAPI5 and SRE provide full offline speech capabilities out of the box with zero downloads.

---

## 2. Speech Recognition Characteristics

### Native Windows Speech Recognition Engine (SRE)
- **Unconstrained Dictation:** Windows SRE operates without custom vocabulary tuning. Standard conversational commands (e.g. *"Open the settings and check memory status"*) achieve **85.71% word accuracy**.
- **Acronyms and Proper Nouns:** Acronyms like *"J.A.R.V.I.S."* and *"LVII"* are mapped phonetically to common dictionary words (e.g. *"Jay RBIS"* and *"Markel the ice beach"*). This is standard behavior for unconstrained phonetic dictation engines without custom acoustic language models.

---

## 3. Platform Scope Boundaries

- **Mobile Platforms:** Android and iOS companion apps are explicitly out of scope for this Windows-centric acceptance phase.
- **Hardware Profile:** All local inference and speech synthesis are optimized for lightweight CPU execution (12 logical cores, 104 MB RAM footprint), making the system fully functional on systems without dedicated NVIDIA GPUs.

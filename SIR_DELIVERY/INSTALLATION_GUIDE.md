# J.A.R.V.I.S. MARK LVII — Comprehensive Windows Installation & Deployment Guide

**Target Audience:** Evaluators, Faculty Reviewers, and System Administrators  
**Supported Operating Systems:** Windows 10 (64-bit) & Windows 11 (64-bit)  
**Distribution Location:** `D:\Mark-LVII-jarivs\SIR_DELIVERY\`  
**Release Packages:**
- Native Setup: `JARVIS_Mark_LVII_Setup.exe` (2,923,077 bytes)
- Portable Edition: `JARVIS_Mark_LVII_Windows_x64_Portable.zip` (1,062,445 bytes)

---

## 1. System Requirements

### Minimum Requirements:
- **Operating System:** Windows 10 Version 21H2 or Windows 11 (64-bit)
- **Processor:** Dual-Core x64 CPU @ 2.0 GHz or higher
- **Memory (RAM):** 4 GB RAM (J.A.R.V.I.S. runtime utilizes ~104 MB RSS)
- **Storage:** 500 MB free space on Drive `D:` (or selected drive)
- **Audio:** Standard Windows sound card / integrated audio (Realtek or compatible) with microphone and speakers
- **Software Runtime:** Python 3.10+ (Python 3.12 or 3.14 recommended)

### Optional Enhancements:
- Internet connection (for neural cloud voices and cloud LLMs)
- Dedicated NVIDIA GPU (optional; local execution runs on standard CPU threads)

---

## 2. Installation Options

### Option A: Portable Standalone Edition (Recommended for Quick Evaluation)
The portable package requires zero system administrative privileges and does not modify the Windows registry:

1. Locate `JARVIS_Mark_LVII_Windows_x64_Portable.zip` in `D:\Mark-LVII-jarivs\SIR_DELIVERY\`.
2. Extract the ZIP archive into your preferred directory (e.g. `D:\JARVIS_Mark_LVII`).
3. Open the extracted folder and double-click `launch_jarvis.bat`.
4. The launcher will automatically detect the Python runtime, initialize local hardware profiles, and launch the dashboard server.
5. Access the user interface via web browser at `http://localhost:8000`.

### Option B: Native Windows Setup Installer
The setup installer registers Windows Start Menu shortcuts and standard application icons:

1. Double-click `JARVIS_Mark_LVII_Setup.exe`.
2. The installation wizard will prompt for the target destination directory (configured by default to `D:\JARVIS_Mark_LVII`).
3. You may choose the default Drive `D:` path or browse to any custom location.
4. Select whether to create a Desktop shortcut.
5. Click **Install**. The wizard extracts core libraries, icons, and configuration scripts.
6. Upon completion, the setup will offer to launch the application immediately.

---

## 3. Post-Installation Verification Checklist

After launching J.A.R.V.I.S.:
- [ ] **Dashboard Check:** Open `http://localhost:8000` — confirm the 7 navigation tabs load cleanly.
- [ ] **Hardware Audio Check:** Go to the **Avatar & Voice** tab — verify input and output audio devices are detected.
- [ ] **Voice Synthesis Check:** Click **Set Active Voice** on `SWARA_HINDI` or `ZIRA_OFFLINE` to test immediate speech synthesis.
- [ ] **Diagnostic Test:** Open a command prompt in the installation root and run `py installer/run_full_verification_suite.py` to confirm all 159 test runs pass with exit code 0.

---

## 4. Safe Uninstallation & Data Retention

J.A.R.V.I.S. MARK LVII implements a strict non-destructive data retention policy:

1. **Portable Edition:** To uninstall the portable version, simply delete the extracted application folder.
2. **Setup Installer Edition:** Run `Uninstall J.A.R.V.I.S. MARK LVII` from the Windows Start Menu or Windows Settings Apps & Features.
3. **Data Protection Guarantee:**
   - User profiles (`data/profiles/`) are **NEVER deleted** by the uninstaller.
   - Long-term memory databases (`memory/long_term.json`) are **PRESERVED**.
   - Encrypted API credentials and documents are **PRESERVED**.
   - Historical backups on Drive `D:` are **PRESERVED**.

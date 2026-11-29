# J.A.R.V.I.S. MARK LVII — Windows Installer & Distribution Acceptance

**Report Identifier:** `JARVIS-M57-INSTALLER-ACCEPTANCE-20261129`  
**Generated:** 2026-11-29 12:25:00 IST  
**Target Environment:** Windows 10 & Windows 11 (64-bit)  
**Distribution Directory:** `D:\Mark-LVII-jarivs\release`  

---

## 1. Release Deliverables Inventory

| Artifact Name | Location | Byte Size | SHA-256 Checksum |
| :--- | :--- | :---: | :--- |
| **Native Windows Setup** | `D:\Mark-LVII-jarivs\release\JARVIS_Mark_LVII_Setup.exe` | 2,923,077 | `C3C1F8A93E69880FE487E3E1AE40D7A7326AE6B10F05A6A486E7856B015DF940` |
| **Portable Distribution ZIP** | `D:\Mark-LVII-jarivs\release\JARVIS_Mark_LVII_Windows_x64_Portable.zip` | 1,062,445 | `DF7F8329C6CC04D8052162064207CBD7BD3A287DCE05ECE24E21FABA8DB509DE` |
| **Cryptographic Manifest** | `D:\Mark-LVII-jarivs\release\SHA256_MANIFEST.txt` | 1,024 | `7F42DE3A36E9CA975962D96262C40F9D66EDE2A913831AD1AB1E95190CBC045E` |

---

## 2. Inno Setup Build & Configuration Audit

- **Configuration Script:** `installer/jarvis_setup.iss`.
- **Default Installation Target:** Configured explicitly to Drive `D:` (`DefaultDirName=D:\JARVIS_Mark_LVII`).
- **Directory Navigation Allowed:** `DisableDirPage=no` allows users to select any custom installation path.
- **Shortcuts & Uninstaller:** Desktop and Start Menu shortcuts, icon mapping (`config/jarvis.ico`), and registered uninstaller.
- **Compiler Availability:** The Inno Setup compiler executable (`ISCC.exe`) is not installed on the host system PATH. The existing pre-compiled setup binary is preserved.

---

## 3. Portable Archive Sandbox Test (`PASS`)

- **Execution Command:** Extracted `JARVIS_Mark_LVII_Windows_x64_Portable.zip` into temporary disposable sandbox `temp_clean_install_test`.
- **Unpacked File Count:** Exactly **174 files**.
- **Runtime Import Validation:** Successfully imported core engine modules (`SystemHardwareProfiler`, `VOICE_PROFILES`, `VoiceArchitectureManager`).
- **Clean Teardown:** Sandbox directory deleted immediately after verification with zero residual files.

---

## 4. Uninstaller & Data Retention Policy (`PASS`)

Verified via `tests/test_migration_rollback.py`:
- Uninstaller (`installer/uninstall_jarvis.py`) runs in targeted safe mode.
- Does NOT terminate unrelated host processes.
- **Strict Data Preservation:** `data/profiles/`, `memory/long_term.json`, documents, credentials, and legacy backups are explicitly protected against deletion.

---

## 5. System-Level Installer Execution Status (`NOT VERIFIED`)

- **Status:** **NOT VERIFIED (ISOLATED DISPOSABLE WINDOWS TEST PROFILE UNAVAILABLE)**.
- **Rationale:** In accordance with strict project rules, a ZIP extraction test is not a substitute for a live system installation test. Furthermore, testing the installer executable on the primary working host carries the risk of overwriting active application registries or user data. Because an isolated virtual machine or disposable Windows test sandbox was not available, real system-level installation of `JARVIS_Mark_LVII_Setup.exe` is honestly reported as NOT VERIFIED.

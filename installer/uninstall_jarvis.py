"""
installer/uninstall_jarvis.py — Safe Windows Uninstaller
J.A.R.V.I.S. MARK LVII

Safely uninstalls J.A.R.V.I.S. MARK LVII:
1. Stops active processes
2. Removes Windows Desktop & Start Menu shortcuts
3. Cleans auto-start registrations
4. PROTECTS AND PRESERVES all user data, profiles, memories, and documents.
"""

from __future__ import annotations

import os
import platform
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def uninstall(dry_run: bool = False) -> bool:
    print("=" * 70)
    print("  J.A.R.V.I.S. MARK LVII — CLEAN UNINSTALL UTILITY")
    print("=" * 70)

    # 1. Stop active processes
    print("[1/3] Terminating active verified J.A.R.V.I.S. processes...")
    if not dry_run:
        try:
            import psutil
            current_pid = os.getpid()
            for proc in psutil.process_iter(["pid", "name", "cmdline"]):
                cmd = " ".join(proc.info.get("cmdline") or [])
                if "main.py" in cmd and "Mark-LVII" in cmd and proc.pid != current_pid:
                    proc.terminate()
                    print(f"  ✓ Stopped PID {proc.pid}")
        except Exception:
            pass
    else:
        print("  ✓ Dry-run mode: Process termination skipped.")

    # 2. Remove Shortcuts
    print("[2/3] Removing Windows Shortcuts...")
    if platform.system() == "Windows":
        desktop_link = Path(os.path.expanduser("~/Desktop")) / "J.A.R.V.I.S. MARK LVII.lnk"
        start_link = Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "J.A.R.V.I.S. MARK LVII.lnk"
        startup_bat = Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup" / "JARVIS_AutoStart.bat"

        if desktop_link.exists():
            desktop_link.unlink()
            print("  ✓ Removed Desktop shortcut.")
        if start_link.exists():
            start_link.unlink()
            print("  ✓ Removed Start Menu shortcut.")
        if startup_bat.exists():
            startup_bat.unlink()
            print("  ✓ Removed Windows Startup script.")

    # 3. Data Protection Notice
    print("[3/3] Data retention policy...")
    print("  ✓ PROTECTED & PRESERVED:")
    print("    • User Profiles & Identities: data/profiles/")
    print("    • Long-Term Memories & Facts: memory/long_term.json")
    print("    • Knowledge Base Documents  : data/profiles/*/documents/")
    print("    • Encrypted API Credentials : data/profiles/*/credentials/")

    print("=" * 70)
    print("  ✅ UNINSTALLATION COMPLETE — All user data remains securely preserved.")
    print("=" * 70)
    return True


if __name__ == "__main__":
    uninstall()

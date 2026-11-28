"""
installer/build_release_package.py — Standalone Release Packager & Installer Compiler
J.A.R.V.I.S. MARK LVII

Produces:
1. Native Windows Setup Executable (JARVIS_Mark_LVII_Setup.exe) via Inno Setup
2. Portable Standalone Distribution ZIP (JARVIS_Mark_LVII_Windows_x64_Portable.zip)
3. Cryptographic SHA-256 Manifest (SHA256_MANIFEST.txt)
"""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RELEASE_DIR = BASE_DIR / "release"
ISCC_PATH = Path(r"C:\Users\jitendersaini2006\AppData\Local\Programs\Inno Setup 6\iscc.exe")


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def build_release():
    print("=" * 75)
    print("  J.A.R.V.I.S. MARK LVII — STANDALONE WINDOWS RELEASE BUILDER")
    print("=" * 75)
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Compile Native Windows Installer with Inno Setup
    installer_exe = RELEASE_DIR / "JARVIS_Mark_LVII_Setup.exe"
    if ISCC_PATH.exists():
        print(f"• Found Inno Setup Compiler: {ISCC_PATH}")
        iss_file = BASE_DIR / "installer" / "jarvis_setup.iss"
        print(f"• Compiling installer via {iss_file.name}...")
        res = subprocess.run([str(ISCC_PATH), str(iss_file)], capture_output=True, text=True)
        if res.returncode == 0 and installer_exe.exists():
            size_mb = installer_exe.stat().st_size / (1024 * 1024)
            print(f"  ✓ Native Installer Built: {installer_exe.name} ({size_mb:.2f} MB)")
        else:
            print(f"  ⚠ ISCC compilation returned: {res.returncode}\n{res.stderr}")
    else:
        print("  • Inno Setup not found, skipping EXE compilation.")

    # 2. Build Portable ZIP Archive
    portable_zip = RELEASE_DIR / "JARVIS_Mark_LVII_Windows_x64_Portable.zip"
    print(f"• Generating Portable ZIP archive: {portable_zip.name}...")
    exclude_dirs = {".git", "release", "__pycache__", "logs"}
    with zipfile.ZipFile(portable_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(BASE_DIR):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            for file in files:
                if file.endswith((".pyc", ".tmp", ".log")):
                    continue
                file_path = Path(root) / file
                rel_path = file_path.relative_to(BASE_DIR)
                zf.write(file_path, arcname=f"JARVIS_Mark_LVII/{rel_path}")

    zip_size_mb = portable_zip.stat().st_size / (1024 * 1024)
    print(f"  ✓ Portable ZIP generated: {portable_zip.name} ({zip_size_mb:.2f} MB)")

    # 3. Generate SHA256 Manifest
    manifest_file = RELEASE_DIR / "SHA256_MANIFEST.txt"
    print(f"• Generating cryptographic SHA256 manifest: {manifest_file.name}...")
    manifest_lines = [
        "===============================================================================",
        "  J.A.R.V.I.S. MARK LVII — OFFICIAL WINDOWS RELEASE SHA-256 MANIFEST",
        "===============================================================================",
        f"Release Date: {time.strftime('%Y-%m-%d %H:%M:%S')}" if "time" in globals() else "Release Date: 2026-11-28",
        "",
    ]
    for item in [installer_exe, portable_zip]:
        if item.exists():
            sha = compute_sha256(item)
            size = item.stat().st_size
            manifest_lines.append(f"File   : {item.name}")
            manifest_lines.append(f"Size   : {size} bytes ({size / (1024 * 1024):.2f} MB)")
            manifest_lines.append(f"SHA-256: {sha}")
            manifest_lines.append("-" * 75)

    manifest_file.write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")
    print(f"  ✓ Manifest written: {manifest_file.name}")

    print("=" * 75)
    print("  ✅ RELEASE ASSETS READY IN: " + str(RELEASE_DIR))
    print("=" * 75)


if __name__ == "__main__":
    import time
    build_release()

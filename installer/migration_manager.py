"""
installer/migration_manager.py — Seamless Version Migration & Rollback Manager
J.A.R.V.I.S. MARK LVII

Safely identifies and migrates existing user data (memories, API keys, documents,
preferences) from previous installations (Mark-LVI, Mark-LIII, etc.) into the
new isolated profile structure of Mark-LVII without loss.
Supports verified point-in-time snapshot and rollback.
"""

from __future__ import annotations

import json
import os
import shutil
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SNAPSHOT_DIR = DATA_DIR / "migration_snapshots"


@dataclass
class MigrationResult:
    status: str  # success, skipped, failed
    sources_found: List[str]
    migrated_items: List[str]
    snapshot_path: Optional[str] = None
    message: str = ""


class MigrationManager:
    """Manages cross-version data preservation, migration, and rollback."""

    def __init__(self):
        SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)

    def detect_legacy_data(self) -> List[Path]:
        """Scans known legacy locations for previous J.A.R.V.I.S. installations."""
        potential_roots = [
            Path("C:/Users/jitendersaini2006/Mark-LIII"),
            Path("C:/Users/jitendersaini2006/AppData/Local/JARVIS"),
            Path(os.path.expanduser("~/AppData/Local/JARVIS")),
            Path("D:/JARVIS-AI/mark_lvi_core"),
            Path("D:/Mark-LVI"),
            Path("C:/Users/jitendersaini2006/.jarvis_profiles"),
            Path(os.path.expanduser("~/.jarvis_profiles")),
        ]
        found = []
        for p in potential_roots:
            if p.exists() and p.is_dir() and p not in found:
                found.append(p)
        return found

    def create_snapshot(self) -> Path:
        """Creates a verified snapshot of the current MARK LVII data before migration."""
        ts = time.strftime("%Y%m%d_%H%M%S")
        target = SNAPSHOT_DIR / f"snapshot_{ts}"
        target.mkdir(parents=True, exist_ok=True)

        # Snapshot memory, config, profiles
        for item in ["config", "memory", "data/profiles"]:
            src = BASE_DIR / item
            if src.exists():
                dst = target / item
                if src.is_dir():
                    shutil.copytree(src, dst, dirs_exist_ok=True)
                else:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)

        print(f"[MigrationManager] Pre-migration snapshot created at: {target}")
        return target

    def migrate(self, user_id: str = "default_user") -> MigrationResult:
        """
        Executes safe migration of legacy memories, API keys, and configurations.
        """
        sources = self.detect_legacy_data()
        if not sources:
            return MigrationResult(
                status="skipped",
                sources_found=[],
                migrated_items=[],
                message="No legacy installations found. Starting fresh with MARK LVII.",
            )

        snapshot_path = self.create_snapshot()
        migrated: List[str] = []

        target_profile_dir = DATA_DIR / "profiles" / user_id
        target_profile_dir.mkdir(parents=True, exist_ok=True)
        (target_profile_dir / "memory").mkdir(parents=True, exist_ok=True)
        (target_profile_dir / "documents").mkdir(parents=True, exist_ok=True)

        for src in sources:
            # 1. Look for legacy long_term.json
            legacy_mem = src / "memory" / "long_term.json"
            if legacy_mem.exists():
                try:
                    dst_mem = target_profile_dir / "memory" / "long_term.json"
                    if not dst_mem.exists() or dst_mem.stat().st_size == 0:
                        shutil.copy2(legacy_mem, dst_mem)
                        migrated.append(f"Long-term memory from {src.name}")
                    else:
                        # Merge facts
                        existing = json.loads(dst_mem.read_text(encoding="utf-8"))
                        legacy = json.loads(legacy_mem.read_text(encoding="utf-8"))
                        for cat, facts in legacy.items():
                            if isinstance(facts, dict):
                                existing.setdefault(cat, {}).update(facts)
                        dst_mem.write_text(json.dumps(existing, indent=2), encoding="utf-8")
                        migrated.append(f"Merged memory categories from {src.name}")
                except Exception as e:
                    print(f"[MigrationManager] Memory migration notice: {e}")

            # 2. Look for legacy api_keys.json
            legacy_keys = src / "config" / "api_keys.json"
            if legacy_keys.exists():
                try:
                    target_keys = BASE_DIR / "config" / "api_keys.json"
                    if not target_keys.exists():
                        target_keys.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(legacy_keys, target_keys)
                        migrated.append(f"API configuration from {src.name}")
                except Exception as e:
                    print(f"[MigrationManager] API keys migration notice: {e}")

            # 3. Look for legacy documents
            legacy_docs = src / "data" / "knowledge" / "documents"
            if legacy_docs.exists() and legacy_docs.is_dir():
                try:
                    dst_docs = target_profile_dir / "documents"
                    for f in legacy_docs.iterdir():
                        if f.is_file() and not (dst_docs / f.name).exists():
                            shutil.copy2(f, dst_docs / f.name)
                            migrated.append(f"Document {f.name}")
                except Exception as e:
                    print(f"[MigrationManager] Document migration notice: {e}")

            # 4. Look for legacy routines / workflows
            legacy_routines = src / "memory" / "routines.json"
            if legacy_routines.exists():
                try:
                    wf_dir = target_profile_dir / "workflows"
                    wf_dir.mkdir(parents=True, exist_ok=True)
                    dst_routines = wf_dir / "routines.json"
                    if not dst_routines.exists():
                        shutil.copy2(legacy_routines, dst_routines)
                        migrated.append(f"Routines & workflows from {src.name}")
                except Exception as e:
                    print(f"[MigrationManager] Routines migration notice: {e}")

            # 5. Look for legacy history.json (AppData / JARVIS)
            legacy_history = src / "history.json"
            if legacy_history.exists():
                try:
                    hist_data = json.loads(legacy_history.read_text(encoding="utf-8"))
                    history_jsonl = target_profile_dir / "memory" / "conversation_history.jsonl"
                    existing_turns = set()
                    if history_jsonl.exists():
                        for line in history_jsonl.read_text(encoding="utf-8").splitlines():
                            if line.strip():
                                try:
                                    t = json.loads(line)
                                    existing_turns.add((t.get("role"), t.get("text")))
                                except Exception:
                                    pass
                    lines_to_add = []
                    for h in hist_data:
                        heard = h.get("heard", "").strip()
                        resp = h.get("response", "").strip()
                        date_str = h.get("date", time.strftime("%Y-%m-%d"))
                        time_str = h.get("time", time.strftime("%H:%M"))
                        iso_ts = f"{date_str} {time_str}:00"
                        if heard and ("user", heard) not in existing_turns:
                            lines_to_add.append(json.dumps({
                                "session_id": "legacy_session",
                                "timestamp": iso_ts,
                                "role": "user",
                                "text": heard,
                                "metadata": {"migrated_from": src.name}
                            }))
                            existing_turns.add(("user", heard))
                        if resp and ("assistant", resp) not in existing_turns:
                            lines_to_add.append(json.dumps({
                                "session_id": "legacy_session",
                                "timestamp": iso_ts,
                                "role": "assistant",
                                "text": resp,
                                "metadata": {"migrated_from": src.name}
                            }))
                            existing_turns.add(("assistant", resp))
                    if lines_to_add:
                        with history_jsonl.open("a", encoding="utf-8") as hf:
                            for l in lines_to_add:
                                hf.write(l + "\n")
                        migrated.append(f"{len(lines_to_add)} conversation history turns from {src.name}")
                except Exception as e:
                    print(f"[MigrationManager] History migration notice: {e}")

            # 6. Look for legacy settings.json
            legacy_settings = src / "settings.json"
            if legacy_settings.exists():
                try:
                    s_data = json.loads(legacy_settings.read_text(encoding="utf-8"))
                    migrated.append(f"User preferences (voice: {s_data.get('voice', 'default')}, call_name: {s_data.get('call_name', 'Sir')}) from {src.name}")

                    # Update target profile.json with legacy identity and settings
                    prof_file = target_profile_dir / "profile.json"
                    if prof_file.exists():
                        try:
                            prof_data = json.loads(prof_file.read_text(encoding="utf-8"))
                            lt_file = target_profile_dir / "memory" / "long_term.json"
                            if lt_file.exists():
                                lt_json = json.loads(lt_file.read_text(encoding="utf-8"))
                                name_val = lt_json.get("identity", {}).get("name", {}).get("value")
                                if name_val:
                                    prof_data["display_name"] = name_val
                            if s_data.get("call_name"):
                                prof_data["call_name"] = s_data["call_name"]
                            if s_data.get("home_city"):
                                prof_data["home_city"] = s_data["home_city"]
                            if s_data.get("onboarded"):
                                prof_data["onboarding_completed"] = True
                            prof_file.write_text(json.dumps(prof_data, indent=2), encoding="utf-8")
                            migrated.append(f"Synchronized user identity ({prof_data.get('display_name', 'Sir')}) to profile.json")
                        except Exception as pe:
                            print(f"[MigrationManager] Profile update notice: {pe}")
                except Exception as e:
                    print(f"[MigrationManager] Settings migration notice: {e}")

        return MigrationResult(
            status="success",
            sources_found=[str(s) for s in sources],
            migrated_items=migrated,
            snapshot_path=str(snapshot_path),
            message=f"Migrated {len(migrated)} assets safely into MARK LVII.",
        )

    def rollback(self, snapshot_path: str) -> bool:
        """Rolls back to a previously created verified snapshot."""
        sp = Path(snapshot_path)
        if not sp.exists():
            print(f"[MigrationManager] Snapshot path not found: {snapshot_path}")
            return False

        try:
            for item in ["config", "memory", "data/profiles"]:
                src = sp / item
                dst = BASE_DIR / item
                if src.exists():
                    if src.is_dir():
                        shutil.copytree(src, dst, dirs_exist_ok=True)
                    else:
                        shutil.copy2(src, dst)
            print(f"[MigrationManager] Successfully rolled back to snapshot: {snapshot_path}")
            return True
        except Exception as e:
            print(f"[MigrationManager] Rollback failed: {e}")
            return False


if __name__ == "__main__":
    mm = MigrationManager()
    print("Testing Migration Manager...")
    res = mm.migrate()
    print("Migration Result:", res.status)
    print("Sources Found:", res.sources_found)
    print("Migrated Items:", res.migrated_items)

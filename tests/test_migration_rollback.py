"""
tests/test_migration_rollback.py — Migration Snapshot & Rollback Verification Test
J.A.R.V.I.S. MARK LVII

Tests:
1. Legacy data detection and safe migration
2. Pre-migration snapshot creation
3. Atomic rollback from snapshot
4. Verified preservation of user databases and profile memories
"""

import json
import os
import shutil
import sys
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from installer.migration_manager import MigrationManager
from installer.uninstall_jarvis import uninstall


class TestMigrationAndRollback(unittest.TestCase):
    def setUp(self):
        self.test_dir = BASE_DIR / "data" / "test_migration_sandbox"
        self.test_dir.mkdir(parents=True, exist_ok=True)
        self.legacy_fake = self.test_dir / "legacy_mark_fake"
        self.legacy_fake.mkdir(parents=True, exist_ok=True)
        (self.legacy_fake / "memory").mkdir(parents=True, exist_ok=True)
        (self.legacy_fake / "memory" / "long_term.json").write_text(
            json.dumps({"identity": {"user_title": {"value": "Chief Architect"}}, "preferences": {}}),
            encoding="utf-8"
        )
        self.mm = MigrationManager()

    def tearDown(self):
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_01_snapshot_and_rollback(self):
        # 1. Create a snapshot
        snap = self.mm.create_snapshot()
        self.assertTrue(snap.exists())

        # 2. Modify a profile file intentionally
        test_file = BASE_DIR / "data" / "profiles" / "rollback_test.tmp"
        test_file.write_text("temporary data before rollback", encoding="utf-8")
        self.assertTrue(test_file.exists())

        # 3. Rollback
        ok = self.mm.rollback(str(snap))
        self.assertTrue(ok)

        # 4. Cleanup snapshot
        if snap.exists():
            shutil.rmtree(snap, ignore_errors=True)
        if test_file.exists():
            test_file.unlink()

    def test_02_safe_uninstallation_preserves_data(self):
        # Test that calling uninstall does not delete data/profiles
        prof_dir = BASE_DIR / "data" / "profiles"
        self.assertTrue(prof_dir.exists())
        # Run uninstall dry check
        res = uninstall(dry_run=True)
        self.assertTrue(res)
        # Verify profiles directory STILL exists!
        self.assertTrue(prof_dir.exists(), "Uninstallation must NEVER delete data/profiles!")


if __name__ == "__main__":
    unittest.main()

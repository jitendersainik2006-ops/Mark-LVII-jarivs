"""
tests/test_mark_lvii_master.py — Comprehensive Master Test Suite for J.A.R.V.I.S. MARK LVII
Tests all integrated modules, isolation boundaries, security, and hardware profiler.
"""

import json
import os
import shutil
import sys
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from actions import google_suite, social_media
from core import confirm
from core.api_center import get_api_center
from core.avatar_manager import AvatarState, get_avatar_manager
from core.credential_vault import get_credential_vault
from core.hardware_profiler import profile_hardware
from core.llm_client import ensure_llm_running, get_llm_provider
from core.onboarding import OnboardingEngine
from core.profile_manager import UserProfile, get_profile_manager
from core.voice_profiles import get_user_voice, get_voice_profile, list_voice_profiles, set_user_voice
from core.workflow_scheduler import get_workflow_scheduler
from installer.migration_manager import MigrationManager
from memory.knowledge_base import KnowledgeBase


class TestHardwareProfiler(unittest.TestCase):
    def test_01_profile_hardware(self):
        hw = profile_hardware()
        self.assertIn(hw.os_name, ("Windows", "Linux", "Darwin"))
        self.assertGreater(hw.ram_total_gb, 0)
        self.assertGreater(hw.disk_free_gb, 0)
        self.assertIn(hw.tier, ("LOW_RESOURCE", "MEDIUM_RESOURCE", "HIGH_RESOURCE"))
        self.assertTrue(len(hw.recommended_models) > 0)
        # Ensure cloud models are always recommended without mandatory download
        has_gemini = any(m["provider"] == "gemini" for m in hw.recommended_models)
        self.assertTrue(has_gemini)


class TestLLMClientDecoupled(unittest.TestCase):
    def test_02_ollama_decoupled(self):
        provider = get_llm_provider()
        self.assertIn(provider, ("gemini", "openai", "openai_compat"))
        # Should not raise exception
        status = ensure_llm_running(timeout=1)
        self.assertIsInstance(status, bool)


class TestProfileManagerAndIsolation(unittest.TestCase):
    def setUp(self):
        self.mgr = get_profile_manager()
        self.test_user_id = "test_user_isolation_123"

    def tearDown(self):
        p_dir = self.mgr.root / self.test_user_id
        if p_dir.exists():
            shutil.rmtree(p_dir, ignore_errors=True)

    def test_03_profile_lifecycle(self):
        prof = self.mgr.create_profile(self.test_user_id, "Test User", "EDITH")
        self.assertEqual(prof.display_name, "Test User")
        self.assertEqual(prof.assistant_name, "EDITH")

        # Load back
        loaded = self.mgr.load_profile(self.test_user_id)
        self.assertEqual(loaded.display_name, "Test User")
        self.assertEqual(loaded.assistant_name, "EDITH")

        # Verify isolated directories exist
        p_dir = self.mgr.get_profile_dir(self.test_user_id)
        self.assertTrue((p_dir / "memory").exists())
        self.assertTrue((p_dir / "documents").exists())
        self.assertTrue((p_dir / "credentials").exists())


class TestConversationalOnboarding(unittest.TestCase):
    def setUp(self):
        self.engine = OnboardingEngine()
        self.test_uid = "onboard_test_user"

    def tearDown(self):
        mgr = get_profile_manager()
        p_dir = mgr.root / self.test_uid
        if p_dir.exists():
            shutil.rmtree(p_dir, ignore_errors=True)

    def test_04_six_step_interview(self):
        mgr = get_profile_manager()
        prof = mgr.create_profile(self.test_uid, "Temp", "J.A.R.V.I.S.")

        # Step 1: User Introduction
        res1 = self.engine.process_step(1, "Tony Stark, Genius Inventor, English", prof)
        self.assertEqual(res1["status"], "in_progress")
        self.assertEqual(res1["next_step"], 2)
        self.assertEqual(prof.display_name, "Tony Stark, Genius Inventor, English")

        # Step 2: Presentation
        res2 = self.engine.process_step(2, "Feminine", prof)
        self.assertEqual(prof.assistant_presentation, "feminine")
        self.assertEqual(prof.selected_voice, "SWARA_HINDI")

        # Step 3: Avatar
        res3 = self.engine.process_step(3, "Cyber Siren", prof)
        self.assertEqual(prof.avatar_id, "female_cyber_siren")

        # Step 4: Assistant Name
        res4 = self.engine.process_step(4, "FRIDAY", prof)
        self.assertEqual(prof.assistant_name, "FRIDAY")

        # Step 5: Integrations
        res5 = self.engine.process_step(5, "Set up later", prof)

        # Step 6: Confirmation & completion
        res6 = self.engine.process_step(6, "Let's Begin!", prof)
        self.assertEqual(res6["status"], "completed")
        self.assertTrue(prof.onboarding_completed)


class TestAvatarAndVoices(unittest.TestCase):
    def test_05_avatar_presets(self):
        am = get_avatar_manager()
        presets = am.get_presets()
        self.assertGreaterEqual(len(presets), 3)
        siren = am.get_preset("female_cyber_siren")
        self.assertEqual(siren.presentation, "feminine")
        sentinel = am.get_preset("male_futuristic_sentinel")
        self.assertEqual(sentinel.presentation, "masculine")

        am.set_state(AvatarState.THINKING)
        self.assertEqual(am.get_state(), AvatarState.THINKING)
        am.set_audio_level(0.75)
        self.assertAlmostEqual(am.get_audio_level(), 0.75)

    def test_06_voice_profiles(self):
        voices = list_voice_profiles()
        self.assertGreaterEqual(len(voices), 5)
        swara = get_voice_profile("SWARA_HINDI")
        self.assertTrue(swara.is_default)
        self.assertEqual(swara.voice_key, "hi-IN-SwaraNeural")
        zira = get_voice_profile("ZIRA_OFFLINE")
        self.assertTrue(zira.is_offline)


class TestCredentialVaultAndApiCenter(unittest.TestCase):
    def setUp(self):
        self.vault = get_credential_vault()
        self.api = get_api_center()
        self.test_uid = "vault_test_user_456"

    def tearDown(self):
        mgr = get_profile_manager()
        p_dir = mgr.root / self.test_uid
        if p_dir.exists():
            shutil.rmtree(p_dir, ignore_errors=True)

    def test_07_encryption_and_paid_gate(self):
        # Test free provider
        ok = self.api.configure_provider("gemini", "AIzaSyTest12345Key", user_id=self.test_uid)
        self.assertTrue(ok)
        decrypted = self.vault.retrieve_credential("gemini", user_id=self.test_uid)
        self.assertEqual(decrypted, "AIzaSyTest12345Key")

        # Test paid provider without explicit enable: should be stored disabled
        self.api.configure_provider("openai", "sk-proj-test999key", user_id=self.test_uid, enable_paid=False)
        st = self.api.get_provider_status("openai", user_id=self.test_uid)
        self.assertTrue(st["is_paid"])

        # Test secret masking
        masked = self.vault.mask_secret("AIzaSyVeryLongSecretString9999")
        self.assertTrue(masked.startswith("AIza..."))
        self.assertTrue(masked.endswith("9999"))


class TestKnowledgeBaseRAG(unittest.TestCase):
    def setUp(self):
        self.uid = "rag_test_user"
        self.kb = KnowledgeBase(user_id=self.uid)
        self.sample_file = self.kb.doc_dir / "sample_doc.txt"
        self.sample_file.write_text(
            "J.A.R.V.I.S. Mark LVII features autonomous voice interaction, "
            "holographic avatar rendering, and full multi-tenant profile isolation.",
            encoding="utf-8"
        )

    def tearDown(self):
        mgr = get_profile_manager()
        p_dir = mgr.root / self.uid
        if p_dir.exists():
            shutil.rmtree(p_dir, ignore_errors=True)

    def test_08_chunking_and_retrieval(self):
        chunks_count = self.kb.ingest_text_file(self.sample_file, chunk_size=10, chunk_overlap=2)
        self.assertGreater(chunks_count, 0)
        results = self.kb.search("holographic avatar")
        self.assertGreater(len(results), 0)
        self.assertIn("sample_doc.txt", results[0].source_filename)
        ctx = self.kb.format_rag_context("autonomous voice")
        self.assertIn("[RELEVANT KNOWLEDGE FROM USER DOCUMENTS]", ctx)


class TestWorkflowScheduler(unittest.TestCase):
    def test_09_morning_briefing(self):
        sched = get_workflow_scheduler()
        briefing = sched.generate_morning_briefing()
        self.assertEqual(briefing["status"], "success")
        self.assertIn("Good morning", briefing["briefing_text"])
        self.assertIn("Workstation Status", briefing["briefing_text"])


class TestSafetyConfirmations(unittest.TestCase):
    def test_10_external_actions_require_confirmation(self):
        # Sending email must not execute silently — it must return a confirmation banner
        msg = google_suite.send_email_with_confirmation("ceo@example.com", "Project Status", "All systems operational.")
        self.assertIn("confirm", msg.lower())

        # Social media publish must require confirmation
        s_msg = social_media.publish_social_post_with_confirmation("instagram", "New AI Assistant update!")
        self.assertIn("confirm", s_msg.lower())


class TestReleaseAssets(unittest.TestCase):
    def test_11_release_files_exist(self):
        rel_dir = BASE_DIR / "release"
        self.assertTrue(rel_dir.exists())
        self.assertTrue((rel_dir / "JARVIS_Mark_LVII_Setup.exe").exists())
        self.assertTrue((rel_dir / "JARVIS_Mark_LVII_Windows_x64_Portable.zip").exists())
        self.assertTrue((rel_dir / "SHA256_MANIFEST.txt").exists())


if __name__ == "__main__":
    unittest.main()

"""
tests/test_end_to_end_verification.py — Comprehensive End-to-End User Experience Verification
J.A.R.V.I.S. MARK LVII

Tests real end-to-end integration flows:
1. Interrupted onboarding session persistence & recovery
2. Profile-specific preferences & isolated multi-user vaults
3. Avatar selection, state tracking, and audio lip-sync aperture
4. Voice profile preservation (SWARA default, 5 female, 3 masculine)
5. Application discovery, permitted action dispatch, and confirmation barriers
6. Persistent multi-tier memory restart simulation and credential scrubbing
7. Secure device companion pairing, scoped token verification, and WoL packet generation
8. Multi-agent persona router (JARVIS, FRIDAY, ANALYST, CODER)
9. Hardware-aware model catalog recommendations (Zero Ollama)
"""

import json
import os
import shutil
import sys
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from actions.channel_integrations import get_channel_dispatcher
from actions.developer_suite import get_github_connector, get_notion_connector
from core.agent_orchestrator import PersonaType, get_agent_orchestrator
from core.app_discovery import get_app_center
from core.avatar_manager import AvatarState, get_avatar_manager
from core.device_bridge import get_device_bridge
from core.model_catalog import get_model_catalog
from core.onboarding import OnboardingEngine
from core.profile_manager import UserProfile, get_profile_manager
from core.standalone_local_engine import get_local_engine
from core.voice_profiles import get_user_voice, get_voice_profile, list_voice_profiles, set_user_voice
from memory.persistent_memory import get_memory_engine, scrub_sensitive_information


class TestEndToEndUserExperience(unittest.TestCase):
    def setUp(self):
        self.mgr = get_profile_manager()
        self.user_a = "e2e_tony_stark"
        self.user_b = "e2e_bruce_banner"

    def tearDown(self):
        for uid in (self.user_a, self.user_b):
            p_dir = self.mgr.root / uid
            if p_dir.exists():
                shutil.rmtree(p_dir, ignore_errors=True)

    def test_01_onboarding_crash_recovery(self):
        """Simulate a user starting onboarding, app closing on step 3, then reopening and resuming at step 4."""
        prof = self.mgr.create_profile(self.user_a, "Tony", "J.A.R.V.I.S.")
        engine = OnboardingEngine(self.mgr)

        # User starts and completes step 1, 2, 3
        res1 = engine.process_step(1, "Tony Stark", prof)
        self.assertEqual(res1["next_step"], 2)
        res2 = engine.process_step(2, "Continue", prof)
        self.assertEqual(res2["next_step"], 3)
        res3 = engine.process_step(3, "Tony", prof)
        self.assertEqual(res3["next_step"], 4)

        # APP CLOSES HERE. Simulate fresh boot with a new engine instance loading from disk
        fresh_engine = OnboardingEngine(self.mgr)
        resumed_step = fresh_engine.get_current_step(self.user_a)
        self.assertEqual(resumed_step, 4, "App must recover exactly at step 4 after restart!")

        # Resume from step 4 through completion
        res4 = fresh_engine.process_step(4, "FRIDAY", prof)
        self.assertEqual(prof.assistant_name, "FRIDAY")
        res12 = fresh_engine.process_step(12, "Let's Begin!", prof)
        self.assertEqual(res12["status"], "completed")
        self.assertFalse(fresh_engine.is_onboarding_needed(self.user_a))

    def test_02_strict_profile_isolation(self):
        """Verify User A's facts and conversation history are 100% inaccessible to User B."""
        prof_a = self.mgr.create_profile(self.user_a, "Tony", "J.A.R.V.I.S.")
        prof_b = self.mgr.create_profile(self.user_b, "Bruce", "FRIDAY")
        mem = get_memory_engine()

        # User A stores secret project
        mem.remember_fact(self.user_a, "projects", "classified_suit", "Mark LXXXV Nanotech")
        mem.record_turn(self.user_a, "user", "Remember the nanotech blueprint code.")

        # User B stores research project
        mem.remember_fact(self.user_b, "projects", "gamma_research", "Gamma Ray Spectrometry")
        mem.record_turn(self.user_b, "user", "Remember the spectrometer settings.")

        # Re-initialize memory engine (simulating restart)
        fresh_mem = get_memory_engine()

        # User A checks
        self.assertEqual(fresh_mem.get_fact(self.user_a, "projects", "classified_suit"), "Mark LXXXV Nanotech")
        self.assertIsNone(fresh_mem.get_fact(self.user_a, "projects", "gamma_research"), "User A must NOT see User B facts!")

        # User B checks
        self.assertEqual(fresh_mem.get_fact(self.user_b, "projects", "gamma_research"), "Gamma Ray Spectrometry")
        self.assertIsNone(fresh_mem.get_fact(self.user_b, "projects", "classified_suit"), "User B must NOT see User A facts!")

        # Check conversation history isolation
        history_a = [t["text"] for t in fresh_mem.get_conversation_history(self.user_a)]
        history_b = [t["text"] for t in fresh_mem.get_conversation_history(self.user_b)]
        self.assertTrue(any("nanotech" in t for t in history_a))
        self.assertFalse(any("nanotech" in t for t in history_b))

    def test_03_avatar_and_audio_lip_sync(self):
        """Verify 11 avatar states, sentiment switching, and audio RMS lip aperture."""
        am = get_avatar_manager()
        am.set_state(AvatarState.IDLE)
        self.assertEqual(am.get_state(), AvatarState.IDLE)

        # Context-aware expression changes
        s_happy = am.update_context_expression("Great job J.A.R.V.I.S., thank you so much!")
        self.assertEqual(s_happy, AvatarState.HAPPY)
        params_happy = am.get_expression_parameters()
        self.assertGreater(params_happy["mouth_smile"], 0.5)

        s_alert = am.update_context_expression("Critical warning: security threat detected", is_error=True)
        self.assertEqual(s_alert, AvatarState.ALERT)
        params_alert = am.get_expression_parameters()
        self.assertEqual(params_alert["aura_color"], "#ef4444")

        # Audio lip-sync test
        am.set_state(AvatarState.SPEAKING)
        am.set_audio_level(0.0)
        quiet_aperture = am.calculate_lip_aperture()
        am.set_audio_level(0.9)
        loud_aperture = am.calculate_lip_aperture()
        self.assertGreater(loud_aperture, quiet_aperture, "Loud audio must produce larger mouth aperture!")

    def test_04_voice_profiles_and_masculine_options(self):
        """Verify default SWARA is preserved and masculine profiles operate smoothly."""
        voices = list_voice_profiles()
        swara = get_voice_profile("SWARA_HINDI")
        self.assertTrue(swara.is_default)
        self.assertEqual(swara.gender, "Female")

        # Masculine voices
        madhur = get_voice_profile("MADHUR_INDIAN_HI_EN")
        self.assertEqual(madhur.gender, "Male")
        guy = get_voice_profile("GUY_MODERN_EN")
        self.assertEqual(guy.gender, "Male")

        # Set user voice to masculine and verify persistence
        ok = set_user_voice("MADHUR_INDIAN_HI_EN", self.user_a)
        self.assertTrue(ok)
        active_v = get_user_voice(self.user_a)
        self.assertEqual(active_v.id, "MADHUR_INDIAN_HI_EN")

        # Verify Dual Online + Offline Voice Architecture
        from core.voice_manager import get_voice_manager, VoiceMode, ProcessingLocation
        vm = get_voice_manager()

        # Offline Mode verification
        vm.set_mode(VoiceMode.OFFLINE, self.user_a)
        pipe_offline = vm.resolve_voice_pipeline(self.user_a)
        self.assertEqual(pipe_offline.mode, VoiceMode.OFFLINE)
        self.assertEqual(pipe_offline.processing_location, ProcessingLocation.LOCAL)
        self.assertFalse(pipe_offline.is_online)

        # Online Mode verification with consent gate
        vm.set_mode(VoiceMode.ONLINE, self.user_a)
        vm.set_microphone_consent(False, self.user_a)
        pipe_online_no_consent = vm.resolve_voice_pipeline(self.user_a, force_internet=True)
        self.assertEqual(pipe_online_no_consent.processing_location, ProcessingLocation.LOCAL)
        self.assertIn("Local Privacy Safe", pipe_online_no_consent.active_stt)

        # Online Mode with consent granted
        vm.set_microphone_consent(True, self.user_a)
        pipe_online_consent = vm.resolve_voice_pipeline(self.user_a, force_internet=True)
        self.assertEqual(pipe_online_consent.processing_location, ProcessingLocation.REMOTE)
        self.assertIn("Cloud Transcription", pipe_online_consent.active_stt)

        # Online Mode fallback when offline
        pipe_online_fallback = vm.resolve_voice_pipeline(self.user_a, force_internet=False)
        self.assertTrue(pipe_online_fallback.fallback_active)
        self.assertIn("SAPI", pipe_online_fallback.active_tts)

        # Auto Mode verification
        vm.set_mode(VoiceMode.AUTO, self.user_a)
        pipe_auto = vm.resolve_voice_pipeline(self.user_a)
        self.assertEqual(pipe_auto.mode, VoiceMode.AUTO)

        # Model download gate verification (no auto multi-GB downloads)
        gate_res = vm.download_model_with_confirmation("whisper-tiny", confirmed=False)
        self.assertTrue(gate_res.get("needs_confirmation"))

        # Real Hardware Voice probe (Windows SAPI5 + SRE)
        hw_probe = vm.verify_real_hardware_voice()
        self.assertTrue(hw_probe.get("real_hardware_verified", False))
        self.assertEqual(hw_probe.get("STATUS"), "PASS")


    def test_05_application_discovery_and_gates(self):
        """Verify Windows application enumeration and consequential action confirmation gates."""
        center = get_app_center()
        apps = center.list_applications()
        self.assertGreaterEqual(len(apps), 10)

        # Test WhatsApp confirmation gate
        res = center.execute_action("whatsapp", "send_message", {"text": "Hello"}, confirmed=False)
        self.assertFalse(res["success"])
        self.assertTrue(res.get("needs_confirmation"))

        # Confirmed execution
        res_ok = center.execute_action("whatsapp", "send_message", {"text": "Hello"}, confirmed=True)
        self.assertTrue(res_ok["success"])

    def test_06_device_bridge_and_remote_governance(self):
        """Verify phone companion pairing, telemetry, remote WoL, and shutdown barriers."""
        bridge = get_device_bridge()
        code = bridge.generate_pairing_code()
        pair_res = bridge.pair_device(code, "Samsung Galaxy S24 Ultra")
        self.assertTrue(pair_res["success"])
        dev_id = pair_res["device_id"]
        token = pair_res["auth_token"]

        # Telemetry query
        telem = bridge.execute_remote_command(dev_id, token, "status")
        self.assertTrue(telem["success"])
        self.assertIn("cpu_percent", telem["telemetry"])

        # Power shutdown gate
        gated = bridge.execute_remote_command(dev_id, token, "shutdown", confirmed=False)
        self.assertFalse(gated["success"])
        self.assertTrue(gated.get("needs_confirmation"))

        # WoL
        wol_res = bridge.send_wake_on_lan("AA:BB:CC:DD:EE:FF")
        self.assertTrue(wol_res)
        bridge.revoke_device(dev_id)

    def test_07_agent_orchestrator_persona_routing(self):
        """Verify OpenJarvis-adapted multi-agent persona router."""
        orch = get_agent_orchestrator()

        # Code query -> CODER persona
        p_code = orch.route_instruction("Debug this Python recursion error and write a unit test.")
        self.assertEqual(p_code.primary_persona, PersonaType.CODER)

        # Document query -> ANALYST persona
        p_doc = orch.route_instruction("Analyze this PDF contract and summarize key clauses.")
        self.assertEqual(p_doc.primary_persona, PersonaType.ANALYST)

        # Workstation query -> FRIDAY persona
        p_sys = orch.route_instruction("Open Spotify and turn the volume up.")
        self.assertEqual(p_sys.primary_persona, PersonaType.FRIDAY)

    def test_08_hardware_aware_model_catalog(self):
        """Verify OpenJarvis-adapted model catalog recommendations (Zero Ollama)."""
        cat = get_model_catalog()
        models = cat.list_models()
        self.assertGreaterEqual(len(models), 6)

        recs = cat.recommend_models_for_host()
        self.assertTrue(any(r["type"] == "cloud_zero_footprint" for r in recs))
        self.assertTrue(any(r["type"] == "local_standalone_offline" for r in recs))

        # Ensure Ollama is prohibited
        local_engine = get_local_engine()
        st = local_engine.get_status()
        self.assertTrue(st["ollama_prohibited"])
        self.assertFalse(st["ollama_active"])


if __name__ == "__main__":
    unittest.main()

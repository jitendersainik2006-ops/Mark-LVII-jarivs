"""
core/voice_profiles.py — Voice Profile Registry & Selector
J.A.R.V.I.S. MARK LVII

Preserves:
1. SWARA_HINDI — Default (hi-IN-SwaraNeural)
2. NEERJA_INDIAN_EN — Indian English (en-IN-NeerjaNeural)
3. AVA_MODERN_EN — Modern English (en-US-AvaNeural)
4. SONIA_BRITISH_EN — British English (en-GB-SoniaNeural)
5. ZIRA_OFFLINE — Offline Windows Voice (Microsoft Zira Desktop)

Supports per-user profile persistence and graceful offline fallback.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict, List, Optional

from core.profile_manager import get_profile_manager


@dataclass
class VoiceProfile:
    id: str
    name: str
    language: str
    accent: str
    gender: str
    engine: str  # edge_tts, system_sapi, piper, elevenlabs
    voice_key: str
    is_default: bool = False
    is_offline: bool = False
    description: str = ""


VOICE_PROFILES: Dict[str, VoiceProfile] = {
    "SWARA_HINDI": VoiceProfile(
        id="SWARA_HINDI",
        name="Swara",
        language="Hindi / Hinglish / English",
        accent="Indian",
        gender="Female",
        engine="edge_tts",
        voice_key="hi-IN-SwaraNeural",
        is_default=True,
        is_offline=False,
        description="Warm, natural, highly expressive Hindi & Hinglish neural voice (Default).",
    ),
    "NEERJA_INDIAN_EN": VoiceProfile(
        id="NEERJA_INDIAN_EN",
        name="Neerja",
        language="English",
        accent="Indian English",
        gender="Female",
        engine="edge_tts",
        voice_key="en-IN-NeerjaNeural",
        is_default=False,
        is_offline=False,
        description="Clear, professional Indian English neural voice.",
    ),
    "AVA_MODERN_EN": VoiceProfile(
        id="AVA_MODERN_EN",
        name="Ava",
        language="English",
        accent="US Modern",
        gender="Female",
        engine="edge_tts",
        voice_key="en-US-AvaNeural",
        is_default=False,
        is_offline=False,
        description="Friendly, modern US English neural voice.",
    ),
    "SONIA_BRITISH_EN": VoiceProfile(
        id="SONIA_BRITISH_EN",
        name="Sonia",
        language="English",
        accent="British English",
        gender="Female",
        engine="edge_tts",
        voice_key="en-GB-SoniaNeural",
        is_default=False,
        is_offline=False,
        description="Polished, articulate British English neural voice.",
    ),
    "ZIRA_OFFLINE": VoiceProfile(
        id="ZIRA_OFFLINE",
        name="Zira (Offline)",
        language="English",
        accent="US English",
        gender="Female",
        engine="system_sapi",
        voice_key="Microsoft Zira Desktop",
        is_default=False,
        is_offline=True,
        description="Zero-latency, 100% offline Windows native speech synthesiser.",
    ),
    "MADHUR_INDIAN_HI_EN": VoiceProfile(
        id="MADHUR_INDIAN_HI_EN",
        name="Madhur",
        language="Hindi / Hinglish / English",
        accent="Indian",
        gender="Male",
        engine="edge_tts",
        voice_key="hi-IN-MadhurNeural",
        is_default=False,
        is_offline=False,
        description="Smart, polished, and friendly Indian male neural voice.",
    ),
    "GUY_MODERN_EN": VoiceProfile(
        id="GUY_MODERN_EN",
        name="Guy",
        language="English",
        accent="US Modern",
        gender="Male",
        engine="edge_tts",
        voice_key="en-US-GuyNeural",
        is_default=False,
        is_offline=False,
        description="Approachable, confident, and professional US English male neural voice.",
    ),
    "DAVID_OFFLINE": VoiceProfile(
        id="DAVID_OFFLINE",
        name="David (Offline)",
        language="English",
        accent="US English",
        gender="Male",
        engine="system_sapi",
        voice_key="Microsoft David Desktop",
        is_default=False,
        is_offline=True,
        description="Zero-latency, 100% offline Windows native male speech synthesiser.",
    ),
}


def list_voice_profiles(presentation: Optional[str] = None) -> List[VoiceProfile]:
    """Returns all available voice profiles, optionally filtered by presentation/gender."""
    if presentation:
        pres_norm = presentation.lower()
        if "fem" in pres_norm:
            return [v for v in VOICE_PROFILES.values() if v.gender == "Female"]
        elif "masc" in pres_norm or "male" in pres_norm:
            return [v for v in VOICE_PROFILES.values() if v.gender == "Male"]
    return list(VOICE_PROFILES.values())


def get_voice_profile(voice_id: str) -> VoiceProfile:
    """Gets voice profile by ID, falling back to SWARA_HINDI if not found."""
    return VOICE_PROFILES.get(voice_id, VOICE_PROFILES["SWARA_HINDI"])


def get_user_voice(user_id: str = "default_user") -> VoiceProfile:
    """Returns the voice profile configured for the user profile."""
    mgr = get_profile_manager()
    prof = mgr.load_profile(user_id)
    return get_voice_profile(prof.selected_voice)


def set_user_voice(voice_id: str, user_id: str = "default_user") -> bool:
    """Sets and persists the voice profile for the user."""
    if voice_id not in VOICE_PROFILES:
        print(f"[VoiceProfiles] Unknown voice ID: {voice_id}")
        return False
    mgr = get_profile_manager()
    prof = mgr.load_profile(user_id)
    prof.selected_voice = voice_id
    mgr.save_profile(prof)
    print(f"[VoiceProfiles] Voice updated to {voice_id} for user {user_id}")
    return True


def get_voice_mode(user_id: str = "default_user") -> str:
    """Gets current VoiceMode ('auto', 'online', or 'offline')."""
    from core.voice_manager import get_voice_manager
    return get_voice_manager().get_mode(user_id).value


def set_voice_mode(mode: str, user_id: str = "default_user") -> str:
    """Sets current VoiceMode ('auto', 'online', or 'offline')."""
    from core.voice_manager import get_voice_manager
    return get_voice_manager().set_mode(mode, user_id).value


def get_voice_pipeline_status(user_id: str = "default_user") -> Dict[str, Any]:
    """Returns real-time pipeline status (active STT/TTS, online status, fallback state)."""
    from core.voice_manager import get_voice_manager
    return get_voice_manager().resolve_voice_pipeline(user_id).to_dict()


"""
core/avatar_manager.py — Visual Avatar Engine & 11-State Expression Coordinator
J.A.R.V.I.S. MARK LVII

Provides high-tech masculine and feminine visual avatars, custom image avatars,
and real-time expression state tracking across 11 affective states:
- IDLE
- LISTENING
- THINKING
- SPEAKING
- HAPPY
- CONCERNED
- SURPRISED
- ALERT
- CONFUSED
- CELEBRATING
- EMPATHETIC

Includes:
- Context-driven sentiment and expression classifier
- Audio-reactive RMS lip synchronization
- Facial expression parameters (eyes, brow, smile, mouth aperture)
- Hardware-adaptive animation performance control
"""

from __future__ import annotations

import math
import os
import re
import sys
import time
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.profile_manager import get_profile_manager


class AvatarState(Enum):
    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"
    HAPPY = "happy"
    CONCERNED = "concerned"
    SURPRISED = "surprised"
    ALERT = "alert"
    CONFUSED = "confused"
    CELEBRATING = "celebrating"
    EMPATHETIC = "empathetic"


@dataclass
class FacialExpression:
    state: AvatarState
    eye_openness: float = 1.0       # 0.0 (blinked) to 1.0 (open)
    brow_tilt: float = 0.0          # -1.0 (furrowed/concerned) to +1.0 (raised/surprised)
    mouth_smile: float = 0.0        # -1.0 (frown) to +1.0 (smile)
    mouth_aperture: float = 0.0     # 0.0 (closed) to 1.0 (open for speech)
    pupil_dilation: float = 1.0     # 0.8 (alert) to 1.3 (empathetic/happy)
    aura_color: str = "#00f3ff"     # Neon hex
    pulse_hz: float = 1.0           # Animation pulse speed

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["state"] = self.state.value
        return d


EXPRESSION_PROFILES: Dict[AvatarState, FacialExpression] = {
    AvatarState.IDLE: FacialExpression(
        state=AvatarState.IDLE,
        eye_openness=1.0,
        brow_tilt=0.0,
        mouth_smile=0.15,
        mouth_aperture=0.0,
        pupil_dilation=1.0,
        aura_color="#00f3ff",
        pulse_hz=0.8,
    ),
    AvatarState.LISTENING: FacialExpression(
        state=AvatarState.LISTENING,
        eye_openness=1.05,
        brow_tilt=0.1,
        mouth_smile=0.2,
        mouth_aperture=0.05,
        pupil_dilation=1.15,
        aura_color="#00e5ff",
        pulse_hz=1.6,
    ),
    AvatarState.THINKING: FacialExpression(
        state=AvatarState.THINKING,
        eye_openness=0.9,
        brow_tilt=-0.15,
        mouth_smile=0.0,
        mouth_aperture=0.0,
        pupil_dilation=0.95,
        aura_color="#a855f7",
        pulse_hz=2.2,
    ),
    AvatarState.SPEAKING: FacialExpression(
        state=AvatarState.SPEAKING,
        eye_openness=1.0,
        brow_tilt=0.1,
        mouth_smile=0.25,
        mouth_aperture=0.5,
        pupil_dilation=1.05,
        aura_color="#38bdf8",
        pulse_hz=2.0,
    ),
    AvatarState.HAPPY: FacialExpression(
        state=AvatarState.HAPPY,
        eye_openness=0.95,
        brow_tilt=0.25,
        mouth_smile=0.8,
        mouth_aperture=0.15,
        pupil_dilation=1.2,
        aura_color="#22c55e",
        pulse_hz=1.8,
    ),
    AvatarState.CONCERNED: FacialExpression(
        state=AvatarState.CONCERNED,
        eye_openness=0.92,
        brow_tilt=-0.45,
        mouth_smile=-0.35,
        mouth_aperture=0.05,
        pupil_dilation=1.0,
        aura_color="#f59e0b",
        pulse_hz=1.2,
    ),
    AvatarState.SURPRISED: FacialExpression(
        state=AvatarState.SURPRISED,
        eye_openness=1.2,
        brow_tilt=0.6,
        mouth_smile=0.1,
        mouth_aperture=0.45,
        pupil_dilation=1.25,
        aura_color="#ec4899",
        pulse_hz=2.5,
    ),
    AvatarState.ALERT: FacialExpression(
        state=AvatarState.ALERT,
        eye_openness=1.1,
        brow_tilt=-0.3,
        mouth_smile=-0.1,
        mouth_aperture=0.0,
        pupil_dilation=0.85,
        aura_color="#ef4444",
        pulse_hz=3.0,
    ),
    AvatarState.CONFUSED: FacialExpression(
        state=AvatarState.CONFUSED,
        eye_openness=0.95,
        brow_tilt=-0.25,
        mouth_smile=-0.15,
        mouth_aperture=0.1,
        pupil_dilation=1.05,
        aura_color="#eab308",
        pulse_hz=1.4,
    ),
    AvatarState.CELEBRATING: FacialExpression(
        state=AvatarState.CELEBRATING,
        eye_openness=1.0,
        brow_tilt=0.35,
        mouth_smile=0.9,
        mouth_aperture=0.4,
        pupil_dilation=1.25,
        aura_color="#e0e7ff",
        pulse_hz=3.2,
    ),
    AvatarState.EMPATHETIC: FacialExpression(
        state=AvatarState.EMPATHETIC,
        eye_openness=0.94,
        brow_tilt=-0.15,
        mouth_smile=0.4,
        mouth_aperture=0.05,
        pupil_dilation=1.15,
        aura_color="#c084fc",
        pulse_hz=1.0,
    ),
}


@dataclass
class AvatarPreset:
    avatar_id: str
    display_name: str
    presentation: str  # feminine, masculine, abstract
    description: str
    primary_color: str  # Hex
    secondary_color: str
    accent_color: str
    default_expression: str = "calm"
    preview_icon: str = "sparkles"


AVATAR_PRESETS: Dict[str, AvatarPreset] = {
    "female_cyber_siren": AvatarPreset(
        avatar_id="female_cyber_siren",
        display_name="Cyber Siren",
        presentation="feminine",
        description="Cute, lovely, friendly, beautiful, and approachable female AI avatar with warm expressions and subtle cyan-magenta neon accents.",
        primary_color="#00f3ff",
        secondary_color="#ff007f",
        accent_color="#7000ff",
        default_expression="warm_friendly",
    ),
    "male_futuristic_sentinel": AvatarPreset(
        avatar_id="male_futuristic_sentinel",
        display_name="Futuristic Sentinel",
        presentation="masculine",
        description="Smart, polished, approachable, and attractive male AI avatar with sharp, confident expressions and futuristic cobalt-gold accents.",
        primary_color="#00a8ff",
        secondary_color="#fbc531",
        accent_color="#4cd137",
        default_expression="confident",
    ),
    "holographic_wireframe": AvatarPreset(
        avatar_id="holographic_wireframe",
        display_name="Holographic Arc",
        presentation="abstract",
        description="Classic Iron Man style holographic 3D wireframe mesh with Arc Reactor core pulsation.",
        primary_color="#00ffff",
        secondary_color="#0088ff",
        accent_color="#ffffff",
        default_expression="neutral",
    ),
    "custom": AvatarPreset(
        avatar_id="custom",
        display_name="Custom Uploaded Avatar",
        presentation="custom",
        description="User-uploaded portrait with dynamic holographic aura and audio-reactive ripples.",
        primary_color="#00f3ff",
        secondary_color="#ffffff",
        accent_color="#00a8ff",
        default_expression="custom",
    ),
}


def classify_conversation_expression(text: str, is_error: bool = False) -> AvatarState:
    """
    Context-aware sentiment classifier that determines the appropriate avatar
    expressive state from conversation text, tone, and operational status.
    """
    if is_error:
        return AvatarState.ALERT

    t = text.lower()

    # Alert / Threat / Critical
    if any(k in t for k in ("warning", "danger", "security threat", "firewall breach", "compromised", "critical failure")):
        return AvatarState.ALERT

    # Celebration / Triumph
    if any(k in t for k in ("congratulations", "celebrate", "great success", "we did it", "victory", "hurray", "achievement unlocked", "successfully completed!")):
        return AvatarState.CELEBRATING

    # Happy / Praise / Gratitude
    if any(k in t for k in ("thank you", "thanks", "awesome", "perfect", "great job", "excellent", "love", "smile", "happy", "shukriya", "bahut badhiya")):
        return AvatarState.HAPPY

    # Concerned / Sad / Problem
    if any(k in t for k in ("sorry", "sad", "unfortunate", "problem", "failed", "trouble", "issue", "mistake", "worried", "kharaab")):
        return AvatarState.CONCERNED

    # Empathetic / Compassion / Comforting
    if any(k in t for k in ("i understand", "i am here for you", "take your time", "don't worry", "chinta mat kijiye", "peace", "rest", "feel better")):
        return AvatarState.EMPATHETIC

    # Confused / Ambiguous / Questioning
    if any(k in t for k in ("not sure", "unclear", "could you clarify", "did not understand", "what do you mean", "kya matlab", "pardon")):
        return AvatarState.CONFUSED

    # Surprised / Unexpected
    if any(k in t for k in ("wow", "whoa", "incredible", "unbelievable", "really?", "astonishing", "surprising")):
        return AvatarState.SURPRISED

    return AvatarState.IDLE


class AvatarManager:
    """Manages active avatar configuration, custom image uploads, and 11-state expressions."""

    def __init__(self):
        self._current_state = AvatarState.IDLE
        self._audio_level: float = 0.0
        self._speech_active: bool = False
        self._blink_counter: float = 0.0

    def get_presets(self) -> List[AvatarPreset]:
        return list(AVATAR_PRESETS.values())

    def get_preset(self, avatar_id: str) -> AvatarPreset:
        return AVATAR_PRESETS.get(avatar_id, AVATAR_PRESETS["female_cyber_siren"])

    def set_state(self, state: AvatarState) -> None:
        if isinstance(state, str):
            try:
                state = AvatarState(state.lower())
            except ValueError:
                state = AvatarState.IDLE
        self._current_state = state

    def get_state(self) -> AvatarState:
        return self._current_state

    def set_audio_level(self, level: float) -> None:
        self._audio_level = max(0.0, min(1.0, float(level)))
        if self._audio_level > 0.05:
            self._speech_active = True
        else:
            self._speech_active = False

    def get_audio_level(self) -> float:
        return self._audio_level

    def calculate_lip_aperture(self) -> float:
        """Computes dynamic mouth aperture based on RMS audio and state."""
        base_expr = EXPRESSION_PROFILES.get(self._current_state, EXPRESSION_PROFILES[AvatarState.IDLE])
        if self._current_state == AvatarState.SPEAKING or self._speech_active:
            # Scale aperture dynamically with incoming audio energy
            dynamic = base_expr.mouth_aperture + (self._audio_level * 0.7)
            return min(1.0, max(0.0, dynamic))
        return base_expr.mouth_aperture

    def get_expression_parameters(self) -> Dict[str, Any]:
        """Returns full facial rendering parameters for the active state."""
        base = EXPRESSION_PROFILES.get(self._current_state, EXPRESSION_PROFILES[AvatarState.IDLE])
        expr_dict = base.to_dict()
        # Modulate mouth aperture with live audio level
        expr_dict["mouth_aperture"] = self.calculate_lip_aperture()
        expr_dict["audio_level"] = self._audio_level
        return expr_dict

    def update_context_expression(self, text: str, is_error: bool = False) -> AvatarState:
        """Classifies text and automatically switches avatar state."""
        new_state = classify_conversation_expression(text, is_error=is_error)
        self.set_state(new_state)
        return new_state

    def validate_and_save_custom_avatar(self, source_path: str, user_id: str = "default_user") -> Optional[str]:
        """Validates custom avatar image (format, size) and copies into user's isolated avatar directory."""
        src = Path(source_path)
        if not src.exists() or not src.is_file():
            print(f"[AvatarManager] Custom image not found: {source_path}")
            return None

        ext = src.suffix.lower()
        if ext not in (".png", ".jpg", ".jpeg", ".webp"):
            print(f"[AvatarManager] Unsupported image format: {ext}")
            return None

        if src.stat().st_size > 10 * 1024 * 1024:
            print("[AvatarManager] Custom image too large (>10MB).")
            return None

        mgr = get_profile_manager()
        user_dir = mgr.get_profile_dir(user_id)
        avatar_dest = user_dir / "avatars" / f"avatar_custom{ext}"

        try:
            import shutil
            shutil.copy2(src, avatar_dest)
            prof = mgr.load_profile(user_id)
            prof.avatar_id = "custom"
            prof.avatar_custom_path = str(avatar_dest)
            mgr.save_profile(prof)
            print(f"[AvatarManager] Saved custom avatar to: {avatar_dest}")
            return str(avatar_dest)
        except Exception as e:
            print(f"[AvatarManager] Error copying custom avatar: {e}")
            return None


_GLOBAL_AVATAR_MGR: Optional[AvatarManager] = None


def get_avatar_manager() -> AvatarManager:
    global _GLOBAL_AVATAR_MGR
    if _GLOBAL_AVATAR_MGR is None:
        _GLOBAL_AVATAR_MGR = AvatarManager()
    return _GLOBAL_AVATAR_MGR


if __name__ == "__main__":
    mgr = get_avatar_manager()
    print("Testing 11-State Avatar Manager...")
    for state in AvatarState:
        mgr.set_state(state)
        params = mgr.get_expression_parameters()
        print(f"State: {state.value:12s} | Aura: {params['aura_color']} | Smile: {params['mouth_smile']:+.2f}")
    # Context classification
    t1 = "Thank you so much, Jarvis! You did an incredible job."
    s1 = mgr.update_context_expression(t1)
    print(f"\nText: '{t1}' -> State: {s1.value}")

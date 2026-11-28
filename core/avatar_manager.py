"""
core/avatar_manager.py — Visual Avatar Engine & Expression State Coordinator
J.A.R.V.I.S. MARK LVII

Provides high-tech masculine and feminine visual avatars, custom image avatars,
and real-time expression state tracking (IDLE, LISTENING, THINKING, SPEAKING).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.profile_manager import get_profile_manager


class AvatarState(Enum):
    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"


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
        description="Cute, pretty, elegant female AI avatar with friendly, warm expressions and subtle cyan-magenta neon accents.",
        primary_color="#00f3ff",
        secondary_color="#ff007f",
        accent_color="#7000ff",
        default_expression="warm_friendly",
    ),
    "male_futuristic_sentinel": AvatarPreset(
        avatar_id="male_futuristic_sentinel",
        display_name="Futuristic Sentinel",
        presentation="masculine",
        description="Smart and attractive male AI avatar with sharp, confident expressions and futuristic cobalt-gold accents.",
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


class AvatarManager:
    """Manages active avatar configuration, custom image uploads, and states."""

    def __init__(self):
        self._current_state = AvatarState.IDLE
        self._audio_level: float = 0.0

    def get_presets(self) -> List[AvatarPreset]:
        return list(AVATAR_PRESETS.values())

    def get_preset(self, avatar_id: str) -> AvatarPreset:
        return AVATAR_PRESETS.get(avatar_id, AVATAR_PRESETS["female_cyber_siren"])

    def set_state(self, state: AvatarState) -> None:
        self._current_state = state

    def get_state(self) -> AvatarState:
        return self._current_state

    def set_audio_level(self, level: float) -> None:
        self._audio_level = max(0.0, min(1.0, level))

    def get_audio_level(self) -> float:
        return self._audio_level

    def validate_and_save_custom_avatar(self, source_path: str, user_id: str = "default_user") -> Optional[str]:
        """
        Validates custom avatar image (format, size) and copies into user's isolated avatar directory.
        Returns the persistent path or None if invalid.
        """
        src = Path(source_path)
        if not src.exists() or not src.is_file():
            print(f"[AvatarManager] Custom image not found: {source_path}")
            return None

        # Check extension
        ext = src.suffix.lower()
        if ext not in (".png", ".jpg", ".jpeg", ".webp"):
            print(f"[AvatarManager] Unsupported image format: {ext}")
            return None

        # Check file size (max 10MB)
        if src.stat().st_size > 10 * 1024 * 1024:
            print("[AvatarManager] Custom image too large (>10MB).")
            return None

        mgr = get_profile_manager()
        user_dir = mgr.get_profile_dir(user_id)
        avatar_dest = user_dir / "avatars" / f"avatar_custom{ext}"

        try:
            import shutil
            shutil.copy2(src, avatar_dest)
            # Update user profile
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

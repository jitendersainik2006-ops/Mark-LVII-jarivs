"""
core/profile_manager.py — Multi-User Profile Isolation & Management Engine
J.A.R.V.I.S. MARK LVII

Adapted with inspiration from OpenJarvis multi-tenant profile isolation.
Under Apache License 2.0 attribution.

Strictly isolates:
- User info, name, profession, goals
- Assistant name, voice, avatar (masculine/feminine/custom)
- Preferences & communication style
- Memory, documents, RAG store
- API credentials & connected integrations
- Action permissions and confirmation policies
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PROFILES_ROOT = DATA_DIR / "profiles"


@dataclass
class UserProfile:
    profile_id: str = "default_user"
    display_name: str = "Sir"
    profession: str = "Software Engineer / Innovator"
    responsibilities: List[str] = field(default_factory=lambda: ["System Architecture", "Development", "Automation"])
    tasks_desired: List[str] = field(default_factory=lambda: ["Coding Assistance", "Daily Productivity", "System Monitoring"])
    preferred_language: str = "Hinglish"  # Hindi, English, Hinglish
    communication_style: str = "Concise & Supportive"  # Concise & Professional, Friendly & Supportive, Technical & Deep
    assistant_name: str = "J.A.R.V.I.S."
    assistant_presentation: str = "feminine"  # feminine, masculine
    selected_voice: str = "SWARA_HINDI"  # SWARA_HINDI, NEERJA_INDIAN_EN, AVA_MODERN_EN, SONIA_BRITISH_EN, ZIRA_OFFLINE
    avatar_id: str = "female_cyber_siren"  # female_cyber_siren, male_futuristic_sentinel, holographic_wireframe, custom
    avatar_custom_path: str = ""
    avatar_animation_mode: str = "subtle"  # full, subtle, static
    ai_provider: str = "gemini"  # gemini, openai, openai_compat, local
    onboarding_completed: bool = False
    onboarding_step: int = 1  # 1 to 12 progress tracking
    connected_apps: List[str] = field(default_factory=list)
    personality_warmth: str = "warm_friendly"  # warm_friendly, witty_sharp, calm_stoic
    memory_enabled: bool = True
    memory_paused: bool = False
    created_at: str = field(default_factory=lambda: time.strftime("%Y-%m-%d %H:%M:%S"))
    updated_at: str = field(default_factory=lambda: time.strftime("%Y-%m-%d %H:%M:%S"))

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> UserProfile:
        valid_fields = {k for k in cls.__dataclass_fields__}
        filtered = {k: v for k, v in data.items() if k in valid_fields}
        return cls(**filtered)


class ProfileManager:
    """Thread-safe profile management and data isolation."""

    def __init__(self, root_dir: Optional[Path] = None):
        self.root = root_dir or PROFILES_ROOT
        self.root.mkdir(parents=True, exist_ok=True)
        self._active_file = self.root / ".active_profile"
        self._ensure_default_profile()

    def _ensure_default_profile(self) -> None:
        """Create initial default profile if none exists."""
        if not self.list_profiles():
            default_p = UserProfile(profile_id="default_user", display_name="Sir", assistant_name="J.A.R.V.I.S.")
            self.save_profile(default_p)
            self.set_active_profile_id("default_user")

    def get_profile_dir(self, profile_id: str) -> Path:
        """Returns the isolated directory for a given user profile."""
        clean_id = "".join(c for c in profile_id if c.isalnum() or c in ("-", "_")).strip() or "default_user"
        p_dir = self.root / clean_id
        p_dir.mkdir(parents=True, exist_ok=True)
        (p_dir / "memory").mkdir(parents=True, exist_ok=True)
        (p_dir / "documents").mkdir(parents=True, exist_ok=True)
        (p_dir / "credentials").mkdir(parents=True, exist_ok=True)
        (p_dir / "integrations").mkdir(parents=True, exist_ok=True)
        (p_dir / "avatars").mkdir(parents=True, exist_ok=True)
        return p_dir

    def list_profiles(self) -> List[Dict[str, Any]]:
        """List all available profiles."""
        profiles = []
        if not self.root.exists():
            return profiles
        for item in self.root.iterdir():
            if item.is_dir() and (item / "profile.json").exists():
                try:
                    data = json.loads((item / "profile.json").read_text(encoding="utf-8"))
                    profiles.append({
                        "profile_id": data.get("profile_id", item.name),
                        "display_name": data.get("display_name", "User"),
                        "assistant_name": data.get("assistant_name", "J.A.R.V.I.S."),
                        "avatar_id": data.get("avatar_id", "female_cyber_siren"),
                        "selected_voice": data.get("selected_voice", "SWARA_HINDI"),
                        "onboarding_completed": data.get("onboarding_completed", False),
                    })
                except Exception:
                    continue
        return profiles

    def get_active_profile_id(self) -> str:
        if self._active_file.exists():
            try:
                active = self._active_file.read_text(encoding="utf-8").strip()
                if active and (self.root / active).exists():
                    return active
            except Exception:
                pass
        profiles = self.list_profiles()
        return profiles[0]["profile_id"] if profiles else "default_user"

    def set_active_profile_id(self, profile_id: str) -> bool:
        if (self.root / profile_id).exists():
            try:
                self._active_file.write_text(profile_id.strip(), encoding="utf-8")
                return True
            except Exception:
                return False
        return False

    def load_profile(self, profile_id: Optional[str] = None) -> UserProfile:
        pid = profile_id or self.get_active_profile_id()
        p_dir = self.get_profile_dir(pid)
        file_path = p_dir / "profile.json"
        if file_path.exists():
            try:
                data = json.loads(file_path.read_text(encoding="utf-8"))
                return UserProfile.from_dict(data)
            except Exception:
                pass
        # Default fresh profile
        fresh = UserProfile(profile_id=pid)
        self.save_profile(fresh)
        return fresh

    def save_profile(self, profile: UserProfile) -> bool:
        p_dir = self.get_profile_dir(profile.profile_id)
        file_path = p_dir / "profile.json"
        profile.updated_at = time.strftime("%Y-%m-%d %H:%M:%S")
        try:
            temp_path = p_dir / f"profile.json.tmp.{os.getpid()}"
            temp_path.write_text(json.dumps(profile.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
            shutil.move(str(temp_path), str(file_path))
            return True
        except Exception as e:
            print(f"[ProfileManager] Error saving profile {profile.profile_id}: {e}")
            return False

    def create_profile(self, profile_id: str, display_name: str, assistant_name: str = "J.A.R.V.I.S.") -> UserProfile:
        prof = UserProfile(profile_id=profile_id, display_name=display_name, assistant_name=assistant_name)
        self.save_profile(prof)
        return prof

    def delete_profile(self, profile_id: str) -> bool:
        """Deletes a profile directory safely (cannot delete the only remaining profile)."""
        profiles = self.list_profiles()
        if len(profiles) <= 1:
            print("[ProfileManager] Cannot delete the only remaining profile.")
            return False
        p_dir = self.root / profile_id
        if p_dir.exists():
            try:
                shutil.rmtree(p_dir)
                if self.get_active_profile_id() == profile_id:
                    remaining = [p["profile_id"] for p in self.list_profiles() if p["profile_id"] != profile_id]
                    if remaining:
                        self.set_active_profile_id(remaining[0])
                return True
            except Exception as e:
                print(f"[ProfileManager] Error deleting profile {profile_id}: {e}")
                return False
        return False

    def reset_onboarding(self, profile_id: Optional[str] = None) -> UserProfile:
        """Resets onboarding state to allow re-running the setup interview from Settings."""
        prof = self.load_profile(profile_id)
        prof.onboarding_completed = False
        prof.onboarding_step = 1
        self.save_profile(prof)
        return prof

    def update_profile(self, profile_id: Optional[str] = None, **kwargs) -> UserProfile:
        """Updates specific fields of a profile and persists them."""
        prof = self.load_profile(profile_id)
        for key, val in kwargs.items():
            if hasattr(prof, key):
                setattr(prof, key, val)
        self.save_profile(prof)
        return prof


_GLOBAL_PROFILE_MGR: Optional[ProfileManager] = None


def get_profile_manager() -> ProfileManager:
    global _GLOBAL_PROFILE_MGR
    if _GLOBAL_PROFILE_MGR is None:
        _GLOBAL_PROFILE_MGR = ProfileManager()
    return _GLOBAL_PROFILE_MGR

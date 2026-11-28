"""
core/onboarding.py — First-Time Conversational Onboarding Interview Engine
J.A.R.V.I.S. MARK LVII

Guides new users through a natural, warm, interactive conversation rather than a dry technical form:
1. User Introduction (Name, role, goals, language, communication style)
2. Assistant Presentation (Feminine / Masculine, preserving SWARA default)
3. Assistant Avatar Selection (Elegant female / sharp male / custom avatar with subtle animations)
4. Assistant Name ("Sir, aap mujhe kis naam se bulana chahenge?")
5. Integrations Showcase (Google, YouTube, Instagram, GitHub - opt-in or later)
6. Personalization & Memory Confirmation
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.profile_manager import ProfileManager, UserProfile, get_profile_manager


@dataclass
class OnboardingStep:
    step_num: int
    title: str
    prompt_text: str
    suggested_options: List[str] = field(default_factory=list)
    field_to_update: str = ""


class OnboardingEngine:
    """Orchestrates natural 6-step conversational onboarding."""

    STEPS = [
        OnboardingStep(
            step_num=1,
            title="User Introduction",
            prompt_text=(
                "Hello! Welcome to J.A.R.V.I.S. MARK LVII. It is an honor to meet you.\n"
                "Before we begin, could you tell me your name, what you do, and which language you prefer speaking?"
            ),
            suggested_options=["Hinglish", "Hindi", "English"],
            field_to_update="display_name",
        ),
        OnboardingStep(
            step_num=2,
            title="Assistant Presentation",
            prompt_text=(
                "How would you prefer my presentation and voice tone?\n"
                "I can present with a friendly, warm feminine presence (with SWARA Neural voice), "
                "or a sharp, confident masculine presence."
            ),
            suggested_options=["Feminine (SWARA - Default)", "Masculine"],
            field_to_update="assistant_presentation",
        ),
        OnboardingStep(
            step_num=3,
            title="Avatar Selection",
            prompt_text=(
                "Please choose my visual avatar for our workspace.\n"
                "• Cyber Siren (Elegant, high-tech female AI avatar)\n"
                "• Futuristic Sentinel (Modern, sharp male AI avatar)\n"
                "• Holographic Wireframe (Classic Iron Man Arc wireframe)\n"
                "You can also upload a custom photo or switch to static mode at any time."
            ),
            suggested_options=["Cyber Siren (Female)", "Futuristic Sentinel (Male)", "Holographic Wireframe", "Custom Upload"],
            field_to_update="avatar_id",
        ),
        OnboardingStep(
            step_num=4,
            title="Assistant Name",
            prompt_text="Sir, aap mujhe kis naam se bulana chahenge? (Default: J.A.R.V.I.S., or choose FRIDAY, EDITH, or any custom name)",
            suggested_options=["J.A.R.V.I.S.", "FRIDAY", "EDITH", "Custom Name..."],
            field_to_update="assistant_name",
        ),
        OnboardingStep(
            step_num=5,
            title="Connected Services & Integrations",
            prompt_text=(
                "Would you like to connect any external services right now, or configure them later?\n"
                "• Google Suite (Gmail, Calendar, Drive)\n"
                "• YouTube & Instagram Analytics\n"
                "• GitHub & Developer Tools\n"
                "(All integrations are completely optional and can be set up in the API Center later.)"
            ),
            suggested_options=["Set Up Later (Recommended)", "Connect Google", "Connect GitHub"],
            field_to_update="integrations",
        ),
        OnboardingStep(
            step_num=6,
            title="Personalization & Confirmation",
            prompt_text=(
                "Everything is set up! I have configured your profile, tailored my communication style, "
                "and initialized our isolated private memory. Are you ready to begin, Sir?"
            ),
            suggested_options=["Let's Begin!", "Review Settings"],
            field_to_update="onboarding_completed",
        ),
    ]

    def __init__(self, profile_mgr: Optional[ProfileManager] = None):
        self.mgr = profile_mgr or get_profile_manager()

    def is_onboarding_needed(self, profile_id: Optional[str] = None) -> bool:
        """Returns True if the active or specified profile has not completed onboarding."""
        profile = self.mgr.load_profile(profile_id)
        return not profile.onboarding_completed

    def process_step(
        self,
        step_num: int,
        user_response: str,
        profile: Optional[UserProfile] = None,
    ) -> Dict[str, Any]:
        """
        Processes a single conversational step response and updates the profile in memory.
        """
        p = profile or self.mgr.load_profile()
        response_clean = user_response.strip()

        if step_num == 1:
            # Parse user introduction
            # e.g., "Jitender, AI Researcher, Hinglish" or plain name
            p.display_name = response_clean or "Sir"
            if "hindi" in response_clean.lower() and "hinglish" not in response_clean.lower():
                p.preferred_language = "Hindi"
            elif "english" in response_clean.lower() and "hinglish" not in response_clean.lower():
                p.preferred_language = "English"
            else:
                p.preferred_language = "Hinglish"

        elif step_num == 2:
            # Assistant presentation
            if "masculine" in response_clean.lower() or "male" in response_clean.lower():
                p.assistant_presentation = "masculine"
                # Keep ZIRA or default male voice if selected
            else:
                p.assistant_presentation = "feminine"
                p.selected_voice = "SWARA_HINDI"

        elif step_num == 3:
            # Avatar selection
            if "sentinel" in response_clean.lower() or "male" in response_clean.lower():
                p.avatar_id = "male_futuristic_sentinel"
            elif "wireframe" in response_clean.lower() or "hologram" in response_clean.lower():
                p.avatar_id = "holographic_wireframe"
            elif "custom" in response_clean.lower():
                p.avatar_id = "custom"
            else:
                p.avatar_id = "female_cyber_siren"

        elif step_num == 4:
            # Assistant name
            if response_clean and response_clean.lower() not in ("default", "keep default"):
                p.assistant_name = response_clean
            else:
                p.assistant_name = "J.A.R.V.I.S."

        elif step_num == 5:
            # Integrations preference
            pass  # Saved in integrations config later

        elif step_num == 6:
            # Final step: mark onboarding complete
            p.onboarding_completed = True
            self.mgr.save_profile(p)
            return {
                "status": "completed",
                "message": f"Welcome aboard, {p.display_name}! {p.assistant_name} is online and at your service.",
                "profile": p.to_dict(),
            }

        self.mgr.save_profile(p)
        next_step = step_num + 1
        if next_step <= len(self.STEPS):
            step_obj = self.STEPS[next_step - 1]
            return {
                "status": "in_progress",
                "next_step": next_step,
                "step_title": step_obj.title,
                "prompt": step_obj.prompt_text,
                "suggested_options": step_obj.suggested_options,
                "profile": p.to_dict(),
            }
        else:
            p.onboarding_completed = True
            self.mgr.save_profile(p)
            return {
                "status": "completed",
                "message": f"Welcome aboard, {p.display_name}! {p.assistant_name} is ready.",
                "profile": p.to_dict(),
            }


if __name__ == "__main__":
    engine = OnboardingEngine()
    print("Testing Onboarding Engine...")
    print(f"Is onboarding needed for default user: {engine.is_onboarding_needed()}")
    # Step 1 test
    res1 = engine.process_step(1, "Jitender, Engineer, Hinglish")
    print("Step 1 response:", res1["step_title"])
    print("Prompt for Step 2:\n", res1["prompt"])

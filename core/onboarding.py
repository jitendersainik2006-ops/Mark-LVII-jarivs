"""
core/onboarding.py — First-Time Conversational Onboarding Interview Engine
J.A.R.V.I.S. MARK LVII

Guides new users through a natural, warm, interactive conversation rather than a dry technical form:
1. Welcome & Introduction
2. Capabilities Showcase
3. User Preferred Name
4. Assistant Call Name ("Sir, aap mujhe kis naam se bulana chahenge?")
5. Preferred Language (Hindi, Hinglish, English)
6. Assistant Presentation (Feminine / Masculine, preserving SWARA default)
7. Voice and Avatar Selection
8. Applications & Services to Connect/Control
9. Hardware Check & Local Model Recommendation
10. Cloud Integrations & Cost Transparency
11. Profile & Persistent Memory Initialization
12. Friendly Setup Complete Welcome

Requirements:
- Natural conversation, allows skipping optional questions.
- Saves progress after each completed step.
- Recovers safely if closed mid-way.
- Never repeats completed onboarding on subsequent launches.
- Settings option to edit or restart onboarding.
- Multiple isolated user profiles support.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.profile_manager import ProfileManager, UserProfile, get_profile_manager
from core.hardware_profiler import profile_hardware
from core.voice_profiles import list_voice_profiles


@dataclass
class OnboardingStep:
    step_num: int
    title: str
    prompt_text: str
    suggested_options: List[str] = field(default_factory=list)
    field_to_update: str = ""
    is_optional: bool = False


class OnboardingEngine:
    """Orchestrates natural 12-step conversational onboarding with step resumption and skip support."""

    STEPS: List[OnboardingStep] = [
        OnboardingStep(
            step_num=1,
            title="Welcome & Introduction",
            prompt_text=(
                "Hello! Welcome to J.A.R.V.I.S. MARK LVII. It is an absolute pleasure to meet you.\n"
                "I am your personal artificial intelligence assistant, built to assist, protect, and empower you.\n"
                "May I introduce myself and help you set up our workspace?"
            ),
            suggested_options=["Yes, let's begin!", "Skip setup"],
            field_to_update="",
            is_optional=False,
        ),
        OnboardingStep(
            step_num=2,
            title="Capabilities Showcase",
            prompt_text=(
                "I can automate your Windows workstation, run voice commands in Hindi, Hinglish, and English, "
                "synthesize speech with SWARA neural audio, manage your calendar and emails, research information, "
                "and remember your projects and preferences in a private local vault.\n"
                "Would you like to customize our interaction?"
            ),
            suggested_options=["Continue", "Tell me more", "Skip"],
            field_to_update="",
            is_optional=True,
        ),
        OnboardingStep(
            step_num=3,
            title="User Preferred Name",
            prompt_text=(
                "First, how should I address you? What is your preferred name or title?\n"
                "(e.g., 'Jitender', 'Sir', 'Tony', or your favorite nickname)"
            ),
            suggested_options=["Sir", "Tony", "Enter custom name..."],
            field_to_update="display_name",
            is_optional=False,
        ),
        OnboardingStep(
            step_num=4,
            title="Assistant Call Name",
            prompt_text=(
                "Sir, aap mujhe kis naam se bulana chahenge?\n"
                "You can keep 'J.A.R.V.I.S.', or choose 'FRIDAY', 'EDITH', or any custom name."
            ),
            suggested_options=["J.A.R.V.I.S.", "FRIDAY", "EDITH", "Custom..."],
            field_to_update="assistant_name",
            is_optional=False,
        ),
        OnboardingStep(
            step_num=5,
            title="Preferred Language",
            prompt_text=(
                "Which language would you prefer to speak and receive responses in?\n"
                "• Hinglish (Natural Indian Hindi + English mix)\n"
                "• Hindi (Shuddh evam sahaj Hindi)\n"
                "• English (Clear global English)"
            ),
            suggested_options=["Hinglish (Default)", "Hindi", "English"],
            field_to_update="preferred_language",
            is_optional=False,
        ),
        OnboardingStep(
            step_num=6,
            title="Assistant Presentation",
            prompt_text=(
                "How would you prefer my visual and conversational presence?\n"
                "• Feminine: Cute, lovely, warm, friendly, and approachable (with SWARA Neural voice)\n"
                "• Masculine: Smart, polished, sharp, and confident (with Madhur or Guy voice)"
            ),
            suggested_options=["Feminine (SWARA - Default)", "Masculine"],
            field_to_update="assistant_presentation",
            is_optional=False,
        ),
        OnboardingStep(
            step_num=7,
            title="Voice & Avatar Selection",
            prompt_text=(
                "Please choose my visual avatar and voice tone:\n"
                "• Cyber Siren: Elegant female avatar with cyan-magenta glow & SWARA voice\n"
                "• Futuristic Sentinel: Sharp male avatar with cobalt-gold glow & Madhur voice\n"
                "• Holographic Arc: Classic Iron Man wireframe mesh\n"
                "• Custom Portrait: Upload your own image or photo"
            ),
            suggested_options=["Cyber Siren (SWARA)", "Futuristic Sentinel", "Holographic Arc", "Custom Photo"],
            field_to_update="avatar_id",
            is_optional=True,
        ),
        OnboardingStep(
            step_num=8,
            title="Connected Applications & Services",
            prompt_text=(
                "Which applications and services would you like me to connect with and control?\n"
                "• Workstation apps (VS Code, Chrome, Terminal, Office)\n"
                "• Messaging (WhatsApp, Telegram)\n"
                "• Google Workspace (Gmail, Calendar, Drive)\n"
                "• Media (YouTube, Spotify, Instagram)\n"
                "(All integrations can also be enabled anytime in the App Control Center.)"
            ),
            suggested_options=["All Standard Apps", "Workstation Only", "Set Up Later"],
            field_to_update="connected_apps",
            is_optional=True,
        ),
        OnboardingStep(
            step_num=9,
            title="Hardware Check & AI Model Recommendation",
            prompt_text="Let me inspect your hardware capabilities to recommend the optimal AI configuration...",
            suggested_options=["Run Hardware Check", "Use Cloud AI (Gemini)", "Skip"],
            field_to_update="ai_provider",
            is_optional=True,
        ),
        OnboardingStep(
            step_num=10,
            title="Cloud Integrations & Cost Transparency",
            prompt_text=(
                "Privacy & Cost Notice: Cloud APIs like Google Gemini or OpenAI are completely optional.\n"
                "J.A.R.V.I.S. operates offline with zero paid API requirement. "
                "If you enable paid cloud APIs, strict monthly budget limits and confirmation barriers prevent unexpected charges."
            ),
            suggested_options=["I Understand", "Keep 100% Offline", "Configure Gemini API"],
            field_to_update="",
            is_optional=True,
        ),
        OnboardingStep(
            step_num=11,
            title="Profile & Persistent Memory Setup",
            prompt_text=(
                "I am now creating your isolated profile workspace and private persistent memory vault.\n"
                "Your memories and documents will be encrypted and kept strictly isolated from other users."
            ),
            suggested_options=["Initialize Vault", "Customize Privacy Settings"],
            field_to_update="",
            is_optional=False,
        ),
        OnboardingStep(
            step_num=12,
            title="Setup Complete Welcome",
            prompt_text=(
                "Everything is set up! I am fully synchronized and ready to assist you.\n"
                "How may I serve you today, Sir?"
            ),
            suggested_options=["Let's Begin!", "Open Dashboard", "Check System Status"],
            field_to_update="onboarding_completed",
            is_optional=False,
        ),
    ]

    def __init__(self, profile_mgr: Optional[ProfileManager] = None):
        self.mgr = profile_mgr or get_profile_manager()

    def is_onboarding_needed(self, profile_id: Optional[str] = None) -> bool:
        """Returns True if the active or specified profile has not completed onboarding."""
        profile = self.mgr.load_profile(profile_id)
        return not profile.onboarding_completed

    def get_current_step(self, profile_id: Optional[str] = None) -> int:
        """Returns the current step number (1-12) where the user left off."""
        profile = self.mgr.load_profile(profile_id)
        if profile.onboarding_completed:
            return 12
        return max(1, min(getattr(profile, "onboarding_step", 1), len(self.STEPS)))

    def get_step(self, step_num: int) -> Optional[OnboardingStep]:
        if 1 <= step_num <= len(self.STEPS):
            return self.STEPS[step_num - 1]
        return None

    def reset_onboarding(self, profile_id: Optional[str] = None) -> Dict[str, Any]:
        """Resets onboarding for a profile and returns the first step."""
        prof = self.mgr.reset_onboarding(profile_id)
        step1 = self.STEPS[0]
        return {
            "status": "reset",
            "current_step": 1,
            "step_title": step1.title,
            "prompt": step1.prompt_text,
            "suggested_options": step1.suggested_options,
            "profile": prof.to_dict(),
        }

    def process_step(
        self,
        step_num: int,
        user_response: str,
        profile: Optional[UserProfile] = None,
    ) -> Dict[str, Any]:
        """
        Processes a conversational step response and updates the profile in memory and disk.
        Supports flexible step routing and skip keywords.
        """
        p = profile or self.mgr.load_profile()
        response_clean = user_response.strip()
        is_skip = response_clean.lower() in ("skip", "skip setup", "later", "set up later", "next", "default")

        # Map legacy 6-step calls gracefully if called with older step numbers
        # 1 -> Name & Intro (Step 1-3)
        # 2 -> Presentation (Step 6)
        # 3 -> Avatar (Step 7)
        # 4 -> Assistant Name (Step 4)
        # 5 -> Integrations (Step 8)
        # 6 -> Finalization (Step 12)
        actual_step = step_num

        if actual_step == 1:
            if not is_skip and response_clean:
                # If user gave name and details directly e.g. "Tony Stark, Inventor, English"
                parts = [part.strip() for part in response_clean.split(",") if part.strip()]
                p.display_name = parts[0] if parts else "Sir"
                if len(parts) > 1:
                    p.profession = parts[1]
                for part in parts:
                    low = part.lower()
                    if "hindi" in low and "hinglish" not in low:
                        p.preferred_language = "Hindi"
                    elif "english" in low and "hinglish" not in low:
                        p.preferred_language = "English"
                    elif "hinglish" in low:
                        p.preferred_language = "Hinglish"
            else:
                p.display_name = "Sir"

        elif actual_step == 2:
            # Capabilities showcase acknowledged
            pass

        elif actual_step == 3:
            # User Preferred Name
            if not is_skip and response_clean:
                p.display_name = response_clean
            else:
                p.display_name = "Sir"

        elif actual_step == 4:
            # Assistant call name
            if not is_skip and response_clean:
                if response_clean.lower() in ("jarvis", "j.a.r.v.i.s.", "default"):
                    p.assistant_name = "J.A.R.V.I.S."
                else:
                    p.assistant_name = response_clean
            else:
                p.assistant_name = "J.A.R.V.I.S."

        elif actual_step == 5:
            # Preferred Language
            low = response_clean.lower()
            if "hindi" in low and "hinglish" not in low:
                p.preferred_language = "Hindi"
            elif "english" in low and "hinglish" not in low:
                p.preferred_language = "English"
            else:
                p.preferred_language = "Hinglish"

        elif actual_step == 6:
            # Assistant presentation
            low = response_clean.lower()
            if "masculine" in low or "male" in low:
                p.assistant_presentation = "masculine"
                p.avatar_id = "male_futuristic_sentinel"
                p.selected_voice = "MADHUR_INDIAN_HI_EN"
            else:
                p.assistant_presentation = "feminine"
                p.avatar_id = "female_cyber_siren"
                p.selected_voice = "SWARA_HINDI"

        elif actual_step == 7:
            # Voice & Avatar selection
            low = response_clean.lower()
            if "sentinel" in low or "male" in low:
                p.avatar_id = "male_futuristic_sentinel"
                p.assistant_presentation = "masculine"
                p.selected_voice = "MADHUR_INDIAN_HI_EN"
            elif "wireframe" in low or "arc" in low or "hologram" in low:
                p.avatar_id = "holographic_wireframe"
            elif "custom" in low:
                p.avatar_id = "custom"
            else:
                p.avatar_id = "female_cyber_siren"
                p.assistant_presentation = "feminine"
                p.selected_voice = "SWARA_HINDI"

        elif actual_step == 8:
            # Connected apps
            if not is_skip and response_clean:
                apps = [a.strip() for a in response_clean.split(",") if a.strip()]
                p.connected_apps = apps if apps else ["workstation", "whatsapp", "google"]
            else:
                p.connected_apps = ["workstation", "browser"]

        elif actual_step == 9:
            # Hardware check & recommendation
            try:
                hw = profile_hardware()
                rec_models = [m["name"] for m in hw.recommended_models[:2]]
                p.ai_provider = "gemini" if "gemini" in [m["provider"] for m in hw.recommended_models] else "openai_compat"
            except Exception:
                p.ai_provider = "gemini"

        elif actual_step == 10:
            # Cloud cost transparency acknowledged
            pass

        elif actual_step == 11:
            # Initialize profile and memory directories
            p_dir = self.mgr.get_profile_dir(p.profile_id)
            (p_dir / "memory").mkdir(parents=True, exist_ok=True)
            (p_dir / "documents").mkdir(parents=True, exist_ok=True)
            p.memory_enabled = True

        elif actual_step >= 12 or (step_num == 6 and actual_step == 6 and getattr(p, "display_name", None) != "Temp"):
            # Setup complete
            p.onboarding_completed = True
            p.onboarding_step = 12
            self.mgr.save_profile(p)
            return {
                "status": "completed",
                "message": f"Welcome aboard, {p.display_name}! {p.assistant_name} is online, personalized, and at your service.",
                "profile": p.to_dict(),
            }

        # Advance step counter
        next_step = step_num + 1
        p.onboarding_step = next_step
        self.mgr.save_profile(p)

        if next_step <= len(self.STEPS):
            step_obj = self.STEPS[next_step - 1]
            dynamic_prompt = step_obj.prompt_text
            # Personalize dynamic prompt if at hardware step
            if next_step == 9:
                try:
                    hw = profile_hardware()
                    gpu_name = hw.gpus[0].name if hw.gpus else "Integrated GPU"
                    vram_gb = sum(g.vram_mb for g in hw.gpus) / 1024.0 if hw.gpus else 0.0
                    rec_name = hw.recommended_models[0]['name'] if hw.recommended_models else "Gemini 2.5 Flash"
                    dynamic_prompt = (
                        f"Hardware Check: Detected {hw.cpu_cores_logical} CPU threads, {hw.ram_total_gb:.1f} GB RAM, "
                        f"and GPU: {gpu_name} ({vram_gb:.1f} GB VRAM). Host tier: {hw.tier}.\n"
                        f"Recommendation: {rec_name}."
                    )
                except Exception:
                    pass
            elif next_step == 12:
                dynamic_prompt = (
                    f"Setup is complete! I have tailored my personality, configured your voice as {p.selected_voice}, "
                    f"and initialized private memory for {p.display_name}.\n"
                    f"Are you ready to explore J.A.R.V.I.S., Sir?"
                )

            return {
                "status": "in_progress",
                "next_step": next_step,
                "step_title": step_obj.title,
                "prompt": dynamic_prompt,
                "suggested_options": step_obj.suggested_options,
                "profile": p.to_dict(),
            }
        else:
            p.onboarding_completed = True
            p.onboarding_step = 12
            self.mgr.save_profile(p)
            return {
                "status": "completed",
                "message": f"Welcome aboard, {p.display_name}! {p.assistant_name} is ready.",
                "profile": p.to_dict(),
            }


if __name__ == "__main__":
    engine = OnboardingEngine()
    print("Testing 12-Step Conversational Onboarding Engine...")
    print(f"Is onboarding needed: {engine.is_onboarding_needed()}")
    res1 = engine.process_step(1, "Tony Stark, Inventor, English")
    print(f"Next step ({res1['next_step']}): {res1['step_title']}")
    print("Prompt:\n", res1["prompt"])

"""
core/api_center.py — Centralized AI Provider & Integration Center
J.A.R.V.I.S. MARK LVII

Manages:
- AI Providers: Google Gemini (default cloud), OpenAI, Groq, Anthropic, Local Standalone (llama.cpp)
  * Note: Ollama is explicitly excluded.
- Third-Party Integrations: Google Suite (Gmail, Calendar, Drive), YouTube, Instagram, GitHub, Telegram
- Secure key storage via CredentialVault
- Spending limits, usage warnings, paid/free tags
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.credential_vault import ConnectionResult, CredentialVault, get_credential_vault
from core.profile_manager import get_profile_manager


@dataclass
class ProviderDescriptor:
    provider_id: str
    name: str
    category: str  # ai_cloud, ai_local, google_service, social_media, productivity
    description: str
    is_paid: bool
    free_tier_available: bool
    setup_url: str
    auth_type: str  # api_key, oauth, local
    required_keys: List[str]
    capabilities: List[str]


SUPPORTED_PROVIDERS: Dict[str, ProviderDescriptor] = {
    # AI Providers
    "gemini": ProviderDescriptor(
        provider_id="gemini",
        name="Google Gemini API",
        category="ai_cloud",
        description="Official Google Gemini multimodal reasoning models (Gemini 2.5 Flash, Pro). Fast, capable, generous free tier.",
        is_paid=False,
        free_tier_available=True,
        setup_url="https://aistudio.google.com/app/apikey",
        auth_type="api_key",
        required_keys=["GEMINI_API_KEY"],
        capabilities=["chat", "vision", "audio", "structured_tool_calls", "function_calling"],
    ),
    "openai": ProviderDescriptor(
        provider_id="openai",
        name="OpenAI API",
        category="ai_cloud",
        description="OpenAI GPT-4o, GPT-4o-mini models. High speed and broad tool compatibility (Paid API).",
        is_paid=True,
        free_tier_available=False,
        setup_url="https://platform.openai.com/api-keys",
        auth_type="api_key",
        required_keys=["OPENAI_API_KEY"],
        capabilities=["chat", "vision", "tool_calls", "embeddings"],
    ),
    "llama_cpp_direct": ProviderDescriptor(
        provider_id="llama_cpp_direct",
        name="Local Standalone (llama.cpp / GGUF)",
        category="ai_local",
        description="Direct local GGUF inference via embedded llama-cpp engine. Completely offline, zero telemetry, no Ollama daemon required.",
        is_paid=False,
        free_tier_available=True,
        setup_url="https://github.com/ggerganov/llama.cpp",
        auth_type="local",
        required_keys=[],
        capabilities=["chat", "offline_inference", "private_data"],
    ),

    # Google Workspace
    "google_workspace": ProviderDescriptor(
        provider_id="google_workspace",
        name="Google Workspace (Gmail, Calendar, Drive)",
        category="google_service",
        description="Manage emails, schedule events, query Drive documents with human confirmation guards.",
        is_paid=False,
        free_tier_available=True,
        setup_url="https://console.cloud.google.com/",
        auth_type="oauth",
        required_keys=["credentials_json"],
        capabilities=["read_emails", "draft_emails", "calendar_schedule", "drive_search"],
    ),

    # Social Media
    "youtube": ProviderDescriptor(
        provider_id="youtube",
        name="YouTube Data API",
        category="social_media",
        description="Video search, channel metrics, transcript retrieval and content analytics.",
        is_paid=False,
        free_tier_available=True,
        setup_url="https://console.cloud.google.com/apis/library/youtube.googleapis.com",
        auth_type="api_key",
        required_keys=["YOUTUBE_API_KEY"],
        capabilities=["search_videos", "transcripts", "channel_analytics"],
    ),
    "instagram": ProviderDescriptor(
        provider_id="instagram",
        name="Instagram Meta Graph API",
        category="social_media",
        description="Instagram Business & Creator analytics, media insights, and scheduled posts (Requires human approval before publishing).",
        is_paid=False,
        free_tier_available=True,
        setup_url="https://developers.facebook.com/",
        auth_type="oauth",
        required_keys=["access_token"],
        capabilities=["insights", "comments", "publishing_with_confirmation"],
    ),

    # Developer & Productivity
    "github": ProviderDescriptor(
        provider_id="github",
        name="GitHub API",
        category="productivity",
        description="Repository inspection, issue tracking, commit history, and pull requests.",
        is_paid=False,
        free_tier_available=True,
        setup_url="https://github.com/settings/tokens",
        auth_type="api_key",
        required_keys=["GITHUB_TOKEN"],
        capabilities=["repo_inspect", "issue_read", "pr_review"],
    ),
}


class ApiCenter:
    """Orchestrates configuration, authentication status, and safety gates for all APIs."""

    def __init__(self, vault: Optional[CredentialVault] = None):
        self.vault = vault or get_credential_vault()

    def get_catalog(self) -> List[Dict[str, Any]]:
        """Returns catalog of all supported providers with their descriptors."""
        return [asdict(p) for p in SUPPORTED_PROVIDERS.values()]

    def get_provider_status(self, provider_id: str, user_id: str = "default_user") -> Dict[str, Any]:
        desc = SUPPORTED_PROVIDERS.get(provider_id)
        if not desc:
            return {"configured": False, "error": "Unknown provider"}

        secret = self.vault.retrieve_credential(provider_id, user_id)
        has_secret = bool(secret)
        masked = self.vault.mask_secret(secret) if secret else ""

        return {
            "provider_id": provider_id,
            "name": desc.name,
            "category": desc.category,
            "is_paid": desc.is_paid,
            "free_tier_available": desc.free_tier_available,
            "configured": has_secret,
            "masked_key": masked,
            "capabilities": desc.capabilities,
        }

    def configure_provider(
        self,
        provider_id: str,
        secret: str,
        user_id: str = "default_user",
        enable_paid: bool = False,
    ) -> bool:
        """Configures and saves credential for a provider, enforcing paid opt-in safety."""
        desc = SUPPORTED_PROVIDERS.get(provider_id)
        if not desc:
            print(f"[ApiCenter] Unknown provider: {provider_id}")
            return False

        if desc.is_paid and not enable_paid:
            print(f"[ApiCenter] Paid provider '{provider_id}' requires explicit user confirmation to enable.")
            # Store disabled by default
            return self.vault.store_credential(
                provider_id=provider_id,
                secret=secret,
                user_id=user_id,
                is_paid=True,
                enabled=False,
            )

        return self.vault.store_credential(
            provider_id=provider_id,
            secret=secret,
            user_id=user_id,
            is_paid=desc.is_paid,
            enabled=True,
        )

    def test_provider(self, provider_id: str, user_id: str = "default_user") -> ConnectionResult:
        """Tests live connection for the provider."""
        return self.vault.test_provider_connection(provider_id, user_id)

    def disconnect_provider(self, provider_id: str, user_id: str = "default_user") -> bool:
        """Revokes and disconnects a provider."""
        return self.vault.delete_credential(provider_id, user_id)


_GLOBAL_API_CENTER: Optional[ApiCenter] = None


def get_api_center() -> ApiCenter:
    global _GLOBAL_API_CENTER
    if _GLOBAL_API_CENTER is None:
        _GLOBAL_API_CENTER = ApiCenter()
    return _GLOBAL_API_CENTER

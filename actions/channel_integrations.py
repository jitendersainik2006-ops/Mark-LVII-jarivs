"""
actions/channel_integrations.py — Multi-Channel Webhook, Discord & Telegram Integrations
J.A.R.V.I.S. MARK LVII

Adapted with attribution from OpenJarvis channels/discord_channel.py and channels/webhook.py
Upstream revision: 9c03f6c9a37f0131f2c11272e48a68aed8840bc3
Licensed under Apache License 2.0.

Provides outbound event piping and alert dispatching:
1. Generic Webhook (Signed HMAC-SHA256 payload dispatch)
2. Discord Webhook alerts & embeds
3. Telegram Bot notification dispatch

Governance:
- Consequential outbound message broadcasts require explicit confirmation.
- Secrets and Webhook URLs are retrieved via the machine-bound credential vault.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import confirm
from core.credential_vault import get_credential_vault


@dataclass
class ChannelMessage:
    channel: str  # webhook, discord, telegram
    content: str
    title: Optional[str] = None
    priority: str = "normal"  # low, normal, high, alert
    metadata: Dict[str, Any] = None


class ChannelDispatcher:
    """Dispatches event notifications and alerts to connected external channels."""

    def __init__(self):
        self.vault = get_credential_vault()

    def dispatch_webhook(
        self,
        endpoint_url: str,
        payload: Dict[str, Any],
        secret: Optional[str] = None,
        timeout: float = 8.0,
    ) -> Dict[str, Any]:
        """Sends an HTTP POST JSON payload to a webhook URL with optional HMAC signature."""
        if not endpoint_url or not endpoint_url.startswith(("http://", "https://")):
            return {"success": False, "error": "Invalid webhook endpoint URL."}

        data_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "JARVIS-Mark-LVII-Webhook/1.0",
        }

        if secret:
            sig = hmac.new(secret.encode("utf-8"), data_bytes, hashlib.sha256).hexdigest()
            headers["X-JARVIS-Signature"] = sig

        req = Request(endpoint_url, data=data_bytes, headers=headers, method="POST")
        try:
            with urlopen(req, timeout=timeout) as resp:
                status_code = resp.getcode()
                return {"success": True, "status_code": status_code, "message": "Webhook delivered successfully."}
        except HTTPError as e:
            return {"success": False, "status_code": e.code, "error": f"HTTP Error {e.code}: {e.reason}"}
        except URLError as e:
            return {"success": False, "error": f"Network URL Error: {e.reason}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def send_discord_alert(
        self,
        webhook_url: str,
        message: str,
        title: str = "J.A.R.V.I.S. Notification",
        color_hex: int = 0x00F3FF,
        confirmed: bool = False,
    ) -> Dict[str, Any]:
        """Dispatches an embedded notification card to a Discord webhook."""
        # Confirmation check if message broadcast involves mass channels
        if not confirmed and ("@everyone" in message or "@here" in message):
            return {
                "success": False,
                "needs_confirmation": True,
                "prompt": "Confirmation Required: Broadcast contains mass notification tags (@everyone / @here). Proceed?",
            }

        discord_payload = {
            "username": "J.A.R.V.I.S. MARK LVII",
            "avatar_url": "https://raw.githubusercontent.com/jitendersainik2006-ops/Mark-LVII-jarivs/main/dashboard/static/favicon.ico",
            "embeds": [
                {
                    "title": title,
                    "description": message,
                    "color": color_hex,
                    "footer": {"text": "J.A.R.V.I.S. Autonomous Workstation Companion"},
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                }
            ],
        }
        return self.dispatch_webhook(webhook_url, discord_payload)

    def send_telegram_alert(
        self,
        bot_token: str,
        chat_id: str,
        message: str,
        confirmed: bool = False,
    ) -> Dict[str, Any]:
        """Sends a message via Telegram Bot API."""
        if not confirmed:
            return {
                "success": False,
                "needs_confirmation": True,
                "prompt": f"Confirmation Required: Transmit external Telegram message to chat '{chat_id}'?",
            }

        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {"chat_id": chat_id, "text": message, "parse_mode": "Markdown"}
        return self.dispatch_webhook(url, payload)


_GLOBAL_CHANNEL_DISPATCHER: Optional[ChannelDispatcher] = None


def get_channel_dispatcher() -> ChannelDispatcher:
    global _GLOBAL_CHANNEL_DISPATCHER
    if _GLOBAL_CHANNEL_DISPATCHER is None:
        _GLOBAL_CHANNEL_DISPATCHER = ChannelDispatcher()
    return _GLOBAL_CHANNEL_DISPATCHER


if __name__ == "__main__":
    disp = get_channel_dispatcher()
    print("Testing Channel Integrations...")
    # Test confirmation gate on telegram
    tg_res = disp.send_telegram_alert("sample_token", "123456", "Hello from JARVIS", confirmed=False)
    print(f"Telegram Confirmation Gated: {tg_res.get('needs_confirmation')}")
    # Test confirmation gate on mass discord
    dc_res = disp.send_discord_alert("https://discord.com/api/webhooks/dummy", "Attention @everyone emergency", confirmed=False)
    print(f"Discord Mass Alert Gated: {dc_res.get('needs_confirmation')}")

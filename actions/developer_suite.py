"""
actions/developer_suite.py — GitHub & Notion Developer Integrations
J.A.R.V.I.S. MARK LVII

Adapted with attribution from OpenJarvis connectors/github_notifications.py and connectors/notion.py
Upstream revision: 9c03f6c9a37f0131f2c11272e48a68aed8840bc3
Licensed under Apache License 2.0.

Provides developer workspace integrations:
1. GitHub: Notifications, issue search, PR review status.
2. Notion: Database queries and page inspection.

Governance:
- Read-only inspection by default.
- Creation of issues, pull request updates, or page mutations require explicit confirmation.
"""

from __future__ import annotations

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


class GitHubConnector:
    """Manages GitHub API interactions with read-only defaults."""

    def __init__(self, token: Optional[str] = None):
        vault = get_credential_vault()
        self.token = token or vault.retrieve_credential("github")

    def _headers(self) -> Dict[str, str]:
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "JARVIS-Mark-LVII-GitHub/1.0",
        }
        if self.token:
            headers["Authorization"] = f"token {self.token}"
        return headers

    def get_notifications(self, unread_only: bool = True) -> Dict[str, Any]:
        """Fetches notifications for the authenticated user."""
        if not self.token:
            return {"success": False, "error": "GitHub Personal Access Token not configured in vault."}

        url = f"https://api.github.com/notifications?all={'false' if unread_only else 'true'}"
        req = Request(url, headers=self._headers(), method="GET")
        try:
            with urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                simplified = [
                    {
                        "id": n.get("id"),
                        "repository": n.get("repository", {}).get("full_name"),
                        "title": n.get("subject", {}).get("title"),
                        "type": n.get("subject", {}).get("type"),
                        "updated_at": n.get("updated_at"),
                    }
                    for n in data[:15]
                ]
                return {"success": True, "count": len(simplified), "notifications": simplified}
        except HTTPError as e:
            return {"success": False, "error": f"GitHub API error {e.code}: {e.reason}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def search_issues(self, repo_full_name: str, query: str = "state:open") -> Dict[str, Any]:
        """Searches repository issues/PRs (read-only)."""
        url = f"https://api.github.com/search/issues?q=repo:{repo_full_name}+{query}"
        req = Request(url, headers=self._headers(), method="GET")
        try:
            with urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                items = [
                    {
                        "number": i.get("number"),
                        "title": i.get("title"),
                        "state": i.get("state"),
                        "user": i.get("user", {}).get("login"),
                        "url": i.get("html_url"),
                    }
                    for i in data.get("items", [])[:10]
                ]
                return {"success": True, "total": data.get("total_count", 0), "issues": items}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def create_issue_with_confirmation(
        self,
        repo_full_name: str,
        title: str,
        body: str,
        confirmed: bool = False,
    ) -> Dict[str, Any]:
        """Creates a new issue — strictly confirmation-gated."""
        if not confirmed:
            return {
                "success": False,
                "needs_confirmation": True,
                "prompt": f"Confirmation Required: Create public issue '{title}' in {repo_full_name}?",
                "repo": repo_full_name,
                "title": title,
            }

        if not self.token:
            return {"success": False, "error": "GitHub token not configured."}

        url = f"https://api.github.com/repos/{repo_full_name}/issues"
        payload = json.dumps({"title": title, "body": body}).encode("utf-8")
        req = Request(url, data=payload, headers=self._headers(), method="POST")
        try:
            with urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return {"success": True, "issue_url": data.get("html_url")}
        except Exception as e:
            return {"success": False, "error": str(e)}


class NotionConnector:
    """Manages Notion API workspace interactions."""

    def __init__(self, api_key: Optional[str] = None):
        vault = get_credential_vault()
        self.api_key = api_key or vault.retrieve_credential("notion")

    def _headers(self) -> Dict[str, str]:
        headers = {
            "Notion-Version": "2022-06-28",
            "Content-Type": "application/json",
            "User-Agent": "JARVIS-Mark-LVII-Notion/1.0",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def search_workspace(self, query: str = "") -> Dict[str, Any]:
        """Searches Notion workspace pages and databases (read-only)."""
        if not self.api_key:
            return {"success": False, "error": "Notion API key not configured in vault."}

        url = "https://api.notion.com/v1/search"
        payload = json.dumps({"query": query, "page_size": 10}).encode("utf-8")
        req = Request(url, data=payload, headers=self._headers(), method="POST")
        try:
            with urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                results = [
                    {
                        "id": item.get("id"),
                        "object": item.get("object"),
                        "url": item.get("url"),
                    }
                    for item in data.get("results", [])
                ]
                return {"success": True, "count": len(results), "results": results}
        except Exception as e:
            return {"success": False, "error": str(e)}


_GLOBAL_GITHUB: Optional[GitHubConnector] = None
_GLOBAL_NOTION: Optional[NotionConnector] = None


def get_github_connector() -> GitHubConnector:
    global _GLOBAL_GITHUB
    if _GLOBAL_GITHUB is None:
        _GLOBAL_GITHUB = GitHubConnector()
    return _GLOBAL_GITHUB


def get_notion_connector() -> NotionConnector:
    global _GLOBAL_NOTION
    if _GLOBAL_NOTION is None:
        _GLOBAL_NOTION = NotionConnector()
    return _GLOBAL_NOTION


if __name__ == "__main__":
    gh = get_github_connector()
    print("Testing GitHub Connector...")
    # Test issue creation confirmation gate
    res = gh.create_issue_with_confirmation("jitendersainik2006-ops/Mark-LVII-jarivs", "Test Issue", "Details", confirmed=False)
    print(f"GitHub Mutation Gated: {res.get('needs_confirmation')}")
    # Search issues read-only check
    search_res = gh.search_issues("jitendersainik2006-ops/Mark-LVII-jarivs")
    print(f"Search issues executed (read-only): {search_res.get('success')}")

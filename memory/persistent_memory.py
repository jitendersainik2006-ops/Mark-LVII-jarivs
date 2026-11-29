"""
memory/persistent_memory.py — Multi-Tier Contextual Persistent Memory Engine
J.A.R.V.I.S. MARK LVII

Provides durable, privacy-preserving, multi-tier memory persistence across restarts:
- Tier 1: Persistent Conversation History (JSONL format with session tracking)
- Tier 2: User Preferences & Tone Profile
- Tier 3: Active Projects & Technical Context
- Tier 4: Decisions & Pending Tasks (To-Do & Decisions Log)
- Tier 5: Long-Term Durable Facts & Relationships

Privacy & Safety Guardrails:
- Strict profile-level directory isolation: data/profiles/<profile_id>/memory/
- Automatic sensitive credential scrubbing (API keys, passwords, bearer tokens, credit cards)
- Transparent memory controls: search, update, delete, export (JSON/Markdown), and pause/resume
- Atomic file writes with thread-safe locking
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from threading import Lock
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.profile_manager import get_profile_manager

# Regex patterns for detecting and scrubbing sensitive credentials
_SENSITIVE_PATTERNS = [
    re.compile(r"AIza[0-9A-Za-z-_]{30,45}"),                      # Google API Keys
    re.compile(r"sk-[a-zA-Z0-9_\-]{20,}"),                        # OpenAI API Keys
    re.compile(r"ghp_[a-zA-Z0-9]{30,45}"),                        # GitHub Personal Access Tokens
    re.compile(r"(?i)(password|secret|passwd)\s*[:=]\s*['\"]?(\S+)['\"]?"), # Passwords
    re.compile(r"\b(?:\d{4}[ -]?){3}\d{4}\b"),                     # Credit Card Numbers
    re.compile(r"(?i)bearer\s+[a-zA-Z0-9_\-\.]{20,}"),             # Bearer Tokens
]


def scrub_sensitive_information(text: str) -> str:
    """Detects and redacts secrets, credentials, and payment data before persisting."""
    clean = text
    for pattern in _SENSITIVE_PATTERNS:
        clean = pattern.sub("[REDACTED_SENSITIVE_DATA]", clean)
    return clean


@dataclass
class ConversationTurn:
    session_id: str
    timestamp: str
    role: str  # user, assistant, system
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class PersistentMemoryEngine:
    """Thread-safe multi-tier persistent memory engine with strict user isolation."""

    def __init__(self, profile_mgr=None):
        self.mgr = profile_mgr or get_profile_manager()
        self._lock = Lock()

    def _get_memory_dir(self, profile_id: str) -> Path:
        """Returns the isolated memory folder for the user."""
        p_dir = self.mgr.get_profile_dir(profile_id)
        mem_dir = p_dir / "memory"
        mem_dir.mkdir(parents=True, exist_ok=True)
        return mem_dir

    def is_memory_paused(self, profile_id: str) -> bool:
        """Checks if memory recording is currently paused by the user."""
        prof = self.mgr.load_profile(profile_id)
        return bool(getattr(prof, "memory_paused", False))

    def set_memory_pause(self, profile_id: str, paused: bool) -> bool:
        """Pauses or resumes memory recording for the user."""
        prof = self.mgr.load_profile(profile_id)
        prof.memory_paused = paused
        self.mgr.save_profile(prof)
        return paused

    # ─────────────────────────────────────────────────────────────────────────
    #  Tier 1: Conversation History
    # ─────────────────────────────────────────────────────────────────────────
    def record_turn(
        self,
        profile_id: str,
        role: str,
        text: str,
        session_id: str = "default_session",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """Appends a conversation turn to durable JSONL history if not paused."""
        if self.is_memory_paused(profile_id):
            return False

        safe_text = scrub_sensitive_information(text)
        turn = ConversationTurn(
            session_id=session_id,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            role=role,
            text=safe_text,
            metadata=metadata or {},
        )

        mem_dir = self._get_memory_dir(profile_id)
        history_file = mem_dir / "conversations.jsonl"

        with self._lock:
            try:
                with open(history_file, "a", encoding="utf-8") as f:
                    f.write(json.dumps(turn.to_dict(), ensure_ascii=False) + "\n")
                return True
            except Exception as e:
                print(f"[PersistentMemory] Error writing conversation turn: {e}")
                return False

    def get_conversation_history(
        self,
        profile_id: str,
        session_id: Optional[str] = None,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """Retrieves recent conversation history for the profile."""
        mem_dir = self._get_memory_dir(profile_id)
        history_file = mem_dir / "conversations.jsonl"
        if not history_file.exists():
            return []

        turns = []
        with self._lock:
            try:
                with open(history_file, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            turn = json.loads(line)
                            if session_id and turn.get("session_id") != session_id:
                                continue
                            turns.append(turn)
                        except json.JSONDecodeError:
                            continue
            except Exception as e:
                print(f"[PersistentMemory] Error reading history: {e}")
                return []

        return turns[-limit:]

    # ─────────────────────────────────────────────────────────────────────────
    #  Tier 2 & 5: Long-Term Facts and Knowledge
    # ─────────────────────────────────────────────────────────────────────────
    def _load_facts(self, profile_id: str) -> Dict[str, Any]:
        mem_dir = self._get_memory_dir(profile_id)
        facts_file = mem_dir / "facts.json"
        if not facts_file.exists():
            return {
                "identity": {},
                "preferences": {},
                "projects": {},
                "relationships": {},
                "decisions": {},
                "tasks": {},
                "notes": {},
            }
        try:
            return json.loads(facts_file.read_text(encoding="utf-8"))
        except Exception:
            return {
                "identity": {},
                "preferences": {},
                "projects": {},
                "relationships": {},
                "decisions": {},
                "tasks": {},
                "notes": {},
            }

    def _save_facts(self, profile_id: str, facts: Dict[str, Any]) -> bool:
        mem_dir = self._get_memory_dir(profile_id)
        facts_file = mem_dir / "facts.json"
        try:
            temp_file = mem_dir / f"facts.tmp.{os.getpid()}"
            temp_file.write_text(json.dumps(facts, indent=2, ensure_ascii=False), encoding="utf-8")
            shutil.move(str(temp_file), str(facts_file))
            return True
        except Exception as e:
            print(f"[PersistentMemory] Error saving facts: {e}")
            return False

    def remember_fact(self, profile_id: str, category: str, key: str, value: str, confidence: float = 1.0) -> bool:
        """Stores a durable fact in a specific category (e.g. preferences, projects, identity)."""
        if self.is_memory_paused(profile_id):
            return False

        safe_val = scrub_sensitive_information(str(value))
        clean_cat = category.lower().strip()
        with self._lock:
            facts = self._load_facts(profile_id)
            if clean_cat not in facts:
                facts[clean_cat] = {}
            facts[clean_cat][key] = {
                "value": safe_val,
                "confidence": confidence,
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            }
            return self._save_facts(profile_id, facts)

    def get_fact(self, profile_id: str, category: str, key: str) -> Optional[str]:
        facts = self._load_facts(profile_id)
        cat = facts.get(category.lower().strip(), {})
        item = cat.get(key)
        if isinstance(item, dict):
            return item.get("value")
        return None

    def delete_fact(self, profile_id: str, category: str, key: str) -> bool:
        """Removes a specific fact from memory."""
        with self._lock:
            facts = self._load_facts(profile_id)
            clean_cat = category.lower().strip()
            if clean_cat in facts and key in facts[clean_cat]:
                del facts[clean_cat][key]
                return self._save_facts(profile_id, facts)
        return False

    # ─────────────────────────────────────────────────────────────────────────
    #  Tier 4: Decisions and Tasks
    # ─────────────────────────────────────────────────────────────────────────
    def record_decision(self, profile_id: str, title: str, rationale: str) -> bool:
        return self.remember_fact(profile_id, "decisions", title, rationale)

    def add_task(self, profile_id: str, task_id: str, description: str, status: str = "pending") -> bool:
        val = f"[{status.upper()}] {description}"
        return self.remember_fact(profile_id, "tasks", task_id, val)

    # ─────────────────────────────────────────────────────────────────────────
    #  Search, Retrieval & Export
    # ─────────────────────────────────────────────────────────────────────────
    def search_memory(self, profile_id: str, query: str, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Searches across conversation history and structured facts for keywords."""
        q = query.lower().strip()
        matches = []
        facts = self._load_facts(profile_id)

        # Search facts
        for cat_name, items in facts.items():
            if category and category.lower() != cat_name.lower():
                continue
            if isinstance(items, dict):
                for k, v in items.items():
                    val_str = v.get("value", "") if isinstance(v, dict) else str(v)
                    if q in k.lower() or q in val_str.lower():
                        matches.append({
                            "type": "fact",
                            "category": cat_name,
                            "key": k,
                            "value": val_str,
                            "score": 1.0 if q == k.lower() else 0.75,
                        })

        # Search recent conversations
        conversations = self.get_conversation_history(profile_id, limit=100)
        for turn in conversations:
            if q in turn["text"].lower():
                matches.append({
                    "type": "conversation",
                    "timestamp": turn["timestamp"],
                    "role": turn["role"],
                    "text": turn["text"],
                    "score": 0.5,
                })

        return sorted(matches, key=lambda x: x["score"], reverse=True)

    def export_memory(self, profile_id: str, format_type: str = "json") -> str:
        """Exports full user memory in JSON or Markdown format."""
        facts = self._load_facts(profile_id)
        conversations = self.get_conversation_history(profile_id, limit=200)

        if format_type.lower() == "markdown":
            md = [f"# J.A.R.V.I.S. Memory Export for Profile: `{profile_id}`\n"]
            md.append(f"Exported At: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            md.append("## 1. Structured Facts & Preferences\n")
            for cat, items in facts.items():
                md.append(f"### {cat.capitalize()}")
                if not items:
                    md.append("_No entries_\n")
                for k, v in items.items():
                    val = v.get("value", "") if isinstance(v, dict) else str(v)
                    md.append(f"- **{k}**: {val}")
                md.append("")
            md.append("## 2. Recent Conversation Log\n")
            for t in conversations[-20:]:
                md.append(f"**[{t['timestamp']}] {t['role'].capitalize()}:** {t['text']}")
            return "\n".join(md)

        # JSON default
        return json.dumps({"profile_id": profile_id, "facts": facts, "recent_conversations": conversations}, indent=2, ensure_ascii=False)


_GLOBAL_MEMORY_ENGINE: Optional[PersistentMemoryEngine] = None


def get_memory_engine() -> PersistentMemoryEngine:
    global _GLOBAL_MEMORY_ENGINE
    if _GLOBAL_MEMORY_ENGINE is None:
        _GLOBAL_MEMORY_ENGINE = PersistentMemoryEngine()
    return _GLOBAL_MEMORY_ENGINE


if __name__ == "__main__":
    mem = get_memory_engine()
    test_user = "demo_user"
    print(f"Testing Persistent Memory Engine for user: {test_user}")
    mem.record_turn(test_user, "user", "Hey Jarvis, remember my favorite project is Quantum Neural Net.")
    mem.remember_fact(test_user, "preferences", "favorite_project", "Quantum Neural Net")
    mem.remember_fact(test_user, "preferences", "secret_key_test", "My API key is AIzaSyD982348234892348234823489234823")
    retrieved = mem.get_fact(test_user, "preferences", "favorite_project")
    scrubbed = mem.get_fact(test_user, "preferences", "secret_key_test")
    print(f"Retrieved Fact: {retrieved}")
    print(f"Scrubbed Fact: {scrubbed}")
    results = mem.search_memory(test_user, "Quantum")
    print(f"Search Results: {len(results)} matches.")

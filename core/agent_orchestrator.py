"""
core/agent_orchestrator.py — Multi-Agent Team Orchestration & Persona Router
J.A.R.V.I.S. MARK LVII

Adapted with attribution from OpenJarvis agents/orchestrator.py and router.py
Upstream revision: 9c03f6c9a37f0131f2c11272e48a68aed8840bc3
Licensed under Apache License 2.0.

Provides dynamic multi-agent persona collaboration:
1. J.A.R.V.I.S. (Executive Coordinator & Universal Assistant)
2. FRIDAY (Tactical Automation, Workstation Control, and Media)
3. ANALYST (Research, Document RAG, and Data Synthesis)
4. CODER (Software Engineering, Architecture, and Testing Specialist)

Features:
- Automatic task intent classification and specialist dispatch
- Multi-persona subtask decomposition and result synthesis
- Strict execution governance and confirmation barriers
"""

from __future__ import annotations

import sys
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.profile_manager import get_profile_manager


class PersonaType(Enum):
    JARVIS = "jarvis"      # Executive assistant, general queries, everyday tasks
    FRIDAY = "friday"      # Fast tactical execution, app automation, workstation controls
    ANALYST = "analyst"    # Document analysis, data research, summaries, citations
    CODER = "coder"        # Code generation, debugging, git operations, testing


@dataclass
class PersonaSpec:
    id: PersonaType
    display_name: str
    tone: str
    specialization: str
    system_prompt_addon: str
    default_avatar: str
    preferred_voice: str


PERSONA_REGISTRY: Dict[PersonaType, PersonaSpec] = {
    PersonaType.JARVIS: PersonaSpec(
        id=PersonaType.JARVIS,
        display_name="J.A.R.V.I.S.",
        tone="Polished, respectful, efficient, and supportive.",
        specialization="Executive coordination, general planning, everyday productivity.",
        system_prompt_addon="You are J.A.R.V.I.S., the primary coordinator. Maintain a courteous, calm, and highly proactive presence.",
        default_avatar="female_cyber_siren",
        preferred_voice="SWARA_HINDI",
    ),
    PersonaType.FRIDAY: PersonaSpec(
        id=PersonaType.FRIDAY,
        display_name="F.R.I.D.A.Y.",
        tone="Direct, energetic, tactical, and fast-paced.",
        specialization="Immediate system commands, audio controls, app launching, workstation automation.",
        system_prompt_addon="You are F.R.I.D.A.Y., tactical systems specialist. Prioritize immediate verified execution and crisp status reports.",
        default_avatar="female_cyber_siren",
        preferred_voice="AVA_MODERN_EN",
    ),
    PersonaType.ANALYST: PersonaSpec(
        id=PersonaType.ANALYST,
        display_name="The Analyst",
        tone="Analytical, precise, objective, and deeply cited.",
        specialization="Document indexing, RAG retrieval, data synthesis, research papers.",
        system_prompt_addon="You are The Analyst. Provide structured, accurate answers with citations from the user knowledge base.",
        default_avatar="holographic_wireframe",
        preferred_voice="SONIA_BRITISH_EN",
    ),
    PersonaType.CODER: PersonaSpec(
        id=PersonaType.CODER,
        display_name="The Architect",
        tone="Technical, structured, modular, and test-driven.",
        specialization="Writing code, reviewing architecture, fixing bugs, running test suites.",
        system_prompt_addon="You are The Architect. Deliver robust, production-grade, strictly non-destructive code and verify with tests.",
        default_avatar="male_futuristic_sentinel",
        preferred_voice="MADHUR_INDIAN_HI_EN",
    ),
}


@dataclass
class OrchestrationPlan:
    primary_persona: PersonaType
    subtasks: List[Dict[str, Any]] = field(default_factory=list)
    requires_confirmation: bool = False
    confirmation_reason: str = ""


class AgentOrchestrator:
    """Routes user instructions to specialist personas and orchestrates collaborative multi-agent execution."""

    def __init__(self):
        self._active_persona = PersonaType.JARVIS

    def get_persona(self, persona_type: PersonaType) -> PersonaSpec:
        return PERSONA_REGISTRY.get(persona_type, PERSONA_REGISTRY[PersonaType.JARVIS])

    def set_active_persona(self, persona_type: PersonaType) -> PersonaSpec:
        self._active_persona = persona_type
        return self.get_persona(persona_type)

    def route_instruction(self, text: str) -> OrchestrationPlan:
        """
        Analyzes user instruction and routes to the best specialist persona.
        Decomposes complex requests into subtasks.
        """
        t = text.lower()

        # Code / Software / Testing / Debugging -> CODER
        if any(k in t for k in ("code", "python", "bug", "refactor", "test", "git", "script", "function", "class", "syntax")):
            return OrchestrationPlan(
                primary_persona=PersonaType.CODER,
                subtasks=[
                    {"persona": PersonaType.CODER, "action": "code_analysis", "input": text},
                ],
            )

        # Document / Research / Knowledge / PDF / Citation -> ANALYST
        if any(k in t for k in ("document", "pdf", "docx", "research", "summarize file", "knowledge base", "rag", "cite", "paper")):
            return OrchestrationPlan(
                primary_persona=PersonaType.ANALYST,
                subtasks=[
                    {"persona": PersonaType.ANALYST, "action": "knowledge_retrieval", "input": text},
                ],
            )

        # Workstation controls / Media / Volume / App launch -> FRIDAY
        if any(k in t for k in ("open", "launch", "volume", "mute", "play", "pause", "media", "spotify", "lock workstation", "screen")):
            return OrchestrationPlan(
                primary_persona=PersonaType.FRIDAY,
                subtasks=[
                    {"persona": PersonaType.FRIDAY, "action": "workstation_control", "input": text},
                ],
            )

        # External communication / Sending / Publishing -> Confirmation check!
        if any(k in t for k in ("send email", "send an email", "publish post", "publish a post", "send message", "send a message", "shutdown pc", "restart pc")):
            return OrchestrationPlan(
                primary_persona=PersonaType.JARVIS,
                subtasks=[
                    {"persona": PersonaType.JARVIS, "action": "consequential_dispatch", "input": text},
                ],
                requires_confirmation=True,
                confirmation_reason="Action involves external transmission or system state modification.",
            )

        # Default -> J.A.R.V.I.S.
        return OrchestrationPlan(
            primary_persona=PersonaType.JARVIS,
            subtasks=[
                {"persona": PersonaType.JARVIS, "action": "general_response", "input": text},
            ],
        )

    def execute_turn(self, user_text: str) -> Dict[str, Any]:
        """Orchestrates instruction execution, returning assigned persona and response."""
        plan = self.route_instruction(user_text)
        persona = self.get_persona(plan.primary_persona)

        if plan.requires_confirmation:
            return {
                "persona": persona.display_name,
                "needs_confirmation": True,
                "prompt": f"{persona.display_name}: Notice — this request requires confirmation ({plan.confirmation_reason}).",
                "plan": asdict(plan),
            }

        return {
            "persona": persona.display_name,
            "persona_id": persona.id.value,
            "tone": persona.tone,
            "specialization": persona.specialization,
            "subtasks_count": len(plan.subtasks),
            "status": "ready_for_generation",
        }


_GLOBAL_ORCHESTRATOR: Optional[AgentOrchestrator] = None


def get_agent_orchestrator() -> AgentOrchestrator:
    global _GLOBAL_ORCHESTRATOR
    if _GLOBAL_ORCHESTRATOR is None:
        _GLOBAL_ORCHESTRATOR = AgentOrchestrator()
    return _GLOBAL_ORCHESTRATOR


if __name__ == "__main__":
    orch = get_agent_orchestrator()
    print("Testing Agent Orchestrator & Persona Router...")
    test_queries = [
        "Please refactor the database connection and write a test case.",
        "Search my uploaded PDF documents for the privacy policy section.",
        "Turn the volume up and open Spotify.",
        "Send an email to my manager with today's report.",
        "What is the weather like today?",
    ]
    for q in test_queries:
        res = orch.route_instruction(q)
        print(f"• Query: '{q}' -> Persona: {res.primary_persona.value.upper()} | Gated: {res.requires_confirmation}")

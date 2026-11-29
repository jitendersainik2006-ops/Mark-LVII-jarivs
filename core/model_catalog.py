"""
core/model_catalog.py — Hardware-Aware Model Registry & Capabilities Catalog
J.A.R.V.I.S. MARK LVII

Adapted with attribution from OpenJarvis intelligence/model_catalog.py
Upstream revision: 9c03f6c9a37f0131f2c11272e48a68aed8840bc3
Licensed under Apache License 2.0.

Provides comprehensive AI model metadata:
- Parameter sizing (3B, 7B, 14B, 70B, Cloud)
- Context length (8K, 32K, 128K, 1M tokens)
- Precision & VRAM estimation (Q4_K_M, Q8_0, FP16)
- Capability tags: function_calling, multimodal_vision, code_synthesis, deep_reasoning
- Hardware matching against Host Tier (LOW_RESOURCE, MEDIUM_RESOURCE, HIGH_RESOURCE)
- STRICT ZERO OLLAMA COMPLIANCE: Direct GGUF/llama.cpp and Cloud APIs only.
"""

from __future__ import annotations

import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.hardware_profiler import HardwareProfile, profile_hardware


@dataclass
class ModelSpec:
    model_id: str
    name: str
    provider: str  # gemini, openai, openai_compat, standalone_gguf
    family: str    # gemini, gpt, qwen, llama, deepseek, mistral
    parameters_b: float
    context_tokens: int
    min_ram_gb: float
    min_vram_gb: float
    capabilities: List[str]  # tools, vision, reasoning, code, chat
    recommended_tier: str    # LOW_RESOURCE, MEDIUM_RESOURCE, HIGH_RESOURCE, ANY
    is_paid: bool = False
    description: str = ""
    download_url_or_repo: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


MODEL_CATALOG: Dict[str, ModelSpec] = {
    # ── Google Gemini Cloud (Primary Recommendation) ────────────────────────
    "gemini-2.5-flash": ModelSpec(
        model_id="gemini-2.5-flash",
        name="Google Gemini 2.5 Flash",
        provider="gemini",
        family="gemini",
        parameters_b=0.0,
        context_tokens=1_048_576,
        min_ram_gb=0.5,
        min_vram_gb=0.0,
        capabilities=["tools", "vision", "reasoning", "code", "chat"],
        recommended_tier="ANY",
        is_paid=False,  # Generous free tier
        description="Lightning-fast multimodal reasoning, 1M token context, native tool calling, zero host footprint.",
    ),
    "gemini-2.5-pro": ModelSpec(
        model_id="gemini-2.5-pro",
        name="Google Gemini 2.5 Pro",
        provider="gemini",
        family="gemini",
        parameters_b=0.0,
        context_tokens=2_097_152,
        min_ram_gb=0.5,
        min_vram_gb=0.0,
        capabilities=["tools", "vision", "deep_reasoning", "code", "chat"],
        recommended_tier="ANY",
        is_paid=False,
        description="Advanced complex reasoning and large-scale architecture analysis.",
    ),
    # ── OpenAI Cloud ────────────────────────────────────────────────────────
    "gpt-4o-mini": ModelSpec(
        model_id="gpt-4o-mini",
        name="OpenAI GPT-4o Mini",
        provider="openai",
        family="gpt",
        parameters_b=0.0,
        context_tokens=128_000,
        min_ram_gb=0.5,
        min_vram_gb=0.0,
        capabilities=["tools", "vision", "code", "chat"],
        recommended_tier="ANY",
        is_paid=True,
        description="High-speed cost-efficient OpenAI model (requires paid API authorization).",
    ),
    "gpt-4o": ModelSpec(
        model_id="gpt-4o",
        name="OpenAI GPT-4o",
        provider="openai",
        family="gpt",
        parameters_b=0.0,
        context_tokens=128_000,
        min_ram_gb=0.5,
        min_vram_gb=0.0,
        capabilities=["tools", "vision", "deep_reasoning", "code", "chat"],
        recommended_tier="ANY",
        is_paid=True,
        description="Flagship multimodal intelligence from OpenAI.",
    ),
    # ── Standalone Local GGUF / llama.cpp (Zero Ollama) ─────────────────────
    "qwen2.5-3b-instruct-q4": ModelSpec(
        model_id="qwen2.5-3b-instruct-q4",
        name="Qwen 2.5 3B Instruct (GGUF)",
        provider="standalone_gguf",
        family="qwen",
        parameters_b=3.0,
        context_tokens=32_768,
        min_ram_gb=4.0,
        min_vram_gb=2.2,
        capabilities=["tools", "code", "chat"],
        recommended_tier="LOW_RESOURCE",
        is_paid=False,
        description="Ultra-efficient standalone local model. Runs on CPU or integrated GPU with 2.2 GB VRAM.",
        download_url_or_repo="Qwen/Qwen2.5-3B-Instruct-GGUF",
    ),
    "llama-3.2-3b-instruct-q4": ModelSpec(
        model_id="llama-3.2-3b-instruct-q4",
        name="Llama 3.2 3B Instruct (GGUF)",
        provider="standalone_gguf",
        family="llama",
        parameters_b=3.2,
        context_tokens=131_072,
        min_ram_gb=4.5,
        min_vram_gb=2.5,
        capabilities=["tools", "chat"],
        recommended_tier="LOW_RESOURCE",
        is_paid=False,
        description="Fast local assistant model with long context support for edge workstations.",
        download_url_or_repo="bartowski/Llama-3.2-3B-Instruct-GGUF",
    ),
    "qwen2.5-7b-instruct-q4": ModelSpec(
        model_id="qwen2.5-7b-instruct-q4",
        name="Qwen 2.5 7B Instruct (GGUF)",
        provider="standalone_gguf",
        family="qwen",
        parameters_b=7.0,
        context_tokens=32_768,
        min_ram_gb=8.0,
        min_vram_gb=5.0,
        capabilities=["tools", "code", "chat"],
        recommended_tier="MEDIUM_RESOURCE",
        is_paid=False,
        description="Balanced high-accuracy local coding and workstation assistant.",
        download_url_or_repo="Qwen/Qwen2.5-7B-Instruct-GGUF",
    ),
    "deepseek-r1-distill-qwen-7b-q4": ModelSpec(
        model_id="deepseek-r1-distill-qwen-7b-q4",
        name="DeepSeek R1 Distill Qwen 7B (GGUF)",
        provider="standalone_gguf",
        family="deepseek",
        parameters_b=7.0,
        context_tokens=32_768,
        min_ram_gb=8.5,
        min_vram_gb=5.5,
        capabilities=["deep_reasoning", "code", "chat"],
        recommended_tier="MEDIUM_RESOURCE",
        is_paid=False,
        description="Local reasoning engine optimized for complex logic and math without cloud calls.",
        download_url_or_repo="bartowski/DeepSeek-R1-Distill-Qwen-7B-GGUF",
    ),
}


class ModelCatalogManager:
    """Manages AI model discovery, capabilities queries, and hardware-aware recommendation."""

    def __init__(self):
        self._catalog = dict(MODEL_CATALOG)

    def list_models(
        self,
        provider: Optional[str] = None,
        capability: Optional[str] = None,
        max_vram_gb: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        """Filters catalog by provider, required capabilities, and VRAM budget."""
        results = []
        for spec in self._catalog.values():
            if provider and spec.provider.lower() != provider.lower():
                continue
            if capability and capability.lower() not in [c.lower() for c in spec.capabilities]:
                continue
            if max_vram_gb is not None and spec.min_vram_gb > max_vram_gb:
                continue
            results.append(spec.to_dict())
        return results

    def get_model(self, model_id: str) -> Optional[ModelSpec]:
        return self._catalog.get(model_id)

    def recommend_models_for_host(self, hw: Optional[HardwareProfile] = None) -> List[Dict[str, Any]]:
        """
        Recommends best-fit cloud and local models based on actual CPU, RAM, GPU, and VRAM.
        Never enforces Ollama.
        """
        host_hw = hw or profile_hardware()
        recommendations = []

        # 1. Cloud recommendation (Zero host overhead)
        gemini = self.get_model("gemini-2.5-flash")
        if gemini:
            recommendations.append({
                "type": "cloud_zero_footprint",
                "model": gemini.to_dict(),
                "reason": "Optimal multimodal speed and 1M context with zero RAM/VRAM footprint.",
            })

        # 2. Local recommendation based on host tier
        vram_gb = sum(g.vram_mb for g in host_hw.gpus) / 1024.0 if host_hw.gpus else 0.0
        if host_hw.tier == "HIGH_RESOURCE" and vram_gb >= 6.0:
            local_spec = self.get_model("qwen2.5-7b-instruct-q4")
        elif host_hw.tier in ("MEDIUM_RESOURCE", "HIGH_RESOURCE") and (vram_gb >= 2.5 or host_hw.ram_total_gb >= 8.0):
            local_spec = self.get_model("qwen2.5-3b-instruct-q4")
        else:
            local_spec = self.get_model("llama-3.2-3b-instruct-q4")

        if local_spec:
            recommendations.append({
                "type": "local_standalone_offline",
                "model": local_spec.to_dict(),
                "reason": f"Runs directly on {host_hw.os_name} host ({host_hw.cpu_cores_logical} cores, {host_hw.ram_total_gb:.1f} GB RAM) without external servers.",
            })

        return recommendations


_GLOBAL_CATALOG_MGR: Optional[ModelCatalogManager] = None


def get_model_catalog() -> ModelCatalogManager:
    global _GLOBAL_CATALOG_MGR
    if _GLOBAL_CATALOG_MGR is None:
        _GLOBAL_CATALOG_MGR = ModelCatalogManager()
    return _GLOBAL_CATALOG_MGR


if __name__ == "__main__":
    mgr = get_model_catalog()
    print("Testing Model Catalog Manager...")
    recs = mgr.recommend_models_for_host()
    for r in recs:
        print(f"• [{r['type'].upper()}]: {r['model']['name']} -> {r['reason']}")

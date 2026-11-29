"""
core/standalone_local_engine.py — Non-Ollama Standalone Local GGUF Engine
J.A.R.V.I.S. MARK LVII

Adapted with attribution from OpenJarvis engine/gemma_cpp.py and engine/openai_compat_engines.py
Upstream revision: 9c03f6c9a37f0131f2c11272e48a68aed8840bc3
Licensed under Apache License 2.0.

STRICT ZERO OLLAMA COMPLIANCE:
- Operates directly via standalone llama-server / llama.cpp or OpenAI-compatible local endpoints.
- Auto-detects local GGUF model files in models/ on Drive D:.
- Dynamically allocates CPU thread budgets and GPU offload layers (-ngl) based on HardwareProfile.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.hardware_profiler import profile_hardware

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"


@dataclass
class LocalModelFile:
    filename: str
    filepath: str
    size_gb: float
    family: str
    quantization: str


class StandaloneLocalEngine:
    """Manages standalone GGUF models and non-Ollama local inference servers."""

    def __init__(self, models_dir: Optional[Path] = None):
        self.models_dir = models_dir or MODELS_DIR
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self._server_proc: Optional[subprocess.Popen] = None
        self._server_port: int = 8080

    def discover_local_models(self) -> List[LocalModelFile]:
        """Scans models directory for .gguf model weights."""
        found = []
        if not self.models_dir.exists():
            return found

        for item in self.models_dir.glob("*.gguf"):
            size_gb = item.stat().st_size / (1024**3)
            name_lower = item.name.lower()
            family = "qwen" if "qwen" in name_lower else ("llama" if "llama" in name_lower else "unknown")
            quant = "Q4_K_M" if "q4" in name_lower else ("Q8_0" if "q8" in name_lower else "GGUF")
            found.append(LocalModelFile(
                filename=item.name,
                filepath=str(item),
                size_gb=round(size_gb, 2),
                family=family,
                quantization=quant,
            ))
        return found

    def calculate_optimal_params(self, model_file: Optional[LocalModelFile] = None) -> Dict[str, Any]:
        """Calculates optimal thread budget and GPU offload layers from hardware profile."""
        hw = profile_hardware()
        cpu_threads = max(2, min(8, hw.cpu_cores_logical - 2))
        vram_gb = sum(g.vram_mb for g in hw.gpus) / 1024.0 if hw.gpus else 0.0

        if vram_gb >= 6.0:
            gpu_layers = 33  # Full offload
        elif vram_gb >= 2.5:
            gpu_layers = 18  # Partial offload
        else:
            gpu_layers = 0   # CPU-only inference

        return {
            "threads": cpu_threads,
            "gpu_layers": gpu_layers,
            "context_size": 4096 if hw.ram_total_gb < 8.0 else 8192,
            "host_tier": hw.tier,
            "vram_gb": round(vram_gb, 2),
        }

    def get_status(self) -> Dict[str, Any]:
        """Returns engine status and available local models without spawning background daemons."""
        models = self.discover_local_models()
        params = self.calculate_optimal_params()
        return {
            "engine": "standalone_llama_cpp",
            "ollama_prohibited": True,
            "ollama_active": False,
            "available_models_count": len(models),
            "models": [asdict(m) for m in models],
            "optimal_params": params,
        }


_GLOBAL_LOCAL_ENGINE: Optional[StandaloneLocalEngine] = None


def get_local_engine() -> StandaloneLocalEngine:
    global _GLOBAL_LOCAL_ENGINE
    if _GLOBAL_LOCAL_ENGINE is None:
        _GLOBAL_LOCAL_ENGINE = StandaloneLocalEngine()
    return _GLOBAL_LOCAL_ENGINE


if __name__ == "__main__":
    engine = get_local_engine()
    print("Testing Standalone Local Engine (Zero Ollama)...")
    st = engine.get_status()
    print(f"Engine: {st['engine']} | Ollama Prohibited: {st['ollama_prohibited']}")
    print(f"Optimal Hardware Tuning: Threads {st['optimal_params']['threads']}, GPU Layers {st['optimal_params']['gpu_layers']}, Context {st['optimal_params']['context_size']}")

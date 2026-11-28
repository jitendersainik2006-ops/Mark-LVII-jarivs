"""
core/hardware_profiler.py — Hardware Profiling & Intelligent AI Model Recommendation Engine
J.A.R.V.I.S. MARK LVII

Adapted with inspiration from OpenJarvis system profiling architectures.
Under Apache License 2.0 attribution.

Inspects host hardware (RAM, CPU, GPU, VRAM, Disk, OS) and provides hardware-aware
model recommendations with memory requirements, prioritizing lightweight non-Ollama
local alternatives and cloud options.
"""

from __future__ import annotations

import os
import platform
import shutil
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import psutil
except ImportError:
    psutil = None


@dataclass
class GPUInfo:
    name: str = "Unknown GPU"
    vram_mb: int = 0
    driver_version: str = "N/A"
    is_dedicated: bool = False
    vendor: str = "Unknown"  # NVIDIA, AMD, Intel, Apple, Unknown


@dataclass
class HardwareProfile:
    os_name: str = ""
    os_version: str = ""
    os_arch: str = ""
    python_version: str = ""
    cpu_model: str = ""
    cpu_cores_physical: int = 1
    cpu_cores_logical: int = 1
    cpu_freq_mhz: float = 0.0
    ram_total_gb: float = 0.0
    ram_available_gb: float = 0.0
    disk_total_gb: float = 0.0
    disk_free_gb: float = 0.0
    disk_drive: str = "D:"
    gpus: List[GPUInfo] = field(default_factory=list)
    tier: str = "LOW_RESOURCE"  # LOW_RESOURCE, MEDIUM_RESOURCE, HIGH_RESOURCE
    recommended_runtime: str = "cloud_first"  # cloud_first, local_lightweight, local_full
    recommended_models: List[Dict[str, Any]] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def detect_gpus() -> List[GPUInfo]:
    """Detect available GPUs via NVML, WMI, or platform tools."""
    detected: List[GPUInfo] = []

    # 1. Try NVIDIA NVML via pynvml
    try:
        import pynvml
        pynvml.nvmlInit()
        device_count = pynvml.nvmlDeviceGetCount()
        for i in range(device_count):
            handle = pynvml.nvmlDeviceGetHandleByIndex(i)
            name = pynvml.nvmlDeviceGetName(handle)
            if isinstance(name, bytes):
                name = name.decode("utf-8", errors="replace")
            mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
            driver = pynvml.nvmlSystemGetDriverVersion()
            if isinstance(driver, bytes):
                driver = driver.decode("utf-8", errors="replace")
            detected.append(
                GPUInfo(
                    name=name,
                    vram_mb=int(mem_info.total // (1024 * 1024)),
                    driver_version=str(driver),
                    is_dedicated=True,
                    vendor="NVIDIA",
                )
            )
        pynvml.nvmlShutdown()
        if detected:
            return detected
    except Exception:
        pass

    # 2. Windows WMI fallback (DirectX / Intel / AMD / NVIDIA)
    if platform.system() == "Windows":
        try:
            import subprocess
            cmd = (
                "powershell -NoProfile -Command "
                "\"Get-CimInstance Win32_VideoController | "
                "Select-Object Name, AdapterRAM, DriverVersion | ConvertTo-Json -Compress\""
            )
            res = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
            if res.returncode == 0 and res.stdout.strip():
                import json
                data = json.loads(res.stdout.strip())
                if isinstance(data, dict):
                    data = [data]
                for item in data:
                    name = item.get("Name", "Generic Display Adapter")
                    raw_ram = item.get("AdapterRAM", 0) or 0
                    vram_mb = int(raw_ram // (1024 * 1024))
                    vendor = "Unknown"
                    is_ded = False
                    n_lower = name.lower()
                    if "nvidia" in n_lower or "geforce" in n_lower or "rtx" in n_lower:
                        vendor = "NVIDIA"
                        is_ded = True
                    elif "amd" in n_lower or "radeon" in n_lower:
                        vendor = "AMD"
                        is_ded = True
                    elif "intel" in n_lower:
                        vendor = "Intel"
                        is_ded = vram_mb > 2048

                    detected.append(
                        GPUInfo(
                            name=name,
                            vram_mb=vram_mb,
                            driver_version=item.get("DriverVersion", "N/A"),
                            is_dedicated=is_ded,
                            vendor=vendor,
                        )
                    )
        except Exception:
            pass

    return detected


def profile_hardware(target_drive: str = "D:") -> HardwareProfile:
    """Profiles current host hardware and produces an actionable profile."""
    prof = HardwareProfile()
    prof.os_name = platform.system()
    prof.os_version = platform.release()
    prof.os_arch = platform.machine()
    prof.python_version = platform.python_version()
    prof.cpu_model = platform.processor() or "Unknown CPU"

    # CPU & RAM via psutil
    if psutil:
        prof.cpu_cores_physical = psutil.cpu_count(logical=False) or 1
        prof.cpu_cores_logical = psutil.cpu_count(logical=True) or 1
        freq = psutil.cpu_freq()
        if freq:
            prof.cpu_freq_mhz = round(freq.max or freq.current, 1)

        mem = psutil.virtual_memory()
        prof.ram_total_gb = round(mem.total / (1024**3), 2)
        prof.ram_available_gb = round(mem.available / (1024**3), 2)
    else:
        prof.ram_total_gb = 8.0
        prof.ram_available_gb = 4.0

    # Disk Space
    drive_to_check = target_drive if os.path.exists(target_drive) else "C:"
    prof.disk_drive = drive_to_check
    try:
        usage = shutil.disk_usage(drive_to_check)
        prof.disk_total_gb = round(usage.total / (1024**3), 2)
        prof.disk_free_gb = round(usage.free / (1024**3), 2)
    except Exception:
        prof.disk_total_gb = 100.0
        prof.disk_free_gb = 20.0

    # GPUs
    prof.gpus = detect_gpus()
    dedicated_vram_mb = max([g.vram_mb for g in prof.gpus if g.is_dedicated], default=0)

    # Classify Tier
    # Note: Ollama is explicitly excluded. We evaluate standalone non-Ollama local options and cloud providers.
    if prof.ram_total_gb < 8.0 and dedicated_vram_mb < 2048:
        prof.tier = "LOW_RESOURCE"
        prof.recommended_runtime = "cloud_first"
        prof.warnings.append(
            f"Device has {prof.ram_total_gb} GB RAM. Cloud AI (Google Gemini / OpenAI) is recommended for best performance without lag."
        )
    elif prof.ram_total_gb >= 16.0 or dedicated_vram_mb >= 6144:
        prof.tier = "HIGH_RESOURCE"
        prof.recommended_runtime = "local_full"
    else:
        prof.tier = "MEDIUM_RESOURCE"
        prof.recommended_runtime = "local_lightweight"

    # Model Recommendations (Non-Ollama local + Cloud options)
    recs = []
    # Cloud option (Always universal, instant, zero disk download)
    recs.append({
        "provider": "gemini",
        "name": "Google Gemini 2.5 Flash (Cloud)",
        "type": "cloud",
        "description": "Ultra-fast multimodal reasoning, near-zero host RAM/disk usage, official SDK support.",
        "download_size_mb": 0,
        "recommended_for": "All systems, especially low-resource setups.",
        "is_default": True,
        "is_paid": False,
        "free_tier_available": True,
    })
    recs.append({
        "provider": "openai",
        "name": "OpenAI GPT-4o-mini (Cloud)",
        "type": "cloud",
        "description": "High performance low-latency conversational cloud model.",
        "download_size_mb": 0,
        "recommended_for": "Users with OpenAI API credentials.",
        "is_default": False,
        "is_paid": True,
        "free_tier_available": False,
    })

    # Standalone Local Alternatives (Non-Ollama: llama.cpp / GGUF direct / ONNX)
    if prof.tier in ("MEDIUM_RESOURCE", "HIGH_RESOURCE"):
        recs.append({
            "provider": "llama_cpp_direct",
            "name": "Qwen2.5-3B-Instruct (GGUF Q4_K_M)",
            "type": "local_standalone",
            "description": "Lightweight local model via llama-cpp standalone engine without external service dependencies.",
            "download_size_mb": 2100,
            "min_ram_gb": 6.0,
            "min_vram_mb": 2048,
            "recommended_for": "Medium setups desiring private offline inference without Ollama.",
            "requires_download_permission": True,
        })
        if prof.tier == "HIGH_RESOURCE":
            recs.append({
                "provider": "llama_cpp_direct",
                "name": "Llama-3.2-3B-Instruct (GGUF Q4_K_M)",
                "type": "local_standalone",
                "description": "High quality lightweight local assistant model.",
                "download_size_mb": 2200,
                "min_ram_gb": 8.0,
                "min_vram_mb": 3072,
                "recommended_for": "Dedicated GPU systems desiring fast local offline assistant.",
                "requires_download_permission": True,
            })

    prof.recommended_models = recs
    return prof


if __name__ == "__main__":
    p = profile_hardware()
    print("=" * 65)
    print("  J.A.R.V.I.S. MARK LVII — HARDWARE PROFILE REPORT")
    print("=" * 65)
    print(f"OS        : {p.os_name} {p.os_version} ({p.os_arch})")
    print(f"CPU       : {p.cpu_model} ({p.cpu_cores_physical} cores, {p.cpu_cores_logical} threads @ {p.cpu_freq_mhz} MHz)")
    print(f"RAM       : {p.ram_available_gb} GB free / {p.ram_total_gb} GB total")
    print(f"Disk ({p.disk_drive}) : {p.disk_free_gb} GB free / {p.disk_total_gb} GB total")
    print(f"Tier      : {p.tier} ({p.recommended_runtime})")
    for g in p.gpus:
        print(f"GPU       : {g.name} ({g.vram_mb} MB VRAM, {g.vendor})")
    print("\nRecommended AI Providers & Models:")
    for m in p.recommended_models:
        print(f"  • [{m['type'].upper()}] {m['name']} — {m['description']}")
    print("=" * 65)

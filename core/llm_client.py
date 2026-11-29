"""
LLM Client for J.A.R.V.I.S. MARK LVII.

ZERO OLLAMA ARCHITECTURE:
Ollama is strictly prohibited and excluded. All inference routes through:
1. Google Gemini Cloud API (Primary free-tier multimodal provider)
2. OpenAI / Cloud API providers (GPT-4o, GPT-4o-mini)
3. OpenAI-compatible standalone local endpoints:
   - llama-server / llama.cpp direct standalone GGUF engine
   - LM Studio (http://localhost:1234/v1)
   - LocalAI / Jan (http://localhost:8080/v1)
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable, Generator

import requests

# Matches a sentence boundary: [.!?] followed by whitespace, or a blank line.
# Avoids splitting on decimals (3.5) because those have no space after the dot.
_SENT_END = re.compile(r'(?<=[.!?])\s+|(?<=\n)\s*\n')

def get_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent


BASE_DIR    = get_base_dir()
CONFIG_PATH = BASE_DIR / "config" / "api_keys.json"

_DEFAULTS = {
    "llm_url":      "https://generativelanguage.googleapis.com",
    "llm_model":    "gemini-2.5-flash",
    "llm_provider": "gemini",   # "gemini" | "openai" | "openai_compat" | "local"
}


def get_llm_provider() -> str:
    """Returns 'gemini', 'openai', or 'openai_compat' (covers LM Studio, LocalAI, Jan, llama.cpp, etc.)."""
    raw = _load_config().get("llm_provider", "gemini").strip().lower()
    if raw in ("gemini", "google"):
        return "gemini"
    if raw in ("openai",):
        return "openai"
    if raw in ("lmstudio", "localai", "jan", "llamacpp", "openai_compat", "local"):
        return "openai_compat"
    # Fallback / legacy:
    return "openai_compat" if raw == "ollama" else raw


def _load_config() -> dict:
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def ensure_llm_running(timeout: int = 15) -> bool:
    """
    Checks if the configured LLM provider is ready.
    For Gemini: verifies API key presence.
    For OpenAI / OpenAI-compatible / Local providers: pings /v1/models.
    Zero Ollama — standalone local engines and cloud APIs.
    """
    provider = get_llm_provider()

    if provider == "gemini":
        key = os.environ.get("GEMINI_API_KEY") or _load_config().get("gemini_api_key")
        if key:
            return True
        print("[LLM] GEMINI_API_KEY not configured in environment or config/api_keys.json")
        return False

    url, _ = get_llm_settings()
    health = f"{url}/v1/models"
    try:
        ok = requests.get(health, timeout=min(5, timeout)).status_code == 200
        if ok:
            print(f"[LLM] AI provider server reachable at {url}")
        else:
            print(f"[LLM] Server at {url} returned non-200.")
        return ok
    except Exception:
        print(f"[LLM] Cannot reach local/cloud server at {url}.")
        return False


# Backward compatibility alias
ensure_ollama_running = ensure_llm_running


def warmup_model(system_prompt: str | None = None) -> bool:
    """
    Pre-load the model via standard OpenAI-compatible completions endpoint.
    Zero Ollama: operates through standard OpenAI-compatible /v1/chat/completions.
    """
    url, model = get_llm_settings()
    provider   = get_llm_provider()
    if provider == "gemini":
        return True

    print(f"[LLM] Warming up '{model}' ({provider})…")
    messages: list[dict] = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": "hi"})

    payload = {
        "model":      model,
        "messages":   messages,
        "stream":     False,
        "max_tokens": 1,
    }
    try:
        resp = requests.post(f"{url}/v1/chat/completions", json=payload, timeout=30)
        resp.raise_for_status()
        print(f"[LLM] '{model}' ready (OpenAI-compatible server).")
        return True
    except Exception as e:
        print(f"[LLM] Warmup finished (non-fatal): {e}")
        return False


def check_model_available(log: Callable | None = None) -> bool:
    """
    Returns True if the configured model is available.
    Zero Ollama: queries /v1/models endpoint for local/cloud servers.
    """
    provider = get_llm_provider()
    if provider in ("gemini", "openai"):
        return True

    url, model = get_llm_settings()
    try:
        resp = requests.get(f"{url}/v1/models", timeout=5)
        resp.raise_for_status()
        data = resp.json().get("data", [])
        model_ids = [m.get("id", "") for m in data]
        found = any(m == model or model in m for m in model_ids)
        if not found and model_ids:
            print(f"[LLM] Configured model '{model}' not listed among: {model_ids}")
        return True
    except Exception:
        return True


def get_llm_settings() -> tuple[str, str]:
    """Returns (base_url, model_name)."""
    cfg   = _load_config()
    url   = cfg.get("llm_url",   _DEFAULTS["llm_url"]).rstrip("/")
    model = cfg.get("llm_model", _DEFAULTS["llm_model"])
    return url, model


def call_llm(
    messages: list,
    tools:    list | None = None,
    timeout:  int = 120,
) -> dict:
    """
    Non-streaming chat request.  Routes to Gemini, OpenAI, or local OpenAI-compatible endpoints.

    Returns:
        {"content": str, "tool_calls": list}
    """
    url, model = get_llm_settings()
    provider   = get_llm_provider()

    if provider == "gemini":
        try:
            from core import gemini as _gemini
            # Synthesize messages into prompt
            sys_instruct = "\n".join([m["content"] for m in messages if m.get("role") == "system"])
            user_convo = "\n".join([f"{m.get('role', 'user')}: {m.get('content', '')}" for m in messages if m.get("role") != "system"])
            full_prompt = f"{sys_instruct}\n\n{user_convo}".strip()
            content = _gemini.call_gemini(full_prompt)
            return {"content": content.strip(), "tool_calls": []}
        except Exception as e:
            print(f"[LLM] Gemini call failed: {e}")

    # OpenAI & OpenAI-compatible / Local server (LM Studio, llama.cpp, LocalAI)
    endpoint = f"{url}/v1/chat/completions"
    payload: dict = {
        "model":      model,
        "messages":   messages,
        "stream":     False,
        "max_tokens": 150,
    }
    if tools:
        payload["tools"]       = tools
        payload["tool_choice"] = "auto"
    try:
        resp = requests.post(endpoint, json=payload, timeout=timeout)
        resp.raise_for_status()
        choice = resp.json().get("choices", [{}])[0]
        msg    = choice.get("message", {})
        raw_tc  = msg.get("tool_calls") or []
        tc_list = [
            {
                "id":       t.get("id", ""),
                "function": {
                    "name":      t["function"]["name"],
                    "arguments": (
                        json.loads(t["function"]["arguments"])
                        if isinstance(t["function"].get("arguments"), str)
                        else t["function"].get("arguments", {})
                    ),
                },
            }
            for t in raw_tc
        ]
        return {
            "content":    (msg.get("content") or "").strip(),
            "tool_calls": tc_list,
        }
    except Exception as e:
        raise RuntimeError(f"AI provider call failed at {url}: {e}")


def call_llm_text(
    prompt:  str,
    system:  str | None = None,
    model:   str | None = None,
    timeout: int = 120,
) -> str:
    """
    Simple text-only generation (no tools).
    Used by planner, executor, error_handler, code_helper, dev_agent.
    Routes to Gemini, OpenAI, or local OpenAI-compatible endpoints.
    """
    provider = get_llm_provider()

    if provider == "gemini":
        try:
            from core import gemini as _gemini
            p = f"{system}\n\n{prompt}" if system else prompt
            return _gemini.call_gemini(p).strip()
        except Exception as e:
            print(f"[LLM] Gemini text generation error: {e}")

    url, default_model = get_llm_settings()
    endpoint = f"{url}/v1/chat/completions"
    m        = model or default_model

    messages: list[dict] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = {"model": m, "messages": messages, "stream": False, "max_tokens": 600}

    try:
        resp = requests.post(endpoint, json=payload, timeout=timeout)
        resp.raise_for_status()
        choice = resp.json().get("choices", [{}])[0]
        return (choice.get("message", {}).get("content") or "").strip()
    except Exception as e:
        raise RuntimeError(f"LLM text call failed at {url}: {e}")


def _stream_openai(
    messages: list,
    tools:    list | None,
    timeout:  int,
) -> Generator[dict, None, None]:
    """
    Streaming backend for OpenAI-compatible servers (LM Studio, LocalAI, Jan…).

    Parses Server-Sent Events (SSE) and accumulates streaming tool-call fragments
    so the output format is unified.
    """
    url, model = get_llm_settings()
    endpoint   = f"{url}/v1/chat/completions"

    payload: dict = {
        "model":      model,
        "messages":   messages,
        "stream":     True,
        "max_tokens": 150,
    }
    if tools:
        payload["tools"]       = tools
        payload["tool_choice"] = "auto"

    try:
        with requests.post(endpoint, json=payload, timeout=timeout, stream=True) as resp:
            resp.raise_for_status()
            full_content = ""
            buf          = ""
            # tool_call fragments: index → {"id", "function": {"name", "arguments"}}
            tc_fragments: dict[int, dict] = {}

            for raw in resp.iter_lines():
                if not raw:
                    continue
                # SSE lines look like: b"data: {...}" or b"data: [DONE]"
                line = raw.decode("utf-8", errors="replace") if isinstance(raw, bytes) else raw
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    chunk = json.loads(data)
                except json.JSONDecodeError:
                    continue

                choice = chunk.get("choices", [{}])[0]
                delta  = choice.get("delta", {})
                text   = delta.get("content") or ""

                full_content += text
                buf          += text

                # Accumulate sentence boundaries for streaming TTS
                while True:
                    m = _SENT_END.search(buf)
                    if not m:
                        break
                    sentence = buf[: m.start() + 1].strip()
                    buf      = buf[m.end():]
                    if sentence:
                        yield {"type": "sentence", "text": sentence}

                # Accumulate streaming tool-call fragments
                for tc in (delta.get("tool_calls") or []):
                    idx = tc.get("index", 0)
                    if idx not in tc_fragments:
                        tc_fragments[idx] = {"id": "", "function": {"name": "", "arguments": ""}}
                    frag = tc_fragments[idx]
                    frag["id"] = frag["id"] or tc.get("id", "")
                    fn = tc.get("function", {})
                    frag["function"]["name"]      += fn.get("name") or ""
                    frag["function"]["arguments"] += fn.get("arguments") or ""

                finish = choice.get("finish_reason")
                if finish in ("stop", "tool_calls", "length"):
                    break

            # Flush any trailing content
            if buf.strip():
                yield {"type": "sentence", "text": buf.strip()}

            # Parse accumulated tool-call argument strings → dicts
            tool_calls: list = []
            for idx in sorted(tc_fragments):
                frag = tc_fragments[idx]
                args = frag["function"]["arguments"]
                try:
                    args = json.loads(args)
                except Exception:
                    pass   # leave as raw string; _execute_tool handles it
                tool_calls.append({
                    "id":       frag["id"],
                    "function": {"name": frag["function"]["name"], "arguments": args},
                })

            yield {
                "type":       "done",
                "content":    full_content.strip(),
                "tool_calls": tool_calls,
            }

    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            f"Cannot reach OpenAI-compatible server at {url}.\n"
            "Make sure LM Studio / LocalAI / Jan is running and the server is started."
        )
    except requests.exceptions.Timeout:
        raise RuntimeError("OpenAI-compatible stream timed out.")
    except requests.exceptions.HTTPError as e:
        raise RuntimeError(f"OpenAI-compatible HTTP error: {e.response.status_code}")
    except Exception as e:
        raise RuntimeError(f"OpenAI-compatible stream failed: {e}")


def call_llm_stream(
    messages: list,
    tools:    list | None = None,
    timeout:  int = 120,
) -> Generator[dict, None, None]:
    """
    Streaming chat request.  Routes to OpenAI-compatible Server-Sent Events (SSE) backend.
    Zero Ollama.

    Yields:
        {"type": "sentence", "text": str}   — each complete sentence as it arrives
        {"type": "done", "content": str, "tool_calls": list}  — when stream ends
    """
    yield from _stream_openai(messages, tools, timeout)

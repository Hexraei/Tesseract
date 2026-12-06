"""Model client (standard library only) with a response cache.

Every response is stored in cache/<hash>.json. With the same prompts, a later run replays the
cache and needs no API key. Set TF_REFRESH=1 to ignore the cache and call the model again.

Providers:
  TF_PROVIDER=anthropic  needs ANTHROPIC_API_KEY
  TF_PROVIDER=openai     any OpenAI-compatible chat API. Used for our submission with:
      NVIDIA NIM:  TF_BASE_URL=https://integrate.api.nvidia.com/v1  TF_MODEL=nvidia/nemotron-3-ultra-550b-a55b
      Gemini:      TF_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai  TF_MODEL=gemini-3.5-flash
      The provider's key goes in OPENAI_API_KEY.
Rate limits (HTTP 429) and server errors (5xx) are retried with backoff, honouring Retry-After.
Reasoning text is removed from the answer, so only the answer reaches the JSON / edit-block parsers.
"""
import contextlib
import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request

from . import config
from .util import log, write


class LLMUnavailable(RuntimeError):
    pass


MAX_RETRIES = int(os.environ.get("TF_MAX_RETRIES", "8"))
HTTP_TIMEOUT = int(os.environ.get("TF_TIMEOUT", "420"))   # seconds; slow reasoning models can take minutes
MIN_INTERVAL = float(os.environ.get("TF_MIN_INTERVAL", "0"))   # seconds between calls, to stay under a rate limit
MAX_OUT = int(os.environ.get("TF_MAX_TOKENS", "8000"))
_last_call = [0.0]


def _key(system, prompt, model=None):
    # A model override (solver models) is part of the key; the default generator model is not.
    salt = os.environ.get("TF_CACHE_SALT")   # optional: forces fresh model calls, e.g. a different model on a replayed prompt
    h = hashlib.sha256(json.dumps([system, prompt] + ([model] if model else []) + ([salt] if salt else [])).encode()).hexdigest()
    return config.CACHE / f"{h[:24]}.json"


def _post(url, headers, body):
    """POST with retry on 429 / 5xx / network errors. Other HTTP errors fail at once with the server's message."""
    delay = 5.0
    for attempt in range(MAX_RETRIES + 1):
        wait = MIN_INTERVAL - (time.time() - _last_call[0])
        if wait > 0:
            time.sleep(wait)
        _last_call[0] = time.time()
        req = urllib.request.Request(url, json.dumps(body).encode(), headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            text = e.read().decode("utf-8", "replace")[:800]
            if e.code in (429, 500, 502, 503, 504) and attempt < MAX_RETRIES:
                with contextlib.suppress(TypeError, ValueError):
                    delay = max(delay, float(e.headers.get("retry-after", 0)))
                log(f"HTTP {e.code}, waiting {delay:.0f}s (retry {attempt + 1}/{MAX_RETRIES}): {text[:160]}")
                time.sleep(delay)
                delay = min(delay * 2, 90)
                continue
            if e.code == 413 or "too large" in text.lower() or "tokens per minute" in text.lower() and e.code != 429:
                raise RuntimeError(f"request too large for this model or plan (HTTP {e.code}): {text}") from e
            raise RuntimeError(f"model API error HTTP {e.code}: {text}") from e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt < MAX_RETRIES:
                log(f"network error {e}, waiting {delay:.0f}s")
                time.sleep(delay)
                delay = min(delay * 2, 90)
                continue
            raise
    raise RuntimeError("model API: retries exhausted")


def clean(text):
    """Drop reasoning blocks some models put into the answer."""
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S)
    text = re.sub(r"<\|channel\|>analysis<\|message\|>.*?<\|end\|>", "", text, flags=re.S)
    text = re.sub(r"^<\|channel\|>final<\|message\|>", "", text.strip())
    return text.strip() + "\n"


def complete(system, prompt, tag="", model=None):
    """model=None uses TF_MODEL. Solver calls pass TF_CLARITY_MODEL / TF_WEAK_MODEL / TF_STRONG_MODEL."""
    provider = config.PROVIDER
    path = _key(system, prompt, model)
    model = model or config.MODEL
    if path.exists() and not os.environ.get("TF_REFRESH"):
        log(f"model cache hit {path.name} ({tag})")
        return json.loads(path.read_text())["text"]
    if not model:
        raise LLMUnavailable("TF_MODEL not set and no cached response for this prompt")
    if provider == "anthropic":
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise LLMUnavailable("ANTHROPIC_API_KEY not set and no cached response for this prompt")
        out = _post("https://api.anthropic.com/v1/messages",
                    {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                    {"model": model, "max_tokens": MAX_OUT, "system": system,
                     "messages": [{"role": "user", "content": prompt}]})
        text = "".join(b.get("text", "") for b in out["content"] if b.get("type", "text") == "text")
    else:
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            raise LLMUnavailable("OPENAI_API_KEY not set (for Groq put the Groq key in it) and no cached response")
        base = (config.BASE_URL or "https://api.openai.com/v1").rstrip("/")
        # Only plain chat parameters. No response_format and no tools: Groq's gpt-oss models can reject them,
        # and the pipeline parses the answer text itself. max_tokens is accepted by Groq and OpenAI-compatible servers.
        body = {"model": model, "temperature": 0.2, "max_tokens": MAX_OUT,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]}
        effort = os.environ.get("TF_REASONING_EFFORT")      # optional: none | low | medium | high
        only = os.environ.get("TF_REASONING_EFFORT_MODELS")  # optional comma list: apply the effort to these models only
        if effort and (not only or model in only.split(",")):
            body["reasoning_effort"] = effort
        out = _post(base + "/chat/completions",
                    {"Authorization": "Bearer " + key, "content-type": "application/json",
                     "user-agent": "tesseract-taskfactory/1.0"}, body)
        msg = out["choices"][0]["message"]
        text = msg.get("content") or ""     # the separate "reasoning" field, if present, is ignored on purpose
        why = (f"finish_reason={out['choices'][0].get('finish_reason')}, "
               f"reasoning_chars={len(msg.get('reasoning') or msg.get('reasoning_content') or '')}")
    text = clean(text)
    if len(text.strip()) < 20:
        raise RuntimeError(f"model returned an empty answer ({tag}); {why if provider != 'anthropic' else ''}"
                           " (finish_reason=length means reasoning used the whole TF_MAX_TOKENS budget)")
    write(path, json.dumps({"provider": provider, "model": model, "tag": tag, "text": text}, indent=1))
    return text

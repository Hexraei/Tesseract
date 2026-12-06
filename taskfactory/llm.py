"""Model client (standard library only) with a response cache.

Every response is stored in cache/<hash>.json. With the same prompts, a later run replays the
cache and needs no API key. Set TF_REFRESH=1 to ignore the cache and call the model again.
"""
import hashlib, json, os, urllib.request
from . import config
from .util import write, log


class LLMUnavailable(RuntimeError):
    pass


def _key(provider, model, system, prompt):
    h = hashlib.sha256(json.dumps([system, prompt]).encode()).hexdigest()
    return config.CACHE / f"{h[:24]}.json"


def _post(url, headers, body):
    req = urllib.request.Request(url, json.dumps(body).encode(), headers, method="POST")
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def complete(system, prompt, tag=""):
    provider, model = config.PROVIDER, config.MODEL
    path = _key(provider, model, system, prompt)
    if path.exists() and not os.environ.get("TF_REFRESH"):
        log(f"model cache hit {path.name} ({tag})")
        return json.loads(path.read_text())["text"]
    if provider == "anthropic":
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise LLMUnavailable("ANTHROPIC_API_KEY not set and no cached response for this prompt")
        out = _post("https://api.anthropic.com/v1/messages",
                    {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                    {"model": model, "max_tokens": 16000, "system": system,
                     "messages": [{"role": "user", "content": prompt}]})
        text = "".join(b.get("text", "") for b in out["content"])
    else:
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            raise LLMUnavailable("OPENAI_API_KEY not set and no cached response for this prompt")
        base = config.BASE_URL or "https://api.openai.com/v1"
        out = _post(base + "/chat/completions",
                    {"Authorization": "Bearer " + key, "content-type": "application/json"},
                    {"model": model, "messages": [{"role": "system", "content": system},
                                                  {"role": "user", "content": prompt}]})
        text = out["choices"][0]["message"]["content"]
    write(path, json.dumps({"provider": provider, "model": model, "tag": tag, "text": text}, indent=1))
    return text

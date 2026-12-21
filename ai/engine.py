"""OpenCode CLI adapter for the isolated Omega AI lab."""
import hashlib
import json
import os
import re
import subprocess
import tempfile
import threading
from pathlib import Path


def stream(user, chat, model, messages):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.:/-]{0,159}', model):
        raise ValueError('invalid model')
    root = Path(os.getenv("OMEGA_ENGINE_ROOT", "~/.omega-engine")).expanduser().resolve()
    key = hashlib.sha256(json.dumps([user, chat]).encode()).hexdigest()
    scope = root / key
    scope.mkdir(parents=True, mode=0o700, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scope) as work:
        yield from _run(Path(work), model, messages)


def _run(home, model, messages):
    config = {
        "share": "disabled", "autoupdate": False, "permission": {"*": "deny"},
        "agent": {"title": {"disable": True}, "summary": {"disable": True}},
        "enabled_providers": ["omega"],
        "provider": {"omega": {
            "npm": "@ai-sdk/openai-compatible", "name": "Omega",
            "options": {
                "baseURL": os.getenv("OMEGA_MODEL_URL", "http://127.0.0.1:11434/v1"),
                "apiKey": os.getenv("OMEGA_MODEL_KEY", "local"),
            },
            "models": {model: {"name": model}}
        }}
    }
    env = {
        "HOME": str(home), "PATH": os.environ["PATH"], "TMPDIR": str(home),
        "OPENCODE_CONFIG_CONTENT": json.dumps(config),
        "OPENCODE_DISABLE_PROJECT_CONFIG": "1", "OPENCODE_DISABLE_CLAUDE_CODE": "1",
        "OPENCODE_DISABLE_MODELS_FETCH": "1", "OPENCODE_DISABLE_DEFAULT_PLUGINS": "1",
        "OPENCODE_DISABLE_AUTOUPDATE": "1", "OPENCODE_DISABLE_LSP_DOWNLOAD": "1",
    }
    cmd = [os.getenv("OMEGA_OPENCODE", "opencode"), "run", "--pure", "--format", "json",
           "--model", "omega/" + model]
    prompt = "Continue the following JSON transcript. Answer the final user in their language.\n"
    prompt += json.dumps([{"role": m["role"], "text": m["text"]} for m in messages],
                         ensure_ascii=False)
    totals = dict(input=0, output=0, cost=0)
    finished = replied = False
    with tempfile.TemporaryFile(dir=home) as source:
        source.write(prompt.encode())
        source.seek(0)
        with subprocess.Popen(cmd, env=env, cwd=home, stdin=source, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL) as proc:
            watchdog = threading.Timer(120, proc.kill)
            watchdog.start()
            try:
                for line in proc.stdout:
                    event = json.loads(line)
                    part = event.get("part", {})
                    if event["type"] == "text" and part.get("text"):
                        replied = True
                        yield part["text"]
                    elif event["type"] == "step_finish":
                        finished = part.get("reason") == "stop"
                        for field in ("input", "output"):
                            totals[field] += part["tokens"][field]
                        totals["cost"] += part.get("cost", 0)
                    elif event["type"] in ("error", "tool_use"):
                        raise RuntimeError("OpenCode request rejected")
                if proc.wait() or not replied or not finished:
                    raise RuntimeError("OpenCode response incomplete")
            finally:
                watchdog.cancel()
                if proc.poll() is None:
                    proc.kill()
    yield totals

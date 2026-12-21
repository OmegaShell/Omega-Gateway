"""Real OpenCode CLI, simulated OpenAI-compatible provider."""
import json
import os
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
from engine import stream


class Model(BaseHTTPRequestHandler):
    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert payload["model"] == "test-model"
        assert "omega-test" in str(payload["messages"])
        assert not payload.get("tools"), [t["function"]["name"] for t in payload["tools"]]
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for word in ("OMEGA", " OK", ""):
            entry = dict(id="local", model="test-model", created=123, object="chat.completion.chunk",
                         choices=[dict(index=0, delta=dict(content=word), finish_reason=None if word else "stop")])
            if not word:
                entry["usage"] = dict(prompt_tokens=11, completion_tokens=2, total_tokens=13)
            self.wfile.write(("data: " + json.dumps(entry) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


if __name__ == '__main__':
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as server, tempfile.TemporaryDirectory() as root:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with patch.dict(os.environ, OMEGA_ENGINE_ROOT=root, OMEGA_MODEL_KEY="dummy",
                        OMEGA_MODEL_URL=f"http://127.0.0.1:{server.server_port}/v1"):
            for account in ("one", "two"):
                parts = list(stream(account, "same", "test-model", [dict(role="user", text="omega-test")]))
                print(parts)
                assert "".join(parts[:-1]) == "OMEGA OK"
                assert parts[-1] == dict(input=11, output=2, cost=0)
            assert len(os.listdir(root)) == 2
            assert all(not os.listdir(os.path.join(root, scope)) for scope in os.listdir(root))
        server.shutdown()

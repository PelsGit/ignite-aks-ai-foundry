"""Local-only demo UI proxy for a deployed Foundry hosted agent."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from azure.identity import DefaultAzureCredential

ROOT = Path(__file__).resolve().parent
MAX_REQUEST = 16384


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def get_agent_endpoint():
    endpoint = os.environ.get("CALDOVA_AGENT_ENDPOINT", "")
    parsed = urlsplit(endpoint)
    if (parsed.scheme != "https" or not parsed.hostname
            or not parsed.hostname.endswith(".services.ai.azure.com")
            or parsed.port not in (None, 443) or parsed.username or parsed.password
            or not parsed.path.endswith("/endpoint/protocols/openai/responses")
            or parsed.query != "api-version=v1" or parsed.fragment):
        raise ValueError("Set CALDOVA_AGENT_ENDPOINT to the HTTPS Responses endpoint shown by azd ai agent show.")
    return endpoint


def invoke_agent(message, previous_response_id=None):
    endpoint = get_agent_endpoint()
    credential = DefaultAzureCredential()
    try:
        token = credential.get_token("https://ai.azure.com/.default").token
    finally:
        credential.close()
    payload = {"input": message, "stream": False}
    if previous_response_id:
        payload["previous_response_id"] = previous_response_id
    request = Request(endpoint, data=json.dumps(payload).encode("utf-8"),
                      headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                      method="POST")
    with build_opener(NoRedirect()).open(request, timeout=180) as response:
        result = json.load(response)
    text = "\n".join(
        part.get("text", "")
        for item in result.get("output", []) if item.get("type") == "message"
        for part in item.get("content", []) if part.get("type") == "output_text"
    ).strip()
    if not text or not result.get("id"):
        raise ValueError("The agent returned no response text or response ID.")
    return {"text": text, "id": result["id"]}


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, value):
        body = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/cases":
            self.send_json(200, json.loads((ROOT / "cases.json").read_text(encoding="utf-8")))
        elif self.path == "/":
            body = (ROOT / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/api/investigate":
            self.send_error(404)
            return
        origin = self.headers.get("Origin")
        if origin != f"http://127.0.0.1:{self.server.server_port}":
            self.send_json(403, {"error": "Invalid request origin."})
            return
        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"error": "Expected JSON."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_REQUEST:
                raise ValueError("Invalid request size.")
            body = json.loads(self.rfile.read(length))
            message = body.get("message")
            previous = body.get("previous_response_id")
            if not isinstance(message, str) or not message.strip() or len(message) > 4000:
                raise ValueError("Enter a message of at most 4000 characters.")
            if previous is not None and (not isinstance(previous, str) or len(previous) > 256):
                raise ValueError("Invalid response ID.")
            self.send_json(200, invoke_agent(message, previous))
        except (ValueError, json.JSONDecodeError) as exc:
            self.send_json(400, {"error": str(exc)})
        except HTTPError as exc:
            self.send_json(502, {"error": f"Foundry returned HTTP {exc.code}; check the endpoint and access."})
        except (URLError, OSError) as exc:
            self.send_json(502, {"error": f"Could not reach Foundry: {exc.reason if isinstance(exc, URLError) else exc}"})
        except Exception as exc:
            self.send_json(502, {"error": f"Agent invocation failed ({type(exc).__name__}). Check local credentials and configuration."})


if __name__ == "__main__":
    port = int(os.environ.get("CALDOVA_UI_PORT", "8765"))
    print(f"Caldova demo: http://127.0.0.1:{port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()

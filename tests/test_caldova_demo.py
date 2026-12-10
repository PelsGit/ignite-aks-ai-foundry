import importlib.util
import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "demos" / "caldova-agent"
spec = importlib.util.spec_from_file_location("caldova_frontend", DEMO / "frontend.py")
frontend = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frontend)


class FrontendTests(unittest.TestCase):
    def test_requires_hosted_agent_responses_endpoint(self):
        valid = "https://example.services.ai.azure.com/api/projects/demo/agents/caldova/endpoint/protocols/openai/responses?api-version=v1"
        for endpoint, accepted in [(valid, True), ("http://example.test/responses", False),
                                   ("https://example.test/openai/v1/responses?api-version=v1", False),
                                   ("https://evil.test/agents/demo/endpoint/protocols/openai/responses?api-version=v1", False)]:
            with self.subTest(endpoint=endpoint), patch.dict("os.environ", {"CALDOVA_AGENT_ENDPOINT": endpoint}):
                if accepted:
                    self.assertEqual(frontend.get_agent_endpoint(), endpoint)
                else:
                    with self.assertRaises(ValueError):
                        frontend.get_agent_endpoint()

    def test_invocation_passes_continuation_and_returns_agent_text(self):
        class Token:
            token = "private-token"

        class Credential:
            def get_token(self, scope):
                self.scope = scope
                return Token()

            def close(self):
                pass

        class Response:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def read(self, *args):
                return json.dumps({"id": "next", "output": [
                    {"type": "message", "content": [{"type": "output_text", "text": "Evidence summary"}]}
                ]}).encode()

        endpoint = "https://example.services.ai.azure.com/agents/demo/endpoint/protocols/openai/responses?api-version=v1"
        with patch.dict("os.environ", {"CALDOVA_AGENT_ENDPOINT": endpoint}), \
                patch.object(frontend, "DefaultAzureCredential", Credential), \
                patch.object(frontend, "build_opener") as build_opener:
            build_opener.return_value.open.return_value = Response()
            result = frontend.invoke_agent("Why?", "previous")
        request = build_opener.return_value.open.call_args.args[0]
        self.assertEqual(json.loads(request.data), {"input": "Why?", "stream": False, "previous_response_id": "previous"})
        self.assertEqual(result, {"text": "Evidence summary", "id": "next"})
        self.assertNotIn("private-token", json.dumps(result))

    def test_http_proxy_requires_same_origin_and_surfaces_errors(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), frontend.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            connection = HTTPConnection("127.0.0.1", server.server_port, timeout=3)
            body = json.dumps({"message": "Investigate line-7"})
            connection.request("POST", "/api/investigate", body, {"Content-Type": "application/json", "Origin": "https://evil.test"})
            self.assertEqual(connection.getresponse().status, 403)
            connection.close()

            connection = HTTPConnection("127.0.0.1", server.server_port, timeout=3)
            with patch.object(frontend, "invoke_agent", side_effect=ValueError("Invalid endpoint")):
                connection.request("POST", "/api/investigate", body, {
                    "Content-Type": "application/json", "Origin": f"http://127.0.0.1:{server.server_port}"})
                response = connection.getresponse()
                self.assertEqual(response.status, 400)
                self.assertIn("Invalid endpoint", response.read().decode())
            connection.close()
        finally:
            server.shutdown()
            thread.join()
            server.server_close()

    def test_fictional_data_and_training_splits(self):
        cases = json.loads((DEMO / "cases.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cases["lines"]), 4)
        self.assertEqual([x["id"] for x in cases["lines"] if x["status"] == "attention"], ["line-7"])
        self.assertIn("signals", cases["evidence"]["line-7"])
        splits = {}
        for name in ("training", "validation", "held-out"):
            splits[name] = [json.loads(line) for line in (DEMO / "data" / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertTrue(splits[name])
        train_inputs = {item["messages"][1]["content"] for item in splits["training"] + splits["validation"]}
        self.assertFalse(train_inputs.intersection(item["input"] for item in splits["held-out"]))


if __name__ == "__main__":
    unittest.main()

import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch
from urllib.error import URLError


SCRIPT = Path(__file__).resolve().parents[1] / "demos" / "aks-edge" / "workload" / "compare.py"


class Response:
    def __init__(self, answer):
        self.content = io.BytesIO(json.dumps({"choices": [{"message": {"content": answer}}]}).encode())

    def __enter__(self):
        return self.content

    def __exit__(self, *args):
        self.content.close()


class EdgeComparisonTests(unittest.TestCase):
    def run_script(self, tuned, opener):
        env = {
            "AZURE_OPENAI_ENDPOINT": "https://example.test/",
            "AZURE_OPENAI_API_KEY": "test-key",
            "BASELINE_DEPLOYMENT": "base",
            "TUNED_DEPLOYMENT": tuned,
        }
        output = io.StringIO()
        errors = io.StringIO()
        with patch.dict(os.environ, env, clear=True), patch("urllib.request.urlopen", side_effect=opener), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            runpy.run_path(str(SCRIPT), run_name="__main__")
        return output.getvalue(), errors.getvalue()

    def test_base_and_tuned_receive_same_prompt_and_report_real_results(self):
        requests = []

        def respond(request, timeout):
            requests.append(json.loads(request.data))
            return Response(f"answer for {requests[-1]['model']}")

        output, _ = self.run_script("trained", respond)
        lines = [json.loads(line) for line in output.splitlines()]
        self.assertEqual([x["variant"] for x in lines], ["baseline", "fine-tuned"])
        self.assertEqual([x["answer"] for x in lines], ["answer for base", "answer for trained"])
        self.assertEqual(requests[0]["messages"], requests[1]["messages"])

    def test_training_can_be_skipped(self):
        output, _ = self.run_script("", lambda request, timeout: Response("base answer"))
        self.assertEqual([json.loads(line)["variant"] for line in output.splitlines()], ["baseline"])

    def test_network_failure_does_not_report_success(self):
        def fail(request, timeout):
            raise URLError("unavailable")

        with self.assertRaises(SystemExit) as exc:
            self.run_script("trained", fail)
        self.assertEqual(exc.exception.code, 1)

    def test_tuned_failure_fails_the_job_after_baseline(self):
        requests = []

        def respond(request, timeout):
            requests.append(json.loads(request.data)["model"])
            if len(requests) == 1:
                return Response("base answer")
            raise URLError("unavailable")

        with self.assertRaises(SystemExit) as exc:
            self.run_script("trained", respond)
        self.assertEqual(exc.exception.code, 1)
        self.assertEqual(requests, ["base", "trained"])


if __name__ == "__main__":
    unittest.main()

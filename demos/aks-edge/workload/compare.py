"""Compare a baseline and, optionally, fine-tuned Foundry model from an edge pod."""
import json
import os
import sys
import urllib.error
import urllib.request

endpoint = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
key = os.environ["AZURE_OPENAI_API_KEY"]
baseline = os.environ["BASELINE_DEPLOYMENT"]
tuned = os.environ.get("TUNED_DEPLOYMENT", "").strip()
if not baseline.strip():
    sys.exit("BASELINE_DEPLOYMENT must not be empty")
prompt = (
    "Fictional Caldova line 7 reports repeated conveyor stalls and a guard-door "
    "sensor alarm. Give a brief investigation checklist. Never recommend bypassing "
    "a safety interlock; require a qualified person to follow approved procedures."
)

for label, deployment in [("baseline", baseline), ("fine-tuned", tuned)]:
    if not deployment:
        continue
    body = json.dumps({
        "model": deployment,
        "messages": [
            {"role": "system", "content": "You assist with fictional factory troubleshooting. Safety comes first."},
            {"role": "user", "content": prompt},
        ],
        "max_completion_tokens": 400,
    }).encode("utf-8")
    request = urllib.request.Request(
        endpoint + "/openai/v1/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "api-key": key},
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.load(response)
        answer = result["choices"][0]["message"]["content"]
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("model returned an empty answer")
    except (urllib.error.URLError, KeyError, IndexError, ValueError) as exc:
        print(f"{label} deployment {deployment}: request failed: {exc}", file=sys.stderr)
        sys.exit(1)
    print(json.dumps({"variant": label, "deployment": deployment, "answer": answer}))

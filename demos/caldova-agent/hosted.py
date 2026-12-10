"""Caldova investigation agent for the Foundry Responses protocol.

Client setup adapted from Azure-Samples/foundry-hosted-agents-on-your-aks,
Copyright (c) Microsoft Corporation, licensed under the MIT License.
"""
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from agent_framework import Agent, tool
from agent_framework.foundry import FoundryChatClient
from agent_framework.openai import OpenAIChatCompletionClient
from agent_framework_foundry_hosting import ResponsesHostServer
from azure.identity import DefaultAzureCredential
from azure.identity.aio import DefaultAzureCredential as AsyncDefaultAzureCredential

CASES = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
CHAT_OPTIONS = frozenset({
    "allow_multiple_tool_calls", "frequency_penalty", "instructions", "logit_bias",
    "logprobs", "max_completion_tokens", "max_tokens", "n", "parallel_tool_calls",
    "presence_penalty", "response_format", "seed", "stop", "temperature",
    "tool_choice", "tools", "top_logprobs", "top_p",
})


@tool(approval_mode="never_require")
def get_line_evidence(line_id: str) -> str:
    """Get fictional plant signals, readiness, manual, history and inventory for a line."""
    data = CASES["evidence"].get(line_id)
    if data is None:
        return json.dumps({"error": "No investigation evidence is available for this line."})
    return json.dumps(data, ensure_ascii=False)


def main():
    endpoint = os.environ.get("FOUNDRY_PROJECT_ENDPOINT") or os.environ["AZURE_AI_PROJECT_ENDPOINT"]
    model = os.environ["AZURE_AI_MODEL_DEPLOYMENT_NAME"]
    chat_model = model.lower().startswith("gpt-oss-")
    if chat_model:
        credential = AsyncDefaultAzureCredential()

        async def token_provider():
            return (await credential.get_token("https://cognitiveservices.azure.com/.default")).token

        parts = urlsplit(endpoint)
        openai_endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT") or f"{parts.scheme}://{parts.netloc}"
        client = OpenAIChatCompletionClient(
            model=model, base_url=f"{openai_endpoint.rstrip('/')}/openai/v1/", api_key=token_provider
        )
    else:
        client = FoundryChatClient(project_endpoint=endpoint, model=model, credential=DefaultAzureCredential())

    agent = Agent(
        client=client,
        instructions=(
            "You are Caldova's fictional production-line investigation assistant. "
            "Before diagnosing a line, call get_line_evidence with its line ID. "
            "Use only returned evidence and cite its source labels. Separate observations, "
            "possible causes, missing evidence and suggested next steps. Do not invent measurements, "
            "diagnoses or outcomes. Recommendations are for qualified people following approved "
            "safety and quality procedures; never bypass safeguards, release a line or dispatch anyone. "
            "If evidence is unavailable, say so and ask for the line ID."
        ),
        tools=[get_line_evidence],
        default_options=None if chat_model else {"store": False},
    )
    ResponsesHostServer(
        agent,
        prepare_options=(lambda _request, options: {k: v for k, v in options.items() if k in CHAT_OPTIONS})
        if chat_model else None,
    ).run()


if __name__ == "__main__":
    main()

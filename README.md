# Focused demo: Foundry hosted agents on customer-managed AKS

This demo focuses on one Ignite capability: **Foundry's hosted-agent runtime running on an AKS cluster you operate**. Foundry manages the agent; AKS hosts its isolated agent-session workloads. This is different from deploying an ordinary app to AKS or connecting that app to a Foundry model.

The deployment profile creates only the AKS foundation and its required network. The presenter creates and configures Foundry, the model, and the hosted agent during the walkthrough. **No GPU VMs are used.**

**Start here:** follow the [infrastructure-only setup](docs/hosted-agent-demo/infrastructure.md), then the [step-by-step Foundry portal walkthrough](docs/hosted-agent-demo/portal-walkthrough.md). Run commands from `demos/foundry-byo-aks`; running `azd up` from the repository root starts a different, extended lab.

The [demo overview](docs/hosted-agent-demo/README.md) explains what this reproduces and what GPU capacity would be needed for the Ignite model-serving, fine-tuning, and plant-local vision moments. The current attendee flow uses the official hosted-agent sample; adapting the existing Caldova FastAPI/MCP app into that supported agent protocol is a separate development step, not part of the infrastructure deployment.

## Optional: extended Ignite BRK420 lab

The rest of this repository also contains a broader reproduction of the session using a separate CPU FastAPI demo, mock MCP servers, Foundry resources, and optional AI Manager, Flex, Agent Sandbox, and Agent Grid exercises. It is **not** the focused BYO-AKS demo above: its root `azure.yaml` and `azd up` deploy additional resources and the FastAPI app; they do not configure a Foundry hosted agent on your AKS cluster.

Use the extended lab only if you intentionally want that separate experience:

| Track | Start here | What you will learn |
|---|---|---|
| **Portal experience** | [Extended portal modules 01–08](docs/portal/README.md) | Portal/browser steps, visual checkpoints and required terminal steps together in each module. |
| **Code experience** | [Extended code modules 01–08](docs/code/README.md) | PowerShell/Bash, Bicep and Kubernetes workflows, with their own prerequisites, checkpoints and cleanup. |

In the extended lab, the portal and code folders describe the **same separate deployment**; do not deploy both. Its base is a plain FastAPI app on AKS. Foundry serverless chat is remote model inference; optional AI Manager is AKS model serving and needs its own GPU capacity. Neither is the Foundry hosted-agent runtime.

Preview steps in the extended lab are optional and access-dependent; they are not prerequisites for the focused demo. The [portal source register](docs/portal/README.md#source-register) lists references for that extended experience.

## Extended-lab architecture (not the focused demo)

```mermaid
flowchart LR
    U["Browser: Caldova UI"] --> A["aks-agents: Kata agent"]
    subgraph Cloud["vnet-cloud 10.10.0.0/16"]
        A --> M["Same-cluster mock MCP servers"]
        A --> I["aks-inference: Ollama CPU<br/>private load balancer :11434"]
        P["aks-plant: no CNI at baseline"]
    end
    subgraph Plant["vnet-plant2 10.20.0.0/16"]
        E["vm-plant2-edge"]
    end
    P -. "peering + module 04 networking/bootstrap" .-> E
    A -. "configured telemetry: verify receipt" .-> T["Application Insights / Log Analytics"]
    F["Foundry account + project"] -. "monitoring connection" .-> T
    A -. "module 02 optional HTTPS chat" .-> S["Foundry serverless model"]
    A -. "module 02 endpoint change" .-> G["Optional AI Manager GPU model"]
```

The edge VM is not attached until module 04; the baseline uses the legacy Kata RuntimeClass, not the Kata v2 runtime required by the current Agent Sandbox guide. Each track explains these boundaries before its optional exercises.

## Extended Ignite session → lab map

| Session (approx.) | Topic | Portal | Code |
|---|---|---|---|
| 00:00–06:30 | AKS foundation, access and baseline preparation | [01](docs/portal/01-prerequisites.md) | [01](docs/code/01-prerequisites.md) |
| 06:30–09:00 | AI Manager: open-weight models on AKS | [02](docs/portal/02-aks-ai-manager.md) | [02](docs/code/02-aks-ai-manager.md) |
| 09:00–12:30 | Caldova production-line app and CPU baseline | [01](docs/portal/01-prerequisites.md#5-establish-the-browser-baseline) | [01](docs/code/01-prerequisites.md#checkpoint-and-recovery) |
| 12:30–15:00 | Foundry hosted agents on AKS | [Focused walkthrough](docs/hosted-agent-demo/portal-walkthrough.md) | [Focused setup](docs/hosted-agent-demo/infrastructure.md) |
| 15:00–19:00 | Multi-plant compute with Flex nodes | [04](docs/portal/04-flex-nodes.md) | [04](docs/code/04-flex-nodes.md) |
| 20:00–24:00 | Kata / Agent Sandbox | [05](docs/portal/05-pod-sandboxing-agent-sandbox.md) | [05](docs/code/05-pod-sandboxing-agent-sandbox.md) |
| 24:00–30:00 | Agent Grid and governed egress | [06](docs/portal/06-agent-grid.md) | [06](docs/code/06-agent-grid.md) |
| 30:00+ | Evidence and cost, followed by cleanup | [07](docs/portal/07-observability-cost.md) / [08](docs/portal/08-cleanup.md) | [07](docs/code/07-observability-cost.md) / [08](docs/code/08-cleanup.md) |

## Extended lab quick start (not the focused BYO-AKS demo)

> These commands deploy the separate extended lab, including the FastAPI app, mock MCP servers, CPU Ollama inference, and Foundry account/project resources. They do **not** deploy a Foundry hosted agent to AKS. For the requested demo, use the focused setup at the top of this page instead.

```powershell
# See docs/code/01-prerequisites.md or docs/portal/01-prerequisites.md first.
azd auth login            # or: azd config set auth.useAzCliAuth true
azd env new ignite-aks
azd env set AZURE_LOCATION swedencentral
azd up                    # ~25 min: infra + images + Ollama + agent (postprovision hook)
azd env get-value AGENT_URL
```

After the `pull-models` job completes, open `AGENT_URL`, pick **line-7** and run **Guided** first, then **Autonomous** troubleshooting. The agent:
1. reads live signals and alarms via the **plant-signals** MCP server,
2. searches the equipment manual and maintenance history via the **maintenance** MCP server,
3. proposes a root cause, a restart procedure and a work order draft.

**Guided** runs a fixed tool plan; **Autonomous** lets the model choose the MCP tools via function calling. **Inspect** sends a camera frame to a vision model.

Models: `qwen2.5:1.5b` (chat) and `moondream` (vision) on CPU with Ollama, so no GPU quota is needed for the base. Duration varies; record your baseline. The 1.5B model is weak at multi-step tool calling in **Autonomous** mode and may time out. Module 02 can compare Foundry serverless chat or a GPU model after endpoint, authentication and rollout changes; vision stays on CPU.

**Checkpoint:** Guided returns analysis and tool timings; an assigned IP or `/healthz` alone does not prove model readiness. The demo is unauthenticated HTTP with fictional data, not a production endpoint. If governance-managed NSGs block the URL, do not bypass them: module 01 in either track includes the approved-access procedure.

## Repo layout

| Path | Content |
|---|---|
| `infra/` | Extended-lab Bicep: network, 3× AKS, edge VM, Foundry account/project, ACR, monitoring, roles |
| `src/agent` | Extended-lab FastAPI app and UI (OpenAI-compatible model client, MCP client, OpenTelemetry); not a Foundry hosted agent |
| `src/mcp-*` | Mock MCP servers (Streamable HTTP) with Caldova line data and manuals |
| `k8s/` | Extended-lab Ollama, FastAPI agent (Kata runtime), MCP servers, network policy |
| `demos/foundry-byo-aks/` | Focused infrastructure-only profile for the Foundry BYO-AKS demo |
| `scripts/` | Extended-lab deployment hooks and Flex helper |
| `docs/code/` | Complete code experience: modules 01–08 |
| `docs/portal/` | Complete portal experience: modules 01–08, including necessary terminal steps |

## Disclaimer

The focused Foundry BYO-AKS experience is a **preview** and can change. Check current access, region, cluster, cost, and feature requirements before deploying. The extended Ignite lab is a separate set of exercises. Caldova is fictional. Do not change governance controls to make a demo work.

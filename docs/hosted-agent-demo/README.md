# Demo 2: Foundry hosted agent on your AKS

[Lab home](../../README.md) | [Infrastructure-only setup](infrastructure.md) | [Portal walkthrough](portal-walkthrough.md)

This is the focused, portal-led demo for **Foundry's hosted-agent runtime on a customer-managed AKS cluster**. Foundry remains the agent management and invocation service; the hosted agent's isolated session workloads run on the AKS cluster you operate.

The attendee creates and configures the Foundry resource, model, and agent during the demo. Preparation creates the resource group, network, AKS cluster, private session snapshot storage, a container registry, and the two supporting identities and their role assignments. It does **not** create a Foundry resource or project, model deployment, MCP server, agent, or agent pod. After creating the project, the attendee connects the prepared registry and configures its build and image-pull permissions.

## What maps to Ignite

| Ignite moment | This demo |
|---|---|
| Attach AKS as Foundry agent hosting | **Core demo.** Attendee selects **Connected AKS cluster (preview)** in the Foundry resource setup, then verifies the hosting connection. |
| Deploy and invoke a Foundry hosted agent | **Core demo.** Use the official BYO-AKS hosted-agent sample and deploy its container image to the connected Foundry project. |
| Inspect an isolated session workload on AKS | **Core demo.** Inspect the Foundry-managed runtime namespace and workload without changing them. |
| Caldova line troubleshooting | Continue with the [Caldova investigation](caldova.md): a local dashboard invokes a hosted agent with a fictional, read-only evidence tool. The retained FastAPI/MCP application is not deployed by this profile. |
| AKS AI Manager models, model tuning on AKS, and GPU metrics | **Backlog.** These need suitable GPU capacity. The Caldova guide offers separate, optional Foundry Managed Training, not training on AKS. |
| Vision model running at a plant | **Not included as shown.** No plant GPU is provisioned. If policy and model support permit, an attendee can test a Foundry-hosted vision model instead; that is not local inference. |
| Agent Grid traffic controls | Optional follow-on, only with its separate preview access and cluster requirements. |

The option was visible in the tenant checked for this demo. That does not confirm that a particular cluster passes validation, that the selected region is enabled, or that deployment and invocation will succeed.

## GPU-free plan

The AKS hosted-agent runtime does not need GPU VMs. Its sandbox pool uses CPU nodes and Kata isolation. For model calls, choose an approved Foundry Standard/serverless deployment and check its model, region, quota, and cost independently. The public BYO-AKS quickstart currently uses a Foundry model deployment; do not select Foundry managed compute or AKS AI Manager when the goal is to avoid GPU capacity.

Without GPU capacity, do not claim to reproduce the Ignite model-serving, fine-tuning, GPU-observability, or plant-local vision portions. Keep those as clearly marked optional moments rather than silently substituting CPU Ollama or a remote model.

## Demo flow

1. A facilitator prepares the cluster, snapshot resources and container registry by following [Infrastructure-only setup](infrastructure.md).
2. The attendee follows the [Portal walkthrough](portal-walkthrough.md) to create the Foundry resource with connected AKS hosting and select the prepared identities and storage.
3. The attendee creates a project and model deployment, then deploys a container-based hosted-agent sample through Foundry's supported BYO-AKS workflow. The portal creates and configures Foundry resources; the official sample uses `azd` for the agent image deployment and invocation.
4. The attendee invokes the agent, then reads the matching Foundry-managed workload and logs in AKS. No manual Kubernetes deployment of the agent is performed.
5. Continue with the [Caldova investigation and optional training](caldova.md): deploy the customized agent, open the local dashboard, and optionally compare a base and fine-tuned model.

## Optional security extensions

The sandbox pool provides the Kata isolation needed for the hosted-agent demo. [Agent Sandbox](https://learn.microsoft.com/azure/aks/agent-sandbox-cluster-extension) and [Agent Grid](https://learn.microsoft.com/azure/agent-grid/configure-agent-grid) are separate capabilities with their own preview access, cluster and networking requirements. They are not installed by this profile and must not be presented as active without separate setup and verification.

## Official references

- [Quickstart: deploy a hosted agent to AKS](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [BYO-AKS prerequisites and AKS requirements](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [BYO-AKS feature availability and limitations](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Manually prepare the BYO-AKS supporting resources](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Foundry hosted agent on your own AKS](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Official sample repository](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)

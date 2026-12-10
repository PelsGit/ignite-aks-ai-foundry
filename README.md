# Ignite demos: AKS at the edge and Foundry agents

Choose either demo. Each has its own infrastructure, prerequisites, walkthrough and cleanup; **neither depends on the other**. Both use CPU-only infrastructure.

| Demo | What you will see | Start |
|---|---|---|
| **1. AKS at the edge** | Join a simulated plant VM to AKS using Flex nodes and run a workload there. Optionally compare answers from a base and a Foundry fine-tuned model, called remotely from the edge. | [Edge demo](docs/edge-demo/README.md) |
| **2. Foundry hosted agents on AKS** | Create a Foundry resource connected to AKS, deploy a hosted agent, then investigate a fictional plant incident through a local dashboard. | [Hosted-agent demo](docs/hosted-agent-demo/README.md) |

Infrastructure setup prepares each demo's AKS foundation and required components, including private snapshot storage, identities and a container registry for the hosted-agent demo. Attendees configure Foundry, models and agents themselves. The edge VM is private; an existing approved Azure Bastion connection is needed. The hosted-agent cluster previously created for this demo can be reused.

**Optional training:** Foundry Managed Training does not require GPU VMs in your subscription, but training and inference occur on Foundry-managed infrastructure, not on AKS or the plant. Both demos include optional training exercises. The edge comparison prints actual base and fine-tuned results when both are configured. Model and region availability, permissions, quota and charges apply.

**Backlog:** AKS AI Manager model serving, training on AKS and plant-local GPU vision are not active demos. Revisit them when suitable GPU capacity is available. The retained legacy FastAPI/MCP source is reference code, not a deployment profile or a Foundry hosted agent.

Both demos use preview features. Review the current product requirements and expected costs before provisioning, use fictional data, and clean up only resources you own.

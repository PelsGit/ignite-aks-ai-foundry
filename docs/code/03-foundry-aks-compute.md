# 03 - Foundry project and the hosting boundary

**Session ref:** 12:20-14:30, Foundry with AKS compute and hosted agents.

> **To run Foundry's hosted-agent runtime on your AKS cluster:** use the separate [focused BYO-AKS demo](../hosted-agent-demo/README.md). It has a dedicated [infrastructure-only setup](../hosted-agent-demo/infrastructure.md) and [step-by-step portal walkthrough](../hosted-agent-demo/portal-walkthrough.md).

[Previous: model layer](02-aks-ai-manager.md) | [Code experience](README.md) | [Next: plant compute](04-flex-nodes.md)

This module explains the resources from the broader lab. Its FastAPI application is deployed directly to AKS; connecting to a Foundry model does not turn it into a Foundry hosted agent. The focused demo uses the supported Foundry hosted-agent workflow and leaves Foundry resource, model, and agent creation to the attendee.

The existing broad-lab Bicep creates a Foundry account and project, but it does not connect the account to AKS hosting or create a Foundry hosted agent. Do not treat its `caldova-agent` Deployment as that feature.

**Checkpoint:** identify which app belongs to the broader AKS lab and which workload is created and managed by Foundry in the separate demo. Continue to [module 04](04-flex-nodes.md) for optional plant-edge compute.

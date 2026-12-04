# 03 - Foundry project and the hosting boundary

[Previous: models](02-aks-ai-manager.md) | [Portal experience](README.md) | [Next: plant compute](04-flex-nodes.md)

> **To run Foundry's hosted-agent runtime on your AKS cluster:** use the separate [focused BYO-AKS demo](../hosted-agent-demo/README.md), with an [infrastructure-only setup](../hosted-agent-demo/infrastructure.md) and [step-by-step portal walkthrough](../hosted-agent-demo/portal-walkthrough.md).

This module explains the broader lab's existing resources. That lab's FastAPI app is deployed directly to AKS; using a Foundry model does not make it a Foundry hosted agent. The focused demo uses Foundry's hosted-agent workflow and leaves Foundry resource, model, and agent creation to the attendee.

The screenshot provided for the focused demo shows **Connected AKS cluster (preview)** as an available Foundry hosting choice. For the complete portal steps, including cluster selection, session snapshot storage, and the hosting identity, follow the linked walkthrough.

**Checkpoint:** distinguish the existing Caldova application from the Foundry-managed hosted-agent workload, and verify actual pod placement before claiming the BYO-AKS feature ran.

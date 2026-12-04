# Choose a lab experience

[Lab home](../README.md)

For the focused **Foundry hosted-agent runtime on customer-managed AKS** demo, use the [hosted-agent guide](hosted-agent-demo/README.md). It provisions only the AKS foundation and leaves Foundry and agent setup to the attendee.

The Portal and Code folders below describe the **extended Ignite lab**, a separate FastAPI/MCP application and optional exercises. Their setup provisions additional resources; it does not deploy a Foundry hosted agent to AKS. Do not use those tracks when following the focused demo.

| Experience | Start | How it works |
|---|---|---|
| **Extended Portal lab** | [Portal experience](portal/README.md) | Azure/Foundry portal and browser steps first, for the separate full-lab deployment. |
| **Extended Code lab** | [Code experience](code/README.md) | PowerShell/Bash, Bicep and Kubernetes steps for the separate full-lab deployment. |

The Portal and Code folders are alternative instructions for the **same extended-lab resources**, not two deployments.

| Module | Portal experience | Code experience |
|---|---|---|
| 01 - Access, setup and CPU baseline | [Portal 01](portal/01-prerequisites.md) | [Code 01](code/01-prerequisites.md) |
| 02 - CPU, Foundry serverless or AI Manager | [Portal 02](portal/02-aks-ai-manager.md) | [Code 02](code/02-aks-ai-manager.md) |
| 03 - Foundry project and hosting boundary | [Portal 03](portal/03-foundry-aks-compute.md) | [Code 03](code/03-foundry-aks-compute.md) |
| 04 - Flex nodes and plant compute | [Portal 04](portal/04-flex-nodes.md) | [Code 04](code/04-flex-nodes.md) |
| 05 - Kata isolation and Agent Sandbox | [Portal 05](portal/05-pod-sandboxing-agent-sandbox.md) | [Code 05](code/05-pod-sandboxing-agent-sandbox.md) |
| 06 - Agent Grid | [Portal 06](portal/06-agent-grid.md) | [Code 06](code/06-agent-grid.md) |
| 07 - Observability and cost | [Portal 07](portal/07-observability-cost.md) | [Code 07](code/07-observability-cost.md) |
| 08 - Cleanup | [Portal 08](portal/08-cleanup.md) | [Code 08](code/08-cleanup.md) |

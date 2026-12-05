# Demo 1: AKS at the edge

[Demo home](../../README.md) | [Attendee walkthrough](walkthrough.md) | [Optional training](training.md)

An AKS Flex node is a machine you operate that joins an AKS cluster. This demo uses a **private Azure VM to simulate a plant server**. An attendee connects it using Flex nodes, then proves a workload runs there. No GPU VM, Foundry resource or agent is created by the infrastructure deployment.

The optional model exercise calls a Foundry-hosted model from a job on the edge node. If the attendee fine-tunes a model, the job reports answers from both the base and fine-tuned deployments. Training and model inference run in Foundry, **not on the edge node**. Without model setup, the node-placement demo still works.

## Preparation

- Check [Flex node prerequisites](https://learn.microsoft.com/azure/aks/plan-flex-nodes-deployment), preview access, region, quota and cost. The profile creates one D2s v5 system node and one D4s v5 plant VM, plus disks and networking.
- Supply an existing **Azure Bastion** with native client/tunneling support and an approved network path to the plant VNet. This profile does not create or connect Bastion, and the VM has **no public IP**. Coordinate peering, routes, NSGs and Bastion permissions with the network owner.
- Have PowerShell 7, Azure CLI, azd, Bicep, WSL/Linux Bash, SSH and an SSH public key. Keep the corresponding private key local. Use a disposable resource group and obtain subscription-owner approval.

## Deploy only this demo's infrastructure

From PowerShell in this repository:

```powershell
Set-Location .\demos\aks-edge
azd env new aks-edge-demo --subscription "<approved-subscription-id>" --location "<approved-region>"
$publicKey = Get-Content -Raw -LiteralPath "<path-to-public-key>"
azd env set EDGE_SSH_PUBLIC_KEY $publicKey.Trim()
azd provision --preview
```

Confirm the preview contains the plant cluster, two VNets and peerings, a private VM and its managed identity, and no Foundry, model, GPU, registry or application. Then run `azd provision`. The managed cluster node can remain `NotReady` until the attendee installs networking in the [walkthrough](walkthrough.md).

## Cleanup

Remove the optional model deployment and training resources only after confirming ownership and recording the model results; they can be in a different resource group. Remove the Flex workload and detach the host using the [official removal instructions](https://learn.microsoft.com/azure/aks/manage-and-remove-flex-nodes) before deleting the cluster. Inspect the exact edge demo resource group and its dependencies, including Bastion peering, and delete it only if it contains solely disposable demo resources. Never delete the shared Bastion or the separate hosted-agent cluster as part of this demo. Delete local temporary credentials and tunnel configuration when no longer needed.

This profile and the Bastion route have not yet been deployed or verified end-to-end.

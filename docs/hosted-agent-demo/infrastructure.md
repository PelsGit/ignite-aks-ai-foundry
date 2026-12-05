# Prepare the AKS cluster

[Demo overview](README.md) | [Portal walkthrough](portal-walkthrough.md)

This preparation step creates **only the AKS foundation**: a resource group, virtual network/subnet, and a single AKS cluster with the system and isolated agent-sandbox node pools. It does not create Foundry, models, registries, agent code, or agent workloads. Those are attendee-led steps in the portal walkthrough.

## Before starting

- Confirm the subscription owner approves this preview and its costs.
- Check the current [BYO-AKS region and cluster requirements](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites). Choose an enabled region for both the new cluster and the later Foundry resource.
- Confirm quota and SKU availability for **CPU** nodes. The defaults are one `Standard_D4ds_v5` system node and one `Standard_D8as_v5` sandbox node; there are no GPU VMs.
- The signed-in identity needs permission to create a resource group, virtual network, AKS cluster, and required role assignments. Kubernetes access is separate from Azure resource access.
- Use a new disposable azd environment name, or reuse the existing hosted-agent cluster after confirming it meets the requirements. Never select the separate edge demo environment.
- Install Azure CLI, Azure Developer CLI, and Bicep; sign in using your organization's approved process.

The preview requirements can change. If the region, AKS version, VM sizes, or Kata node image are not accepted by the current preview, stop and use the latest official requirements rather than weakening them or editing the existing lab cluster.

## Deploy the cluster foundation

Open PowerShell in this repository, then enter the isolated demo folder:

```powershell
Set-Location .\demos\foundry-byo-aks
```

Create a new azd environment with the approved subscription and region. Replace the sample values:

```powershell
azd env new foundry-byoaks-demo --subscription "<subscription-id>" --location "<approved-region>"
```

Review the planned Azure deployment before applying it:

```powershell
azd provision --preview
```

The preview should contain one resource group, one virtual network, and one AKS cluster. The cluster has a system pool and a dedicated Kata sandbox pool. If it lists Foundry, a model, ACR, an app, a database, or other unexpected resources, stop and review the selected folder and azd environment.

Apply the infrastructure:

```powershell
azd provision
```

Record the cluster resource ID and name from the deployment outputs:

```powershell
azd env get-value AKS_HOSTED_AGENTS_ID
azd env get-value AKS_HOSTED_AGENTS_NAME
azd env get-value AZURE_RESOURCE_GROUP
azd env get-value AZURE_LOCATION
```

`azd up` is not needed: this profile has no application deployment hook.

## Check cluster readiness

Use the Azure portal to open the resource group, then open the AKS resource and confirm the cluster reports **Succeeded**. Under **Node pools**, verify:

| Pool | Expected configuration |
|---|---|
| `system` | System mode; one CPU node. |
| `sandbox` | User mode; one Azure Linux Kata node; label `agents.ai.azure.com/sandbox-node=true`. |

Confirm the current official requirements for the Kubernetes version and Kata node image before connecting Foundry. The preview currently specifies AKS Standard, Azure CNI Overlay or Pod Subnet, network policy, managed cluster identity, OIDC issuer, Workload Identity, and an eligible Kata image. `azd provision` success alone is not proof that Foundry will accept the cluster.

Do not install the Foundry Kubernetes extension or deploy an agent by hand. Foundry manages those components after the attendee configures the connected cluster.

## Costs and cleanup

The AKS nodes, disks, networking, and any monitoring enabled by the attendee are billable even while the demo is idle. No GPU compute is included. Foundry model usage and hosted-agent charges are separate; check current preview billing terms and model prices before the demo.

After the demo, remove the disposable environment through the organization's approved process. First delete attendee-created Foundry resources and check that no retained resources depend on the cluster. Then inspect the exact resource group and delete it only if it contains only this disposable demo.

# Prepare the AKS cluster

[Demo overview](README.md) | [Portal walkthrough](portal-walkthrough.md)

This preparation creates the AKS foundation, a Basic Azure Container Registry (ACR), and the required snapshot resources: a dedicated private storage account, two managed identities and their role assignments. It does not create Foundry, projects, models, agent code, or agent workloads. Those are attendee-led steps in the portal walkthrough. Registry build permissions, the project connection and the project's image-pull permissions are configured there after the presenter and project identities are known.

## Before starting

- Confirm the subscription owner approves this preview and its costs.
- Check the current [BYO-AKS region and cluster requirements](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites). Choose an enabled region for both the new cluster and the later Foundry resource.
- Confirm quota and SKU availability for **CPU** nodes. The defaults are one `Standard_D4ds_v5` system node and one `Standard_D8as_v5` sandbox node; there are no GPU VMs.
- The signed-in identity needs permission to create the resources and assign roles at the AKS, storage account, and workload identity scopes. Microsoft lists subscription **Owner**, or **Contributor** plus **Role Based Access Control Administrator**, for the supporting resources. Kubernetes access is separate from Azure resource access.
- The profile creates a dedicated private endpoint subnet (`10.40.16.0/24`), a Blob private endpoint and a new `privatelink.blob.core.windows.net` DNS zone linked to the demo VNet. Confirm these are approved and do not conflict with existing address ranges, private DNS links, centralized DNS, or other storage dependencies. A linked private DNS zone can affect resolution of other storage accounts from the VNet. Use an organization-approved design instead if required; do not enable public access to bypass a guardrail.
- The profile manages the AKS subnet NSG with no custom security rules. Review the preview before reprovisioning: out-of-band NSG rules or subnet changes may be overwritten. Ensure the sandbox subnet can resolve the storage account to the private endpoint and reach it on TCP 443.
- The Basic registry uses an authenticated public endpoint with admin credentials and anonymous pulls disabled, and registry-level RBAC permissions. Confirm this network design is approved before provisioning. It supports the sample's remote image builds from Cloud Shell; it is not a private-endpoint registry. If policy requires a private registry endpoint, stop and have the network administrator adapt the design and prepare a connected build host rather than bypassing that policy.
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

The preview should contain the resource group, VNet and subnet NSG, one AKS cluster, one Basic ACR, two identities, their role assignments, a storage account, a Blob private endpoint and its private DNS zone and link. The cluster has a system pool and a dedicated Kata sandbox pool. If it lists Foundry, a model, an app, a database, or other unexpected resources, stop and review the selected folder and azd environment. For an existing environment, inspect **all modifications**, especially AKS and subnet/NSG changes, before applying; do not assume they are harmless. Older deployments without ACR can add it by previewing and provisioning this updated profile; do not create a second registry in the sample folder.

Apply the infrastructure:

```powershell
azd provision
```

Record the cluster resource ID and name from the deployment outputs:

```powershell
azd env get-value AKS_HOSTED_AGENTS_ID
azd env get-value AKS_HOSTED_AGENTS_NAME
azd env get-value AZURE_CONTAINER_REGISTRY_NAME
azd env get-value AZURE_CONTAINER_REGISTRY_RESOURCE_ID
azd env get-value AZURE_CONTAINER_REGISTRY_ENDPOINT
azd env get-value AZURE_RESOURCE_GROUP
azd env get-value AZURE_LOCATION
azd env get-value SNAPSHOT_STORAGE_ACCOUNT_NAME
azd env get-value SNAPSHOT_STORAGE_ACCOUNT_ID
azd env get-value HOSTING_IDENTITY_NAME
azd env get-value HOSTING_IDENTITY_ID
azd env get-value SNAPSHOT_WORKLOAD_IDENTITY_NAME
azd env get-value SNAPSHOT_WORKLOAD_IDENTITY_ID
```

Give the attendee the registry name, resource ID, endpoint and resource group along with the cluster and snapshot outputs. The official sample uses a **separate** azd environment; it does not automatically inherit this infrastructure environment's registry settings. Part 3 of the portal walkthrough sets them explicitly in that sample environment. The registry exists before Foundry, so no project connection or project identity role assignment is created by this profile.

`azd up` is not needed: this profile has no application deployment hook.

For an existing cluster updated with a separate ARM deployment, `azd env get-value` does not automatically receive that deployment's outputs. Retrieve the names and IDs from that deployment's outputs in Azure portal, or use the following command with its exact deployment name and resource group:

```powershell
az deployment group show --resource-group "<resource-group>" --name "<deployment-name>" --query "properties.outputs" --output json
```

## Check cluster readiness

Use the Azure portal to open the resource group, then open the AKS resource and confirm the cluster reports **Succeeded**. Under **Node pools**, verify:

| Pool | Expected configuration |
|---|---|
| `system` | System mode; one CPU node. |
| `sandbox` | User mode; one Azure Linux Kata node; label `agents.ai.azure.com/sandbox-node=true`. |

Confirm the current official requirements for the Kubernetes version and Kata node image before connecting Foundry. The preview currently specifies AKS Standard, Azure CNI Overlay or Pod Subnet, network policy, managed cluster identity, OIDC issuer, Workload Identity, and an eligible Kata image. `azd provision` success alone is not proof that Foundry will accept the cluster.

Check that the storage account is StorageV2/Hot, HTTPS-only with TLS 1.2+, shared-key and anonymous access disabled, hierarchical namespace disabled, and public network access disabled. Confirm the Blob private endpoint is approved, the DNS zone has the account's private IP, and the VNet link is complete. From the sandbox network, verify the normal `<account>.blob.core.windows.net` name resolves to that private IP and TCP 443 is reachable. Configuration alone does not prove connectivity.

Verify the hosting identity has **Reader** and **Kubernetes Extension Contributor** on the cluster and **Managed Identity Federated Identity Credential Contributor** on the workload identity. Verify the workload identity has **Storage Blob Data Contributor** on the account; allow time for role propagation. See the [current prerequisites](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites).

Use the prepared registry name and resource group to check its configuration:

```powershell
az acr show --name "<registry-name>" --resource-group "<infrastructure-resource-group>" --query "{state:provisioningState,server:loginServer,sku:sku.name,adminEnabled:adminUserEnabled,anonymousPull:anonymousPullEnabled,permissionMode:roleAssignmentMode,publicNetworkAccess:publicNetworkAccess}" --output json
```

Expect `Succeeded`, a nonempty login server, Basic SKU, admin and anonymous access disabled, `LegacyRegistryPermissions` (registry-level RBAC), and public network access `Enabled`. These are configuration checks, not proof of a successful image build or runtime pull. The portal walkthrough tests those after granting the presenter build access and the newly created project identity pull access.

Do not install the Foundry Kubernetes extension or deploy an agent by hand. Foundry manages those components after the attendee configures the connected cluster.

## Costs and cleanup

The AKS nodes, disks, private endpoint, DNS zone, storage, container registry and image builds, networking, and any monitoring enabled by the attendee may incur charges. No GPU compute is included. Foundry model usage and hosted-agent charges are separate; check current preview billing terms and model prices before the demo.

After the demo, remove the disposable environment through the organization's approved process. First delete attendee-created Foundry resources while AKS is still available for integration cleanup. Delete nested projects and model deployments before the Foundry account; managed-compute deployments have a separate inventory from standard model deployments and can also block account deletion. Check both inventories in the portal or with `az cognitiveservices account deployment list` and `az cognitiveservices account managed-compute-deployment list`, using the exact account and resource group. Check that no retained resources depend on the cluster. Then inspect the exact resource group and delete it only if it contains only this disposable demo, including registry images and snapshot data that can be discarded.

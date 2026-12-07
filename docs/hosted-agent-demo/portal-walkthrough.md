# Create Foundry hosting and run the demo

[Demo overview](README.md) | [Prepare the AKS cluster](infrastructure.md)

This walkthrough is for the person presenting the demo. The cluster is prepared in advance; **you** create and configure Foundry, model access, and the hosted agent. No Foundry resource, model deployment, or agent is pre-created by this repository.

Preview screens and available choices can differ by tenant and region. Stop if a step is missing or the cluster is rejected; do not switch to Foundry-managed hosting and call it BYO-AKS.

## Before opening the Foundry wizard

1. Confirm the AKS cluster is **Succeeded**, in the same subscription and region you will use for the Foundry resource, and passes the current [preview prerequisites](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites).
2. The Foundry setup needs permission to create supporting identities/storage and assign roles. The current guide lists **Owner**, or **Contributor** plus **Role Based Access Control Administrator**. If you don't have these permissions, ask a subscription administrator to prepare the identities and storage in step 3; see Microsoft's [manual preparation guide](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. If resources must be prepared in advance, create the supporting resources in Azure portal:
   - Search for **User assigned managed identities** > **Create**. Create a dedicated hosting identity and a separate workload/storage identity in the approved subscription and region.
   - Open the AKS cluster > **Access control (IAM)** > **Add role assignment**. Assign **Reader** and **Kubernetes Extension Contributor** to the hosting identity, scoped to this cluster.
   - Open the workload/storage identity > **Access control (IAM)** > **Add role assignment**. Assign **Managed Identity Federated Identity Credential Contributor** to the hosting identity, scoped to this identity.
   - Create a dedicated **StorageV2** account with Hot tier, HTTPS-only, TLS 1.2+, shared-key access disabled, anonymous blob access disabled, and hierarchical namespace disabled. Assign **Storage Blob Data Contributor** to the workload/storage identity at the storage account scope.
   - Record the three resource IDs (hosting identity, workload/storage identity, and storage account). Do not use personal identities or an existing production storage account.
4. Have the approved subscription, resource group, and region ready. The Foundry resource, AKS cluster, and snapshot storage account must be in the same subscription; Foundry and AKS must also be in the same region.

## Part 1: Create a Foundry resource connected to AKS

Keep the following values available before you start. The `azd env get-value` commands in [Prepare the AKS cluster](infrastructure.md) provide the cluster name, resource group, and location. The Foundry resource group can be different from the cluster's resource group.

| Value | What to use |
|---|---|
| Subscription and region | The approved subscription and region containing the prepared AKS cluster. |
| AKS cluster | The cluster name and resource group from the infrastructure deployment. |
| Foundry resource group and name | An approved demo resource group and a new descriptive resource name, for example `foundry-byoaks-demo-<unique-suffix>`. |
| Session snapshot storage | The dedicated storage account and separate workload/storage identity prepared above, or permission to create them in the wizard if offered. |
| Hosting management identity | The dedicated user-assigned identity with the roles listed above; this is **not** the workload/storage identity. |

### Open the creation wizard

1. Sign in to the [Azure portal](https://portal.azure.com). Use **Directory + subscription** in the top bar to switch to the tenant and subscription containing the cluster if necessary.
2. Select **Create a resource**, search for **Microsoft Foundry**, select the **Foundry** resource, and select **Create**. Alternatively, open Microsoft's [Foundry resource creation link](https://portal.azure.com/#create/Microsoft.CognitiveServicesAIFoundry).
3. Confirm that the page says **Create a Foundry resource**. The tab names and the position of preview controls can change; if a field is not where described, look for its label in the wizard. If the connected AKS option is unavailable, stop rather than choosing a different hosting mode.

### Basics tab

1. Select **Basics** and fill in the fields:

   | Field | Selection |
   |---|---|
   | **Subscription** | Select the same subscription as the AKS cluster. |
   | **Resource group** | Select the approved demo resource group, or select **Create new** and enter an approved name. |
   | **Region** | Select the same supported region as the AKS cluster. |
   | **Name** | Enter a new descriptive Foundry resource name; use a different suffix if the portal rejects the name. |
   | **Application Insights**, if shown | Select an approved existing resource or the offered new resource for agent tracing. If the field says **None** because you lack permission, select an approved existing resource or ask an administrator for permission. |
   | **Default project name** | Enter a descriptive name for the first project, or retain the suggested name if it is suitable. The wizard creates this project with the Foundry resource; record its name for Part 2. |

2. Read the **Content Review Policy** and the linked data-processing information. Select **Next** or the **Connections** tab.

### Connections tab: credential and service storage

Review the sections in order. The optional service storage choices below are separate from the **required session snapshot storage** in the AKS selector.

1. **Credential storage for connected tools > Key Vault:** For the basic demo, leave **Select Azure Key Vault** unset if your policy allows Foundry-managed credential storage. If your organization requires its own vault, select **Select Azure Key Vault**, choose the approved vault in the **Select Key Vault** pane, and select **Add**; the pane also offers **Create new**. Confirm the vault access and network requirements with your administrator. This vault stores connection credentials; it is not the encryption key selected on the **Encryption** tab. See [Key Vault connection guidance](https://learn.microsoft.com/azure/foundry/how-to/set-up-key-vault-connection).
2. **Agent service:** Leave the resource grid empty for the basic demo if policy permits. Foundry manages threads, messages, deployments, and files by default. If your organization requires its own resources, select **Select Resources** and configure the model deployment, Cosmos DB, Foundry IQ, and Storage Account in the **Select storage for Agent service** pane with your administrator; review the [bring-your-own-resources requirements](https://learn.microsoft.com/azure/ai-foundry/agents/how-to/use-your-own-resources). These are not the AKS snapshot storage settings.
3. **Speech and Language service > Storage Account:** Leave **Select Storage Account** unset for this demo if policy permits. Select an approved account only if those services and your organization's storage policy require it; it is not the AKS snapshot storage account selector.

### Connections tab: select the cluster and snapshot resources

1. Still on **Connections**, scroll to **Agent hosting (Preview)** and select **Connected AKS cluster (preview)**, not **Foundry managed**. If the preview control appears on another tab in your tenant, use that control instead.
2. Next to **AKS Cluster**, open the cluster selector. In the **Connect AKS cluster** pane, select the prepared cluster from the **AKS Cluster** dropdown. Check both the cluster name and its resource group.
3. Wait for the cluster check. Continue only if it reports **Meets cluster configuration requirements**. If the cluster is absent or rejected, stop and check the tenant, subscription, region, cluster state, node-pool labels, version, and [preview prerequisites](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites).
4. In the same pane, select the dedicated account under **Session snapshot storage**, and select the separate workload identity under **Storage managed identity**. If you have the required permissions and the wizard offers **Create new**, you may create these resources there instead; verify the storage settings and role assignment against the prerequisites before continuing.
5. Select **Select** at the bottom of the pane to apply the choices. If you need to correct them, use **Change selection** next to **AKS Cluster**. The warning about a user-assigned identity is addressed on the **Identity** tab below.
6. Session snapshot storage is not a model deployment or agent code. Continue to **Inbound Networking**.

### Networking tabs

1. On **Inbound Networking**, **Inbound Access** offers **All networks**, **Selected networks**, and **Disabled**. Select the configuration approved for this demo and your organization's policy. With **Disabled**, access requires private endpoint connections. Confirm the presenter and required services can reach the resource; do not enable public access merely to bypass a policy or validation failure.
2. Select **Next** and review **Outbound Networking**. The **Network isolation mode for Agent** choices shown are **No Outbound Networking** and **Custom VNet**. Choose the approved configuration and confirm the required connections are available. If private networking or an outbound restriction is required but its configuration is unknown, stop and consult the network administrator and current preview prerequisites.
3. Select **Next** to open **Identity + authentication**. Do not assume the default network configuration is suitable for every tenant.

### Identity + authentication tab

1. Under **Authentication**, review **Allow API key authentication**. Use the setting approved by your organization; turning it off requires Microsoft Entra ID for supported data-plane requests. Ensure the presenter has the appropriate Foundry role assignments. This setting controls user and application authentication, not the resource's managed identity.
2. Under **Resource managed identity**, for **Identity type**, select **User assigned**.
3. Select **Select user assigned identities**. In the picker, choose the subscription, find the dedicated **hosting management identity** by name and resource group, select it, and select **Add**.
4. Confirm that the selected identity is the hosting management identity, not the storage/workload identity or an AKS node-pool identity. It must have the AKS and workload-identity role assignments listed in **Before opening the Foundry wizard**. If they are missing, stop and ask an administrator to prepare them.
5. Select **Next** to continue.

### Encryption, tags, and review

1. On **Encryption**, review **Encrypt data using a customer-managed key**. Leave it unchecked only if Microsoft-managed encryption is approved by policy; if a customer-managed key is required, obtain the approved key and permissions before continuing.
2. On **Tags**, enter any required organizational or demo cost tags. Select **Review + create**.
3. Check the subscription, resource group, region, resource and default project names, **Connected AKS cluster** selection, cluster, snapshot storage, storage identity, and hosting management identity. Return to the relevant tab to correct any mismatch. Review credential and service storage, authentication, networking, encryption, estimated charges, and terms as applicable.
4. Wait for validation to pass, then select **Create**. If validation fails, inspect the reported field or permissions and correct the cause before retrying.
5. Wait for the deployment to complete and select **Go to resource**. On **Overview**, confirm that the resource is available or its provisioning state succeeded. Check the connected-cluster/hosting status if exposed in your portal; investigate any reported error before continuing to Part 2.

The tenant check confirms that the **choice** is visible, not that the cluster is compliant or that integration succeeded. A green cluster check and a successful deployment are separate checks; neither alone proves that an agent is running on AKS.

## Part 2: Create a project and choose a no-GPU model

1. Open [Foundry](https://ai.azure.com) and select the resource created in Part 1.
2. Select the default project named in Part 1, or create/select another project in that resource if appropriate. Use the project chosen for this demo throughout the deployment.
3. Open **Model catalog** and select a model that supports the sample agent's protocol and tool-calling needs. Choose a supported **Standard/serverless** deployment, not **Managed compute**.
4. Review the model's availability, region, quota, price, throughput limits, and data-processing terms. Standard/serverless avoids allocating GPU VMs in your tenant; it does not guarantee model capacity or zero cost.
5. Create the deployment and wait for it to report ready. Record the deployment name and project/account identifiers without recording keys in shared notes.

For a vision moment, only choose a model and API that explicitly support image input and are approved for the data. A remote Foundry vision model is not the Ignite plant-local inference demo; do not upload real plant images to this fictional-data lab.

## Part 3: Deploy a hosted-agent sample

BYO-AKS supports **container-image deployment**, not source-code deployment. The attendee performs these steps; the infrastructure-only profile does not deploy an agent.

1. Follow [Microsoft's manual preparation guide](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) to create or connect a container registry to the project and grant the required image-build and pull permissions. Verify the project and model deployment exist.
2. In a separate local folder, clone `https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks`. Open a terminal in the cloned sample's root, not in this repository. Sign in to Azure CLI and azd in the same tenant.
3. Create or select a **separate** azd environment for the sample. Bind it to your already-created project with `azd ai project add --project-id "<foundry-project-resource-id>"`. In the sample's `azure.yaml`, remove the project service's `agentHosting` block because the portal already configured hosting. Confirm the sample references your model deployment and registry. Do not run sample `azd provision` for a second Foundry resource.
4. Run `azd deploy` in the sample folder, then `azd ai agent show --output json`. Find `instance_identity.principal_id`. If it is absent, stop and inspect the deployment; do not substitute the hosting or storage identity.
5. In **Azure portal**, open the Foundry account that hosts the model > **Access control (IAM)** > **Add role assignment**. Have an authorized administrator assign **Cognitive Services OpenAI User** to the agent instance identity at that account scope. Allow time for role propagation.
6. Run `azd ai agent doctor`. Continue only when the agent version is active and there are no blocking failures.
7. Run `azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."`, then `azd ai agent invoke "What test word did I ask you to remember?"`. Record the session ID and answer; a successful answer alone does not prove pod placement.

The [official quickstart](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks) has the current commands and identity checks. Treat Caldova MCP troubleshooting as a follow-on code adaptation: the retained FastAPI `/api/troubleshoot` interface is not automatically a supported Foundry agent protocol or MCP deployment.

## Part 4: Prove the workload runs on your AKS

1. Invoke the agent through the Foundry project or the official sample's documented invocation command.
2. In the Azure portal, open the selected AKS cluster's **Kubernetes resources > Workloads**. Find the Foundry-managed system/project namespaces and the workload for the active agent session. Resource names can vary by preview version.
3. Confirm a pod is running on the dedicated sandbox node pool. Do not edit or delete Foundry-managed namespaces, workloads, or extensions while the integration is active.
4. Compare the Foundry invocation result with the AKS workload and logs. A successful response proves the sample answered; the pod placement proves the customer-managed cluster hosted the workload. Record both observations.

## What this demo does and does not show

- **Shows:** Foundry control plane and APIs with hosted-agent sessions running in isolated pods on customer-managed AKS.
- **Does not show:** AKS AI Manager model serving, fine-tuning on AKS, GPU metrics, or plant-local GPU vision. Those Ignite stages require GPU infrastructure and separate setup.
- **Does not automatically show:** Agent Grid. It is an independent preview with eligibility and network requirements. Add it only if the preview is approved and follow its current official guide.
- **Optional extension:** adapt the Caldova agent to call approved MCP tools after the basic hosted-agent run works. Keep test data fictional and separately validate the network path and tool permissions.

## References

- [Official BYO-AKS quickstart](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [BYO-AKS prerequisites](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Manually prepare BYO-AKS supporting resources](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [BYO-AKS feature availability](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Ignite hosted-agent announcement](https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026/)

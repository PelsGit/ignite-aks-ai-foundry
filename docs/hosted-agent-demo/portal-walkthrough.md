# Create Foundry hosting and run the demo

[Demo overview](README.md) | [Prepare the AKS cluster](infrastructure.md)

This walkthrough is for the person presenting the demo. The cluster, private snapshot storage, and supporting identities are prepared in advance; **you** create and configure Foundry, model access, and the hosted agent. No Foundry resource, model deployment, or agent is pre-created by this repository.

Preview screens and available choices can differ by tenant and region. Stop if a step is missing or the cluster is rejected; do not switch to Foundry-managed hosting and call it BYO-AKS.

## Before opening the Foundry wizard

1. Confirm the AKS cluster is **Succeeded**, in the same subscription and region you will use for the Foundry resource, and passes the current [preview prerequisites](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites).
2. Obtain the prepared snapshot storage account, hosting identity, and separate snapshot workload identity names and resource IDs from [Prepare the AKS cluster](infrastructure.md). If an older deployment lacks them, ask the facilitator to prepare them before starting; do not assume AKS created them.
3. Verify their role assignments and private connectivity as described in the infrastructure guide. If preparation needs administrator assistance, use Microsoft's [manual preparation guide](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) and the approved network design. Do not use personal identities or an existing production storage account.
4. Have the approved subscription, resource group, and region ready. The Foundry resource, AKS cluster, and snapshot storage account must be in the same subscription; Foundry and AKS must also be in the same region. The presenter still needs permission to create Foundry.

## Part 1: Create a Foundry resource connected to AKS

Keep the following values available before you start. The `azd env get-value` commands in [Prepare the AKS cluster](infrastructure.md) provide the cluster name, resource group, and location. The Foundry resource group can be different from the cluster's resource group.

| Value | What to use |
|---|---|
| Subscription and region | The approved subscription and region containing the prepared AKS cluster. |
| AKS cluster | The cluster name and resource group from the infrastructure deployment. |
| Foundry resource group and name | An approved demo resource group and a new descriptive resource name, for example `foundry-byoaks-demo-<unique-suffix>`. |
| Session snapshot storage | The prepared dedicated storage account and separate workload/storage identity. |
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
4. In the same pane, select the prepared storage account under **Session snapshot storage**, and select the snapshot workload identity under **Storage managed identity**. These are separate from the hosting identity selected later. Do not create a replacement in the wizard: it may not meet the approved private networking requirements.
5. Select **Select** at the bottom of the pane to apply the choices. If you need to correct them, use **Change selection** next to **AKS Cluster**. The warning about a user-assigned identity is addressed on the **Identity** tab below.
6. Session snapshot storage is not a model deployment or agent code. Continue to **Inbound Networking**.

### Networking tabs

1. On **Inbound Networking**, **Inbound Access** offers **All networks**, **Selected networks**, and **Disabled**. Select the configuration approved for this demo and your organization's policy. With **Disabled**, access requires private endpoint connections. Confirm the presenter and required services can reach the resource; do not enable public access merely to bypass a policy or validation failure.
2. Select **Next** and review **Outbound Networking**. The **Network isolation mode for Agent** choices shown are **No Outbound Networking** and **Custom VNet**. Choose the approved configuration and confirm the required connections are available. If private networking or an outbound restriction is required but its configuration is unknown, stop and consult the network administrator and current preview prerequisites.
3. Select **Next** to open **Identity + authentication**. Do not assume the default network configuration is suitable for every tenant.

### Identity + authentication tab

1. Under **Authentication**, review **Allow API key authentication**. Use the setting approved by your organization; tenant policy may disable local/API-key authentication for Foundry accounts, requiring Microsoft Entra ID for supported data-plane requests. Ensure the presenter has the appropriate Foundry role assignments. This setting controls user and application authentication, not the resource's managed identity.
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
3. Open **Model catalog**. For the least adaptation, choose the GPT-OSS model specified in the [official sample's `azure.yaml`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks/blob/main/azure.yaml), with its supported **Global Standard** deployment type. The sample uses the account's OpenAI-compatible chat-completions API for this model; the agent's Responses protocol is a separate interface. Confirm that the model and deployment type are available in your region and subscription, and that Global processing is approved.
4. For a potentially cheaper option, compare a smaller GPT-OSS model, such as `gpt-oss-20b`, if the catalog offers it for your region and deployment type. Compare current input **and** output token prices with the sample's default on the [Azure OpenAI pricing page](https://azure.microsoft.com/pricing/details/azure-openai/) or [Azure pricing calculator](https://azure.microsoft.com/pricing/calculator/); prices, availability and agreements vary. A smaller model is not guaranteed to be cheaper or work equally well: verify chat-completions support and test the sample's multi-turn conversation. If adding tools later, verify tool-calling support and test those tools separately. Other model families require checking the sample's client path and API compatibility before use.
5. Review quota, throughput limits, pricing and data-processing terms. Prefer an eligible pay-as-you-go Standard deployment for this short demo, not **Managed compute** or provisioned throughput. Pay-as-you-go avoids allocating GPU VMs in your tenant but is not free; also account for AKS, storage, registry, telemetry and any applicable hosting charges.
6. Create the deployment and wait for it to report ready. Record the deployment name and project/account identifiers without recording keys in shared notes.

For a vision moment, only choose a model and API that explicitly support image input and are approved for the data. A remote Foundry vision model is not the Ignite plant-local inference demo; do not upload real plant images to this fictional-data lab.

## Part 3: Deploy a hosted-agent sample

This part includes a few terminal commands, but you do **not** need to write an agent or manage Kubernetes. The sample packages a small agent and deploys it through Foundry to the AKS hosting connection you created in Part 1.

**A few terms in plain language**

- A **container image** is the packaged version of the sample that Foundry can run. A **container registry** is where that package is stored so the deployment can find it.
- An **azd environment** is a named set of deployment settings for this sample. It is not an Azure environment or a new Foundry resource.
- The **agent instance identity** is the identity the running agent uses when it calls the model. It is different from the identity that connects Foundry to AKS and the identity used for session storage.

Before starting, confirm the Foundry project and model deployment from Part 2 are ready. You also need Git, Azure CLI, and Azure Developer CLI (`azd`) installed; Microsoft's [prerequisites guide](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites) links to the current installers. **The portal-created Foundry resource and `azd ai project add` do not create a container registry for this path.** Steps 3-5 below create or reuse one, grant build and pull access, and connect it to the project before deployment.

The commands below use **Bash**, including Azure Cloud Shell in Bash mode. Run them in order in the same terminal and selected azd environment; stop if any command fails rather than continuing with empty values. If you already linked the project and hit the missing-registry error, resume at **step 3** without creating another azd environment or Foundry resource. Resource creation and role assignments require appropriate permissions; ask an authorized administrator to perform those steps if necessary. Registry storage and remote builds incur charges.

1. **Get the sample.** In a separate local folder (not this repository), open a terminal and run:

   ```console
   git clone https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks
   cd foundry-hosted-agents-on-your-aks
   ```

   Sign in to Azure CLI and Azure Developer CLI (`azd`) using accounts from the same Microsoft Entra tenant as the Foundry project. Cloud Shell normally already has an Azure CLI session, so skip `az login` there; still sign in to azd if needed:

   ```console
   az login
   azd auth login
   az account show --output table
   ```

   Check that the displayed subscription is the approved one. These tools let the sample communicate with Azure; signing in does not create or change your AKS cluster.

2. **Point the sample at your existing project.** Create a new azd environment for this demo, or select its existing dedicated environment:

   ```console
   azd env new "<demo-environment-name>" --subscription "<approved-subscription-id>" --location "<cluster-region>"
   ```

   Use the approved subscription ID and the same region as the cluster. The azd environment name is a local settings label; it does not need to match the Foundry project name. If the environment already exists, select it instead:

   ```console
   azd env select "<demo-environment-name>"
   ```

   Retrieve the existing project's resource ID if you have not copied it already:

   ```bash
   az cognitiveservices account project show \
     --name "<foundry-account-name>" \
     --resource-group "<foundry-resource-group>" \
     --project-name "<foundry-project-name>" \
     --query id --output tsv
   ```

   Then link that environment to the Foundry project using the returned ID:

   ```console
   azd ai project add --project-id "<foundry-project-resource-id>"
   ```

   Use the **project resource ID**, not the Foundry account ID or a web address; it ends with `/accounts/<account-name>/projects/<project-name>`. In the sample's `azure.yaml` file, remove the `agentHosting` block under the project service: the portal already connected the cluster. Set the project service's model deployment entry and the agent service's `AZURE_AI_MODEL_DEPLOYMENT_NAME` to match the deployment you created. For GPT-OSS, the deployment name must start with `gpt-oss-` so the sample selects its chat-completions client. Leave the remaining project settings in place. Do not run `azd provision` or `azd up` to fix a missing registry; use the targeted setup below to preserve the existing Foundry hosting configuration.

3. **Create or select a container registry.** In your existing sample folder and azd environment, replace all five placeholders:

   ```bash
   SUBSCRIPTION_ID="<approved-subscription-id>"
   FOUNDRY_RESOURCE_GROUP="<foundry-resource-group>"
   FOUNDRY_ACCOUNT="<foundry-account-name>"
   FOUNDRY_PROJECT="<foundry-project-name>"
   ACR_NAME="<globally-unique-registry-name>"

   az account set --subscription "$SUBSCRIPTION_ID"

   LOCATION=$(az cognitiveservices account show \
     --name "$FOUNDRY_ACCOUNT" --resource-group "$FOUNDRY_RESOURCE_GROUP" \
     --query location --output tsv)

   PROJECT_ID=$(az cognitiveservices account project show \
     --name "$FOUNDRY_ACCOUNT" --resource-group "$FOUNDRY_RESOURCE_GROUP" \
     --project-name "$FOUNDRY_PROJECT" --query id --output tsv)

   printf 'Region: %s\nProject: %s\n' "$LOCATION" "$PROJECT_ID"
   ```

   Confirm the output identifies your existing project and cluster region. The registry name must be globally unique, with 5-50 letters or digits and no hyphens; it need not match the project or environment name.

   For a new demo registry, run the following only if Basic SKU and its network access are approved. It creates the registry in the existing Foundry resource group, disables the admin/password account, and explicitly uses registry-level RBAC:

   ```bash
   az acr create \
     --name "$ACR_NAME" --resource-group "$FOUNDRY_RESOURCE_GROUP" \
     --location "$LOCATION" --sku Basic \
     --admin-enabled false --role-assignment-mode rbac
   ```

   Alternatively, create it in **Azure portal > Create a resource > Container Registry**, using those settings and **RBAC Registry Permissions**, or reuse an approved registry. For reuse, skip `az acr create` and set `ACR_RESOURCE_GROUP` below to its resource group. Do not change an existing registry's permission mode or networking. If policy requires a private endpoint, have the network administrator prepare an appropriate registry and a build host with connectivity; ordinary Cloud Shell is not automatically inside that network.

   Read the actual registry endpoint rather than constructing it from the name, then save it in the selected azd environment:

   ```bash
   ACR_RESOURCE_GROUP="$FOUNDRY_RESOURCE_GROUP"

   ACR_ENDPOINT=$(az acr show \
     --name "$ACR_NAME" --resource-group "$ACR_RESOURCE_GROUP" \
     --query loginServer --output tsv)
   ACR_ID=$(az acr show \
     --name "$ACR_NAME" --resource-group "$ACR_RESOURCE_GROUP" \
     --query id --output tsv)

   azd env set AZURE_CONTAINER_REGISTRY_ENDPOINT "$ACR_ENDPOINT"
   azd env set AZURE_CONTAINER_REGISTRY_RESOURCE_ID "$ACR_ID"

   az acr show --name "$ACR_NAME" --resource-group "$ACR_RESOURCE_GROUP" \
     --query '{server:loginServer,state:provisioningState,adminEnabled:adminUserEnabled,permissionMode:roleAssignmentMode}' \
     --output json
   ```

   Continue only when the server is nonempty, provisioning is `Succeeded`, and the admin account is disabled.

4. **Grant build and image-pull permissions.** The sample sets `docker.remoteBuild: true`, so ACR builds the image remotely; you do not need a local Docker daemon in Cloud Shell. Your signed-in user needs **Container Registry Tasks Contributor** on the registry. The **Foundry project's managed identity**, not the hosting, storage, or agent instance identity, needs **AcrPull** on a registry using registry-level RBAC.

   Retrieve both principal IDs. If either is empty or `null`, stop and have the administrator check the signed-in user or the project's system-assigned identity; do not substitute another identity:

   ```bash
   DEVELOPER_PRINCIPAL_ID=$(az ad signed-in-user show --query id --output tsv)
   PROJECT_PRINCIPAL_ID=$(az cognitiveservices account project show \
     --name "$FOUNDRY_ACCOUNT" --resource-group "$FOUNDRY_RESOURCE_GROUP" \
     --project-name "$FOUNDRY_PROJECT" --query identity.principalId --output tsv)

   printf 'Developer principal: %s\nProject principal: %s\n' \
     "$DEVELOPER_PRINCIPAL_ID" "$PROJECT_PRINCIPAL_ID"
   ```

   An authorized administrator should run the following with the confirmed IDs and registry scope. Role assignment permission is separate from permission to create a registry; do not grant subscription-wide access:

   ```bash
   az role assignment create \
     --assignee-object-id "$DEVELOPER_PRINCIPAL_ID" --assignee-principal-type User \
     --role "Container Registry Tasks Contributor" --scope "$ACR_ID"

   az role assignment create \
     --assignee-object-id "$PROJECT_PRINCIPAL_ID" --assignee-principal-type ServicePrincipal \
     --role "AcrPull" --scope "$ACR_ID"
   ```

   These commands assume the registry-level RBAC mode selected above. For an existing **ABAC-enabled** registry, the pull role is **Container Registry Repository Reader**, not AcrPull; remote builds also require the permissions described in Microsoft's [ACR guidance](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-private-azure-container-registry#review-rbac). Have the administrator apply that registry's approved roles instead of running the RBAC-only pair unchanged. Allow time for role propagation.

5. **Connect the registry to the existing Foundry project.** Setting the azd endpoint selects the build destination; it does not itself create the project's registry connection or grant pull access.

   First list the project's registry connections:

   ```bash
   az cognitiveservices account project connection list \
     --name "$FOUNDRY_ACCOUNT" --resource-group "$FOUNDRY_RESOURCE_GROUP" \
     --project-name "$FOUNDRY_PROJECT" --category ContainerRegistry \
     --output json
   ```

   If a connection already targets the selected registry, reuse it and verify its resource ID and permissions. Otherwise, a user with project connection write permission can create a **new** connection using the following Bash commands. Choose an unused connection name; do not overwrite an existing connection. This matches the [azd Foundry project's managed-identity connection configuration](https://github.com/Azure/azure-dev/blob/main/cli/azd/extensions/azure.ai.projects/synthesis/templates/modules/foundry-project.bicep) and uses the same preview API:

   ```bash
   ACR_CONNECTION_NAME="demo-container-registry"

   CONNECTION_BODY=$(jq -n \
     --arg endpoint "$ACR_ENDPOINT" \
     --arg registryId "$ACR_ID" \
     --arg principalId "$PROJECT_PRINCIPAL_ID" \
     '{properties: {
       category: "ContainerRegistry",
       target: $endpoint,
       authType: "ManagedIdentity",
       credentials: {clientId: $principalId, resourceId: $registryId},
       isSharedToAll: true,
       metadata: {ResourceId: $registryId}
     }}')

   az rest --method put \
     --url "https://management.azure.com${PROJECT_ID}/connections/${ACR_CONNECTION_NAME}?api-version=2025-04-01-preview" \
     --body "$CONNECTION_BODY"

   az rest --method get \
     --url "https://management.azure.com${PROJECT_ID}/connections/${ACR_CONNECTION_NAME}?api-version=2025-04-01-preview" \
     --query '{category:properties.category,target:properties.target,registryId:properties.metadata.ResourceId}' \
     --output json
   ```

   `jq` is available in Cloud Shell. Continue only when the connection category is `ContainerRegistry`, its target matches `$ACR_ENDPOINT`, and its resource ID matches `$ACR_ID`. This readback confirms configuration, not successful image building or runtime pull; the next steps test those separately. Do not enable registry admin credentials to work around an identity or network failure.

6. **Deploy the sample.** From the sample folder, run:

   ```bash
   azd deploy &&
   azd ai agent show --output json
   ```

   The first command remotely builds, publishes, and deploys the agent; the second runs only if deployment succeeds and displays its status and identity. Find `instance_identity.principal_id` in the output. If it is missing, stop and inspect the deployment with the person who prepared the environment. Do not use the hosting or storage identity instead.

   If deployment reports **could not determine container registry endpoint**, repeat the endpoint lookup and both `azd env set` commands in step 3 in the same selected environment. A build `403` can indicate missing build permissions or blocked network access; an image-pull failure requires checking the project identity's pull role, connection, and network path. **Agent name could not be resolved** after a failed deployment is a follow-on error, not evidence that you need another agent or project.

7. **Allow the agent to use the model.** In **Azure portal**, open the Foundry account that hosts the model > **Access control (IAM)** > **Add role assignment**. Ask an authorized administrator to assign **Cognitive Services OpenAI User** to the agent instance identity at that account's scope. This grants model access; it does not give the agent access to the AKS cluster. Allow time for the role assignment to take effect.

8. **Check and try the agent.** Run the diagnostic command and continue only when the agent version is active and there are no blocking failures:

   ```console
   azd ai agent doctor
   ```

   Start a session and ask the agent to remember a test word, then ask it to repeat the word:

   ```console
   azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
   azd ai agent invoke "What test word did I ask you to remember?"
   ```

   Record the session ID and response. The response shows that the agent answered through Foundry; Part 4 checks separately that its workload ran on your AKS cluster.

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
- [Hosted-agent container registry selection and permissions](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-private-azure-container-registry)
- [BYO-AKS feature availability](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Ignite hosted-agent announcement](https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026/)

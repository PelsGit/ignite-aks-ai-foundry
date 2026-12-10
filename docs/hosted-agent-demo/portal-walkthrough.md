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
4. Have the approved subscription, resource group, and region ready. Keep the Foundry resource, AKS cluster, and storage account in the same subscription and region, as required by the preview.

## Part 1: Create a Foundry resource connected to AKS

1. Sign in to the [Azure portal](https://portal.azure.com) using the same tenant and subscription that contain the AKS cluster.
2. Select **Create a resource**, search for **Microsoft Foundry**, and start creating a Foundry resource. Use the same supported region as the cluster. Choose a new demo resource group or the one created by the infrastructure step, according to your organization's resource policy.
3. Complete the required resource name, subscription, resource group, and region fields.
4. In **Agent hosting (Preview)**, choose **Connected AKS cluster (preview)**. This option was visible in the tenant checked for this demo; availability can vary by tenant and region. Do not select **Foundry managed** for this demo.
5. Select the AKS cluster created in [Prepare the AKS cluster](infrastructure.md). If it is not listed or validation fails, stop and check subscription, tenant, region, cluster state, node-pool labels, version, and preview eligibility.
6. Under **Session snapshot storage**, select the dedicated storage account and its **Storage managed identity** prepared above. If you have the permissions described in step 2 and the wizard offers to create them, you can create them there instead. These resources let agent sessions persist supported state; they are not agent code or model deployments.
7. On **Identity**, choose **User assigned** and select the dedicated **hosting management identity** prepared above. This identity manages the Foundry-to-AKS integration; it is distinct from the storage/workload identity used by agent sessions. If the identity or role assignments are not ready, stop and ask the subscription administrator to prepare them.
8. Review the configuration. Confirm the hosting choice says connected AKS, the selected cluster is correct, and the resource is in the approved subscription and region. Select **Create**.
9. Wait for the Foundry resource deployment to finish. Reopen it and confirm the connected cluster/hosting status is healthy before creating an agent.

The tenant check confirms that the **choice** is visible. It does not establish that the cluster is compliant or that the resource creation and integration have succeeded.

## Part 2: Create a project and choose a no-GPU model

1. Open [Foundry](https://ai.azure.com) and select the resource created in Part 1.
2. Create or select a project in that resource. Use the project chosen for this demo throughout the deployment.
3. Open **Model catalog** and select a model that supports the sample agent's protocol and tool-calling needs. Choose a supported **Standard/serverless** deployment, not **Managed compute**.
4. Review the model's availability, region, quota, price, throughput limits, and data-processing terms. Standard/serverless avoids allocating GPU VMs in your tenant; it does not guarantee model capacity or zero cost.
5. Create the deployment and wait for it to report ready. Record the deployment name and project/account identifiers without recording keys in shared notes.

For a vision moment, only choose a model and API that explicitly support image input and are approved for the data. A remote Foundry vision model is not the Ignite plant-local inference demo; do not upload real plant images to this fictional-data lab.

## Part 3: Deploy a hosted-agent sample

This part includes a few terminal commands, but you do **not** need to write an agent or manage Kubernetes. The sample packages a small agent and deploys it through Foundry to the AKS hosting connection you created in Part 1.

**A few terms in plain language**

- A **container image** is the packaged version of the sample that Foundry can run. A **container registry** is where that package is stored so the deployment can find it.
- An **azd environment** is a named set of deployment settings for this sample. It is not an Azure environment or a new Foundry resource.
- The **agent instance identity** is the identity the running agent uses when it calls the model. It is different from the identity that connects Foundry to AKS and the identity used for session storage.

Before starting, confirm the Foundry project and model deployment from Part 2 are ready. You also need Git, Azure CLI, and Azure Developer CLI (`azd`) installed; Microsoft's [prerequisites guide](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites) links to the current installers. The sample needs a container registry connected to the project, with permission to build and retrieve its image. Use the [official quickstart](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks) for the portal-based registry setup, and the [manual preparation guide](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) for supporting identities and storage. If you are unsure whether these are ready, pause and ask the person who prepared the subscription.

1. **Get the sample.** In a separate local folder (not this repository), open a terminal and run:

   ```console
   git clone https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks
   cd foundry-hosted-agents-on-your-aks
   ```

   Sign in to Azure CLI and Azure Developer CLI (`azd`) using accounts from the same Microsoft Entra tenant as the Foundry project:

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

   Use the approved subscription ID and the same region as the cluster. If the environment already exists, select it instead:

   ```console
   azd env select "<demo-environment-name>"
   ```

   Then link that environment to the Foundry project:

   ```console
   azd ai project add --project-id "<foundry-project-resource-id>"
   ```

   Use the **project resource ID**, not the Foundry account ID or a web address. In the sample's `azure.yaml` file, remove the `agentHosting` block under the project service: the portal already connected the cluster. Leave the other project settings in place, and check that the sample refers to the model deployment and registry you prepared. Do not run `azd provision`; this portal-led path must not create a second Foundry resource.

3. **Deploy the sample.** From the sample folder, run:

   ```console
   azd deploy
   azd ai agent show --output json
   ```

   The first command packages and deploys the agent; the second displays its status and identity. Find `instance_identity.principal_id` in the output. If it is missing, stop and inspect the deployment with the person who prepared the environment. Do not use the hosting or storage identity instead.

4. **Allow the agent to use the model.** In **Azure portal**, open the Foundry account that hosts the model > **Access control (IAM)** > **Add role assignment**. Ask an authorized administrator to assign **Cognitive Services OpenAI User** to the agent instance identity at that account's scope. This grants model access; it does not give the agent access to the AKS cluster. Allow time for the role assignment to take effect.

5. **Check and try the agent.** Run the diagnostic command and continue only when the agent version is active and there are no blocking failures:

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
- [BYO-AKS feature availability](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Ignite hosted-agent announcement](https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026/)

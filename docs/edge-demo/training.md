# Optional: train a model and use it in edge results

[Edge walkthrough](walkthrough.md) | [Demo overview](README.md)

This exercise runs **Managed Training in Foundry**, not on the Flex node. A job on the simulated plant node calls Foundry over HTTPS and prints the base model's answer and, if configured, the fine-tuned model's answer. It sends only a fictional prompt; it does not demonstrate plant-local inference or data residency.

Training is optional. The [placement checkpoint](walkthrough.md#8-verify-attachment-then-place-the-plant-workload) works without a Foundry resource, model, or training. Model usage, training and hosting can incur charges. Check model, region, quota, permissions and [current prices](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management) before creating them.

## 1. Configure a baseline model

1. In the [Foundry portal](https://ai.azure.com), create or select an approved resource and project. This is attendee configuration, not part of infrastructure provisioning.
2. Select an SFT-supported model, for example `gpt-4.1-mini`, and deploy its base version using a supported serverless type. Record the **resource endpoint** and **deployment name**. Confirm that your network and policies allow the edge pod to reach that endpoint.
3. Use the exact held-out fictional line-7 prompt in `demos/aks-edge/workload/compare.py` to record the base model's answer before training. Do not upload real factory data.

## 2. Optionally fine-tune

1. In Foundry, open **Build > Fine-tune > Fine-tune**, select the same supported base model and **Supervised fine-tuning**.
2. Review the [supported training types and regions](https://learn.microsoft.com/azure/foundry/fine-tuning/overview). Select an approved type; global training can process data outside the resource region.
3. Upload `demos/aks-edge/data/training.jsonl` and `validation.jsonl` as separate training and validation datasets. These are tiny fictional examples for a technical walkthrough, not production-quality data. Check current minimum-example and format requirements for the model; expand the examples with reviewed fictional data if the service requires more.
4. Review the datasets and settings, then submit the job. Wait for successful completion; training can take hours. Review validation and checkpoint results before selecting a model. Do not treat decreasing training loss as proof of better real-world performance.
5. Deploy the chosen fine-tuned model using a supported **serverless** deployment, and record its deployment name. Compare it to the base model on the same held-out prompt. Improvement is not guaranteed.

The training account needs **Foundry User**, and deployment needs **Foundry Owner**, subject to your organization's access model. See the [official portal SFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning).

## 3. Run the result comparison on the edge node

After the node is Ready and `plant2` exists, use the same dedicated Bash kubeconfig from the [edge walkthrough](walkthrough.md). From the repository root in that Bash environment:

```bash
set -euo pipefail
# Replace with the approved Foundry resource endpoint and deployment names.
export FOUNDRY_ENDPOINT="https://<resource>.openai.azure.com"
export BASELINE_DEPLOYMENT="<base-deployment-name>"
export TUNED_DEPLOYMENT="<fine-tuned-deployment-name>"  # use "" if training was skipped

# Read the key privately from a protected file, not a command argument or repository file.
read -r -s -p "Foundry API key: " FOUNDRY_API_KEY; printf '\n'
test -n "$FOUNDRY_API_KEY"
umask 077
KEY_FILE="$(mktemp)"
trap 'rm -f "$KEY_FILE"' EXIT
printf '%s' "$FOUNDRY_API_KEY" > "$KEY_FILE"
unset FOUNDRY_API_KEY
kubectl -n plant2 create secret generic model-access --from-file=api-key="$KEY_FILE"
rm -f "$KEY_FILE"
trap - EXIT

kubectl -n plant2 create configmap comparison-code --from-file=compare.py=demos/aks-edge/workload/compare.py
kubectl -n plant2 create configmap model-config \
  --from-literal=endpoint="$FOUNDRY_ENDPOINT" \
  --from-literal=baseline="$BASELINE_DEPLOYMENT" \
  --from-literal=tuned="$TUNED_DEPLOYMENT"
kubectl apply -f demos/aks-edge/workload/job.yaml
kubectl -n plant2 wait --for=condition=complete job/model-comparison --timeout=10m
kubectl -n plant2 get pods -l job-name=model-comparison -o wide
kubectl -n plant2 logs job/model-comparison
```

Confirm the job's pod ran on the **edge node** and the output identifies `baseline` and, when selected, `fine-tuned`. Compare the answers with the held-out prompt and record actual results. If the job fails, inspect pod events and logs; check image pull, Foundry access, endpoint, deployment readiness and networking. Never print or commit the key. Kubernetes Secrets are accessible to authorized cluster users and must be protected by the organization's policies; use an approved identity-based integration if keys are prohibited.

To repeat with another model, delete only `job/model-comparison`, update the `model-config` ConfigMap, and create the job again. After recording results, remove `job/model-comparison`, `secret/model-access`, `configmap/model-config` and `configmap/comparison-code` from the dedicated `plant2` namespace. Delete the fine-tuned deployment when no longer needed to stop hosting charges.

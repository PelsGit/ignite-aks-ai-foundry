targetScope = 'subscription'

@minLength(1)
@maxLength(48)
@description('Name used to identify this disposable demo resource group and cluster.')
param environmentName string

@description('Region approved for the Foundry BYO-AKS preview.')
param location string

var tags = {
  'azd-env-name': environmentName
  workload: 'foundry-byo-aks-demo'
}
var token = toLower(uniqueString(subscription().id, environmentName, location))
var resourceGroupName = 'rg-${environmentName}'
var clusterName = 'aks-hosted-${token}'

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: resourceGroupName
  location: location
  tags: tags
}

module network 'modules/network.bicep' = {
  scope: rg
  name: 'network'
  params: {
    location: location
    tags: tags
  }
}

module aks 'modules/aks.bicep' = {
  scope: rg
  name: 'aks-hosted-agents'
  params: {
    location: location
    tags: tags
    name: clusterName
    subnetId: network.outputs.aksSubnetId
  }
}

module registry 'modules/registry.bicep' = {
  scope: rg
  name: 'container-registry'
  params: {
    location: location
    tags: tags
    token: token
  }
}

module snapshots 'modules/snapshots.bicep' = {
  scope: rg
  name: 'snapshot-storage'
  params: {
    location: location
    tags: tags
    token: token
    clusterName: clusterName
    vnetId: network.outputs.vnetId
    privateEndpointSubnetId: network.outputs.privateEndpointSubnetId
  }
  dependsOn: [
    aks
  ]
}

output AZURE_LOCATION string = location
output AZURE_RESOURCE_GROUP string = rg.name
output AKS_HOSTED_AGENTS_NAME string = aks.outputs.name
output AKS_HOSTED_AGENTS_ID string = aks.outputs.id
output AZURE_CONTAINER_REGISTRY_NAME string = registry.outputs.name
output AZURE_CONTAINER_REGISTRY_RESOURCE_ID string = registry.outputs.id
output AZURE_CONTAINER_REGISTRY_ENDPOINT string = registry.outputs.loginServer
output SNAPSHOT_STORAGE_ACCOUNT_NAME string = snapshots.outputs.storageAccountName
output SNAPSHOT_STORAGE_ACCOUNT_ID string = snapshots.outputs.storageAccountId
output HOSTING_IDENTITY_NAME string = snapshots.outputs.hostingIdentityName
output HOSTING_IDENTITY_ID string = snapshots.outputs.hostingIdentityId
output SNAPSHOT_WORKLOAD_IDENTITY_NAME string = snapshots.outputs.workloadIdentityName
output SNAPSHOT_WORKLOAD_IDENTITY_ID string = snapshots.outputs.workloadIdentityId

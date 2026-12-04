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

output AZURE_LOCATION string = location
output AZURE_RESOURCE_GROUP string = rg.name
output AKS_HOSTED_AGENTS_NAME string = aks.outputs.name
output AKS_HOSTED_AGENTS_ID string = aks.outputs.id

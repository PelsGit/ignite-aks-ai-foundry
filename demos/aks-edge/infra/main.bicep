targetScope = 'subscription'

@minLength(1)
@maxLength(48)
param environmentName string
param location string
@description('Public SSH key for the simulated plant host; the private key stays with the attendee.')
param sshPublicKey string

var tags = {
  'azd-env-name': environmentName
  workload: 'aks-edge-demo'
}
var token = uniqueString(subscription().id, environmentName, location)

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: 'rg-${environmentName}'
  location: location
  tags: tags
}

module network 'network.bicep' = {
  scope: rg
  name: 'network'
  params: { location: location, tags: tags }
}

module aks 'aks-plant.bicep' = {
  scope: rg
  name: 'plant-cluster'
  params: {
    location: location
    tags: tags
    name: 'aks-plant-${token}'
    subnetId: network.outputs.aksSubnetId
  }
}

module edge 'edge-vm.bicep' = {
  scope: rg
  name: 'edge-host'
  params: {
    location: location
    tags: tags
    name: 'vm-plant2-edge'
    subnetId: network.outputs.edgeSubnetId
    sshPublicKey: sshPublicKey
  }
}

output AZURE_LOCATION string = location
output AZURE_RESOURCE_GROUP string = rg.name
output AKS_PLANT_NAME string = aks.outputs.name
output AKS_PLANT_ID string = aks.outputs.id
output EDGE_VM_NAME string = edge.outputs.name
output EDGE_VM_ID string = edge.outputs.id
output EDGE_VM_PRIVATE_IP string = edge.outputs.privateIp
output EDGE_VM_IDENTITY_ID string = edge.outputs.identityId
output EDGE_VM_IDENTITY_CLIENT_ID string = edge.outputs.identityClientId

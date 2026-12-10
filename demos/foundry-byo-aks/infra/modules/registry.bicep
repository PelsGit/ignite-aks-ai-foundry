param location string
param tags object
param token string

resource registry 'Microsoft.ContainerRegistry/registries@2025-11-01' = {
  name: 'acrhosted${token}'
  location: location
  tags: tags
  sku: {
    name: 'Basic'
  }
  properties: {
    adminUserEnabled: false
    anonymousPullEnabled: false
    publicNetworkAccess: 'Enabled'
    roleAssignmentMode: 'LegacyRegistryPermissions'
  }
}

output name string = registry.name
output id string = registry.id
output loginServer string = registry.properties.loginServer

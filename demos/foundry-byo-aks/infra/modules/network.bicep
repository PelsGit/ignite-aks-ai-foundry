param location string
param tags object

resource aksNsg 'Microsoft.Network/networkSecurityGroups@2024-05-01' = {
  name: 'vnet-hosted-agents-snet-aks-nsg-${location}'
  location: location
  tags: tags
  properties: {
    securityRules: []
  }
}

resource vnet 'Microsoft.Network/virtualNetworks@2024-05-01' = {
  name: 'vnet-hosted-agents'
  location: location
  tags: tags
  properties: {
    addressSpace: {
      addressPrefixes: [
        '10.40.0.0/16'
      ]
    }
    subnets: [
      {
        name: 'snet-aks'
        properties: {
          addressPrefix: '10.40.0.0/20'
          networkSecurityGroup: {
            id: aksNsg.id
          }
        }
      }
      {
        name: 'snet-private-endpoints'
        properties: {
          addressPrefix: '10.40.16.0/24'
          privateEndpointNetworkPolicies: 'Disabled'
        }
      }
    ]
  }
}

output aksSubnetId string = '${vnet.id}/subnets/snet-aks'
output privateEndpointSubnetId string = '${vnet.id}/subnets/snet-private-endpoints'
output vnetId string = vnet.id

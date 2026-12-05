param location string
param tags object

resource cloud 'Microsoft.Network/virtualNetworks@2024-05-01' = {
  name: 'vnet-cloud'
  location: location
  tags: tags
  properties: {
    addressSpace: { addressPrefixes: [ '10.10.0.0/16' ] }
    subnets: [
      { name: 'snet-aks-plant', properties: { addressPrefix: '10.10.8.0/24' } }
    ]
  }
}

resource plant 'Microsoft.Network/virtualNetworks@2024-05-01' = {
  name: 'vnet-plant2'
  location: location
  tags: tags
  properties: {
    addressSpace: { addressPrefixes: [ '10.20.0.0/16' ] }
    subnets: [
      { name: 'snet-edge', properties: { addressPrefix: '10.20.1.0/24' } }
    ]
  }
}

resource cloudToPlant 'Microsoft.Network/virtualNetworks/virtualNetworkPeerings@2024-05-01' = {
  parent: cloud
  name: 'cloud-to-plant2'
  properties: {
    remoteVirtualNetwork: { id: plant.id }
    allowVirtualNetworkAccess: true
    allowForwardedTraffic: true
  }
}

resource plantToCloud 'Microsoft.Network/virtualNetworks/virtualNetworkPeerings@2024-05-01' = {
  parent: plant
  name: 'plant2-to-cloud'
  properties: {
    remoteVirtualNetwork: { id: cloud.id }
    allowVirtualNetworkAccess: true
    allowForwardedTraffic: true
  }
}

output aksSubnetId string = '${cloud.id}/subnets/snet-aks-plant'
output edgeSubnetId string = '${plant.id}/subnets/snet-edge'

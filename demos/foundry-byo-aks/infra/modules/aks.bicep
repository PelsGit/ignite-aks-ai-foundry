param location string
param tags object
param name string
param subnetId string

resource aks 'Microsoft.ContainerService/managedClusters@2026-09-02-preview' = {
  name: name
  location: location
  tags: tags
  identity: {
    type: 'SystemAssigned'
  }
  sku: {
    name: 'Base'
    tier: 'Standard'
  }
  properties: {
    dnsPrefix: name
    enableRBAC: true
    oidcIssuerProfile: {
      enabled: true
    }
    securityProfile: {
      workloadIdentity: {
        enabled: true
      }
    }
    networkProfile: {
      networkPlugin: 'azure'
      networkPluginMode: 'overlay'
      networkDataplane: 'cilium'
      networkPolicy: 'cilium'
      podCidr: '10.245.0.0/16'
      serviceCidr: '10.0.0.0/16'
      dnsServiceIP: '10.0.0.10'
      loadBalancerSku: 'standard'
    }
    agentPoolProfiles: [
      {
        name: 'system'
        mode: 'System'
        count: 1
        vmSize: 'Standard_D4ds_v5'
        osType: 'Linux'
        osSKU: 'AzureLinux'
        vnetSubnetID: subnetId
        type: 'VirtualMachineScaleSets'
      }
      {
        name: 'sandbox'
        mode: 'User'
        count: 1
        vmSize: 'Standard_D8as_v5'
        osType: 'Linux'
        osSKU: 'AzureLinux'
        workloadRuntime: 'KataVmIsolation'
        vnetSubnetID: subnetId
        type: 'VirtualMachineScaleSets'
        nodeLabels: {
          'agents.ai.azure.com/sandbox-node': 'true'
        }
      }
    ]
  }
}

output name string = aks.name
output id string = aks.id

targetScope = 'subscription'

@description('Azure region for deployment')
param location string = 'centralindia'

@description('Short project prefix used in resource names')
@minLength(3)
@maxLength(12)
param projectName string = 'smarthosp'

@description('Environment suffix')
param environment string = 'dev'

@description('PostgreSQL administrator login')
param postgresAdminLogin string

@secure()
@description('PostgreSQL administrator password. Pass securely at deployment time; never commit it.')
param postgresAdminPassword string

var resourceGroupName = 'rg-${projectName}-${environment}'

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: resourceGroupName
  location: location
  tags: {
    project: 'SmartHospital'
    environment: environment
    dataClassification: 'synthetic-training-only'
  }
}

module foundation 'modules/foundation.bicep' = {
  name: 'smartHospitalFoundation'
  scope: rg
  params: {
    location: location
    projectName: projectName
    environment: environment
    postgresAdminLogin: postgresAdminLogin
    postgresAdminPassword: postgresAdminPassword
  }
}

output resourceGroup string = rg.name
output deploymentRegion string = location
output acrName string = foundation.outputs.acrName
output logAnalyticsName string = foundation.outputs.logAnalyticsName
output appInsightsName string = foundation.outputs.appInsightsName
output containerAppsEnvironmentName string = foundation.outputs.containerAppsEnvironmentName
output postgresServerName string = foundation.outputs.postgresServerName
output serviceBusNamespaceName string = foundation.outputs.serviceBusNamespaceName
output keyVaultName string = foundation.outputs.keyVaultName
output aiSearchName string = foundation.outputs.aiSearchName
output openAiAccountName string = foundation.outputs.openAiAccountName

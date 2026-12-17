param location string
param projectName string
param environment string
param postgresAdminLogin string
@secure()
param postgresAdminPassword string

var unique = uniqueString(resourceGroup().id)
var acrName = take(toLower(replace('${projectName}${environment}${unique}', '-', '')), 50)
var lawName = 'law-${projectName}-${environment}'
var appiName = 'appi-${projectName}-${environment}'
var envName = 'cae-${projectName}-${environment}'
var pgName = take('pg-${projectName}-${environment}-${unique}', 63)
var sbName = take('sb-${projectName}-${environment}-${unique}', 50)
var kvName = take('kv-${projectName}-${environment}-${unique}', 24)
var searchName = take('srch-${projectName}-${environment}-${unique}', 60)
var openAiName = take('oai-${projectName}-${environment}-${unique}', 64)

resource acr 'Microsoft.ContainerRegistry/registries@2023-07-01' = {
  name: acrName
  location: location
  sku: { name: 'Basic' }
  properties: { adminUserEnabled: false }
}

resource law 'Microsoft.OperationalInsights/workspaces@2022-10-01' = {
  name: lawName
  location: location
  properties: { sku: { name: 'PerGB2018' }, retentionInDays: 30 }
}

resource appi 'Microsoft.Insights/components@2020-02-02' = {
  name: appiName
  location: location
  kind: 'web'
  properties: { Application_Type: 'web', WorkspaceResourceId: law.id }
}

resource cae 'Microsoft.App/managedEnvironments@2024-03-01' = {
  name: envName
  location: location
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: law.properties.customerId
        sharedKey: listKeys(law.id, law.apiVersion).primarySharedKey
      }
    }
  }
}

resource postgres 'Microsoft.DBforPostgreSQL/flexibleServers@2023-06-01-preview' = {
  name: pgName
  location: location
  sku: { name: 'Standard_B1ms', tier: 'Burstable' }
  properties: {
    version: '16'
    administratorLogin: postgresAdminLogin
    administratorLoginPassword: postgresAdminPassword
    storage: { storageSizeGB: 32 }
    backup: { backupRetentionDays: 7, geoRedundantBackup: 'Disabled' }
    highAvailability: { mode: 'Disabled' }
    network: { publicNetworkAccess: 'Enabled' }
  }
}

resource hospitalDb 'Microsoft.DBforPostgreSQL/flexibleServers/databases@2023-06-01-preview' = {
  parent: postgres
  name: 'smarthospital'
  properties: { charset: 'UTF8', collation: 'en_US.utf8' }
}

resource serviceBus 'Microsoft.ServiceBus/namespaces@2022-10-01-preview' = {
  name: sbName
  location: location
  sku: { name: 'Standard', tier: 'Standard' }
  properties: { minimumTlsVersion: '1.2', publicNetworkAccess: 'Enabled' }
}

resource hospitalEvents 'Microsoft.ServiceBus/namespaces/topics@2022-10-01-preview' = {
  parent: serviceBus
  name: 'hospital-events'
  properties: { enablePartitioning: true, defaultMessageTimeToLive: 'P14D' }
}

resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: kvName
  location: location
  properties: {
    tenantId: subscription().tenantId
    sku: { family: 'A', name: 'standard' }
    enableRbacAuthorization: true
    enableSoftDelete: true
    softDeleteRetentionInDays: 7
    enablePurgeProtection: false
    publicNetworkAccess: 'Enabled'
  }
}

resource aiSearch 'Microsoft.Search/searchServices@2023-11-01' = {
  name: searchName
  location: location
  sku: { name: 'basic' }
  properties: { replicaCount: 1, partitionCount: 1, hostingMode: 'default', publicNetworkAccess: 'Enabled' }
}

resource openAi 'Microsoft.CognitiveServices/accounts@2023-05-01' = {
  name: openAiName
  location: location
  kind: 'OpenAI'
  sku: { name: 'S0' }
  properties: {
    customSubDomainName: openAiName
    publicNetworkAccess: 'Enabled'
    disableLocalAuth: false
  }
}

output acrName string = acr.name
output logAnalyticsName string = law.name
output appInsightsName string = appi.name
output containerAppsEnvironmentName string = cae.name
output postgresServerName string = postgres.name
output serviceBusNamespaceName string = serviceBus.name
output keyVaultName string = keyVault.name
output aiSearchName string = aiSearch.name
output openAiAccountName string = openAi.name

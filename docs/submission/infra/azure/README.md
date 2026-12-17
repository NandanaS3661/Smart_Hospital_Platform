# Azure foundation deployment (training template)

`main.bicep` creates a resource group and a foundation module containing:

- Azure Container Registry (Basic)
- Log Analytics and Application Insights
- Azure Container Apps managed environment
- Azure Database for PostgreSQL Flexible Server and database
- Azure Service Bus Standard namespace and `hospital-events` topic
- Key Vault using RBAC authorization
- Azure AI Search (Basic)
- Azure OpenAI account resource (model deployments are not created)

This is an infrastructure foundation, not a full application deployment. It does not create each Container App, APIM, Blob Storage, user-assigned managed identities and role assignments, Service Bus subscriptions/DLQs, Azure OpenAI model deployments, Foundry Agent Service project/agents, private networking, or the complete secret wiring. The deployment workflow builds/publishes images after foundation deployment but does not roll out every container app.

## Before deployment

- Confirm subscription, region availability, quotas and policy permissions for every resource type.
- Review the estimated ongoing cost; Postgres, Service Bus, Search and OpenAI resources can incur charges.
- Use synthetic data only.
- Never commit the PostgreSQL password, connection strings, model keys or other secrets.

```bash
az login
az account set --subscription "<SUBSCRIPTION_ID>"
az deployment sub what-if \
  --location centralindia \
  --template-file main.bicep \
  --parameters location=centralindia projectName=smarthosp environment=dev \
    postgresAdminLogin="<ADMIN_LOGIN>" postgresAdminPassword="<SECURE_PASSWORD>"
```

Deploy only after reviewing the what-if output and cost. Prefer passing the password through a secure pipeline secret rather than shell history. `deploy-azure.yml` is a manual GitHub Actions workflow using OIDC; configure `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`, `POSTGRES_ADMIN_LOGIN` and the `POSTGRES_ADMIN_PASSWORD` secret first.

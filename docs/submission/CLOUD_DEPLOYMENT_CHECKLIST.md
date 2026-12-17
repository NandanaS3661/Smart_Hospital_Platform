# Azure deployment checklist

The included Bicep creates only a limited foundation: Resource Group, ACR, Log Analytics, workspace-based Application Insights and Container Apps environment. It does not deploy all business services or the remaining required Azure dependencies.

Before deployment:
1. Confirm `az login`, active subscription (`az account show`) and resource permissions.
2. Check region availability and quotas for Container Apps, PostgreSQL, Service Bus and AI resources.
3. Estimate cost and create a budget/alert. Stop or delete resources after the demo.
4. Review names, networking, private ingress, TLS, secrets, managed identity and least-privilege RBAC.
5. Build and test containers locally before pushing to ACR.

Target resources from the case study include ACR, Log Analytics, Application Insights, Container Apps environment, PostgreSQL Flexible Server, Service Bus namespace, Storage account, Key Vault, optional Redis, API Management, Azure OpenAI chat/embedding deployments and Azure AI Search. Configure identity and role assignments for each workload.

Deployment evidence must include the actual Bicep/CLI deployment result, resource IDs, ACR image digests, Container Apps revision/health, application smoke tests and cost/cleanup record. Do not claim Azure deployment based only on the Bicep files.

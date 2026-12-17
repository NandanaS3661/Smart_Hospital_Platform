# Security and privacy notes

- Use synthetic data only in development and demonstrations.
- The role selector in the UI is not authentication or authorization.
- Do not store production secrets in source control; use Azure Key Vault and managed identities.
- Implement JWT validation, least-privilege authorization and audit trails before any real use.
- Do not place patient names, identifiers, clinical notes or other sensitive information in metrics,
  logs, traces, alert labels or test output.
- Clinical recommendations, triage and medication decisions require qualified human oversight.
- This starter is not suitable for real patient care or production workloads.

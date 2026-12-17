# notification-service

Independently runnable FastAPI service. Owns its SQLite database volume and durable local outbox.

- Container port: 8000
- Host port in local compose: 8020
- Health: `GET /health`
- OpenAPI: `/docs`
- CRUD: `/api/v1/records`
- Outbox: `GET /api/v1/outbox`

This generic service scaffold is a runnable bounded-context API. Domain-specific validation and workflows are implemented in the main application API and must be completed before production use. Identity and gateway have dedicated implementations.

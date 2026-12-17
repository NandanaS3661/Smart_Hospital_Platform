# Smart Hospital Platform – Milestone 3

## 1. Project Overview

The **Smart Hospital Platform** is a modular, microservices-based healthcare management application designed to support hospital operations through integrated services, AI-assisted workflows, and monitoring capabilities.

The platform aims to simplify hospital activities such as patient management, doctor management, appointment booking, electronic medical records, laboratory operations, pharmacy management, billing, bed and ward management, and notifications.

It also incorporates AI-related capabilities such as workflow automation, knowledge retrieval, agent coordination, and safety guardrails.

## 2. Key Features

- Patient registration and patient information management.
- Doctor and healthcare professional management.
- Appointment scheduling and booking.
- Electronic Medical Records (EMR).
- Laboratory and test management.
- Pharmacy and prescription management.
- Billing and payment-related workflows.
- Bed and ward management.
- Notification handling.
- AI-assisted healthcare workflows and knowledge retrieval.
- Monitoring and observability using Prometheus and Grafana.
- Containerised application deployment using Docker.

## 3. System Architecture

The application follows a microservices-based architecture. Each service is responsible for a specific business function, while the API Gateway provides a common entry point for frontend requests.

### High-level architecture

```text
                    User
                     |
                     v
              React Frontend
                     |
                     v
                API Gateway
                     |
       +-------------+-------------+
       |             |             |
       v             v             v
   Identity       Patient       Doctor
   Service        Service       Service
       |
       +---------- Other Services --------+
       |          |          |            |
       v          v          v            v
  Appointment    EMR        Lab       Pharmacy
   Service     Service    Service     Service
       |
       +---------- Other Services --------+
                  |          |
                  v          v
                Billing   Bed/Ward
                Service    Service
                  |
                  v
             Notifications

       AI Workflows / Knowledge Retrieval
                     |
                     v
           Monitoring and Observability
              Prometheus + Grafana
```

*Note: This is a conceptual overview. Refer to the actual service configuration and source code for the implemented communication paths.*

## 4. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Backend | Python, FastAPI |
| API Communication | REST APIs |
| Containerisation | Docker, Docker Compose |
| Database | PostgreSQL |
| Monitoring | Prometheus |
| Dashboards | Grafana |
| API Documentation | OpenAPI / Swagger UI |
| Development Environment | Visual Studio Code, Windows, Docker Desktop |

## 5. Microservices

The platform is organised into the following services:

| Service | Responsibility |
|---|---|
| API Gateway | Routes incoming requests to backend services |
| Identity Service | User identity and authentication-related operations |
| Patient Service | Patient information management |
| Doctor Service | Doctor information management |
| Appointment Service | Appointment scheduling and booking |
| EMR Service | Electronic medical records |
| Lab Service | Laboratory and test-related operations |
| Pharmacy Service | Pharmacy and prescription operations |
| Billing Service | Billing-related operations |
| Bed/Ward Service | Bed and ward management |
| Notification Service | Notification and reminder handling |

## 6. AI and Agentic Capabilities

The platform includes AI-related components intended to support healthcare workflows.

These capabilities include:

- **AI Workflows:** Support selected hospital operations through automated workflows.
- **RAG (Retrieval-Augmented Generation):** Retrieves relevant information from a knowledge base to provide context-aware responses.
- **MCP (Model Context Protocol):** Provides a structured approach for exposing tools to AI workflows.
- **Agent-to-Agent Communication:** Supports task coordination between agent components.
- **Guardrails:** Apply safety checks to help prevent inappropriate or unsupported healthcare responses.
- **Human Approval:** Supports human oversight for workflows that require review.

AI-generated information should support healthcare professionals and should not replace clinical judgement.

## 7. Monitoring and Observability

The platform uses Prometheus and Grafana for monitoring and observability.

- **Prometheus:** Collects and stores application and system metrics.
- **Grafana:** Displays monitoring information through dashboards.
- **Health Checks:** Help identify service availability.
- **Metrics:** Support monitoring of service health and resource utilisation.

The monitoring setup is intended to help identify service failures, performance issues, and resource usage.

## 8. Prerequisites

Install the following tools before running the application:

- Docker Desktop
- Visual Studio Code (recommended)
- Git
- A terminal such as PowerShell
- Python (for running scripts outside containers, if required)
- Node.js and npm (for frontend development outside containers, if required)

Ensure Docker Desktop is running before executing Docker commands.

## 9. Installation and Setup

### Step 1: Clone or extract the repository

If using Git:

```bash
git clone <repository-url>
cd <repository-folder>
```

If using the ZIP file, extract it and open the project folder in Visual Studio Code.

### Step 2: Configure environment variables

Check whether the repository contains an `.env.example` or environment template.

Create the required `.env` file and configure the values according to the project configuration.

Do not commit passwords, API keys, tokens, or other secrets to the repository.

### Step 3: Start the application

From the directory containing `docker-compose.yml`, run:

```bash
docker compose up --build -d
```

### Step 4: Check running containers

```bash
docker compose ps
```

To view application logs:

```bash
docker compose logs -f
```

To stop the application:

```bash
docker compose down
```

## 10. Application Access

The following are the configured local development addresses:

| Component | URL |
|---|---|
| Frontend | http://localhost:5174 |
| API Gateway Health | http://localhost:8011/health |
| API Gateway Swagger UI | http://localhost:8011/docs |
| Backend Swagger UI | http://localhost:8021/docs |
| Prometheus | http://localhost:9091 |
| Grafana | http://localhost:3001 |

These addresses assume the corresponding services and host-port mappings are configured and running.

## 11. API Documentation

The backend APIs use OpenAPI documentation.

Swagger UI can be accessed through the relevant service's `/docs` endpoint when that service is running.

The API documentation helps developers understand available endpoints, request parameters, response formats, and API operations.

## 12. Repository Structure

The repository contains the frontend, backend services, infrastructure configuration, and monitoring components.

A simplified view is shown below:

```text
smart-hospital-platform/
│
├── frontend/
│
├── backend/
│   ├── gateway/
│   ├── identity-user-service/
│   ├── patient-service/
│   ├── doctor-service/
│   ├── appointment-service/
│   ├── emr-service/
│   ├── lab-service/
│   ├── pharmacy-service/
│   ├── billing-service/
│   ├── bed-ward-service/
│   └── notification-service/
│
├── infrastructure/
│
├── monitoring/
│   ├── prometheus/
│   └── grafana/
│
├── docker-compose.yml
├── .env.example
└── README.md
```

*The directory names above are illustrative. Update them to match the actual repository structure.*

## 13. Testing and Validation

The platform should be validated through the following testing activities, where implemented:

- API endpoint testing.
- Service health-check verification.
- Frontend and backend integration testing.
- Database connectivity testing.
- Docker container health verification.
- Monitoring and metrics verification.
- Workflow and error-handling tests.
- AI workflow and safety evaluation.

Record actual test results in a separate testing and evaluation report. Do not treat the planned tests as completed until they have been executed.

## 14. Screenshots and Demonstration

The project submission includes screenshots of the application interface to demonstrate the implemented user interface and available features.

A demonstration should cover the major hospital workflows, service interactions, and monitoring capabilities that are available in the running application.

## 15. Future Enhancements

Potential improvements include:

- Expanding AI-assisted workflows.
- Improving inter-service communication and event handling.
- Strengthening authentication and role-based access control.
- Expanding automated testing and agent evaluation.
- Improving monitoring dashboards, alerting, and deployment automation.
- Deploying and validating the platform in a cloud environment.

## 16. Disclaimer

This project is developed for educational and demonstration purposes. It uses synthetic or demonstration data and is not intended to replace a production hospital information system or professional medical judgement.
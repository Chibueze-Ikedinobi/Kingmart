# KingMart | DevOps, Infrastructure Automation & Site Reliability Engineering

KingMart is an end-to-end DevOps engineering project built
around a fictional retail application.

The project demonstrates the application delivery lifecycle,
from Python API development and automated testing to
containerisation, continuous integration, Kubernetes
orchestration, infrastructure provisioning, configuration
management, observability and operational recovery.

The implementation uses modular repositories to separate
engineering responsibilities while maintaining a shared
application architecture.

## Technology Stack

| Domain | Technologies |
|---|---|
| Application Development | Python, REST API, JSON |
| Database | SQLite, SQL |
| Operating System | Linux, Ubuntu, WSL2 |
| Containerisation | Docker, Docker Compose |
| Continuous Integration | GitHub Actions |
| Container Orchestration | Kubernetes, kind, kubectl |
| Infrastructure as Code | Terraform |
| Configuration Management | Ansible |
| Observability | Prometheus |
| Automation | Python, Bash |
| Version Control | Git, GitHub |

## Project Objectives

- Develop a functional retail API with persistent storage.
- Implement automated application and integration testing.
- Build repeatable container-based application environments.
- Automate integration and validation through CI pipelines.
- Deploy and manage applications using Kubernetes.
- Implement rolling updates and deployment rollback.
- Provision infrastructure using declarative configuration.
- Automate operational configuration using Ansible.
- Monitor application availability and service metrics.
- Simulate incidents and validate operational recovery.
- Verify database backup integrity and data persistence.

## System Architecture

```mermaid
flowchart TD
    DEV[Source Code and GitHub] --> CI[GitHub Actions]
    CI --> TEST[Automated API and Integration Tests]
    TEST --> BUILD[Docker Image Build and Smoke Tests]
    BUILD --> ART[Validation Artifacts]

    API[KingMart Python API] --> DB[(SQLite Database)]
    API --> MET[Health and Metrics Endpoints]
    API --> IMG[Local Docker Image]

    IMG --> COMPOSE[Docker Compose Environment]
    IMG --> K8S[Kubernetes Lab]
    IMG --> TF[Terraform Managed Docker Environment]

    K8S --> SVC[Kubernetes Service]
    TF --> NET[Docker Network and Preview Container]
    ANS[Ansible] --> OPS[Local Operational Configuration]

    COMPOSE --> PROM[Prometheus]
    PROM --> ALERT[Availability Alert Rules]
    DB --> BACKUP[Database Backup and Recovery]
```

The Kubernetes, Terraform and Docker Compose environments
represent complementary local implementations of the shared
application. They are not a single production deployment.

## Engineering Repositories

| Project | Engineering Responsibility |
|---|---|
| [KingMart-API](https://github.com/Chibueze-Ikedinobi/KingMart-API) | Application development, REST API, SQLite and automated testing |
| [KingMart-Containers](https://github.com/Chibueze-Ikedinobi/KingMart-Containers) | Docker image development, container lifecycle and persistent storage |
| [KingMart-CICD](https://github.com/Chibueze-Ikedinobi/KingMart-CICD) | Automated integration pipelines and validation artifacts |
| [KingMart-Kubernetes](https://github.com/Chibueze-Ikedinobi/KingMart-Kubernetes) | Container orchestration, service exposure and deployment lifecycle |
| [KingMart-Infrastructure](https://github.com/Chibueze-Ikedinobi/KingMart-Infrastructure) | Terraform provisioning and Ansible configuration automation |
| [KingMart-Observability](https://github.com/Chibueze-Ikedinobi/KingMart-Observability) | Monitoring, alerting, incident response and database recovery |

## 1. Application Development and API Testing

The KingMart application provides a lightweight Python
HTTP API for managing a synthetic retail catalogue and orders.

### Application capabilities

- Product catalogue retrieval.
- Order creation and retrieval.
- JSON request and response handling.
- SQLite database persistence.
- Parameterised database queries.
- Input validation and structured error responses.
- Application health and version endpoints.
- Prometheus-compatible application metrics.
- Catalogue-only operating mode.

### API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Application health and release version |
| GET | /products | Retrieve product catalogue |
| GET | /orders | Retrieve stored orders |
| POST | /orders | Create a synthetic order |
| GET | /metrics | Expose application metrics |

### Validation

The automated API integration suite was executed in Ubuntu WSL.

- 26 automated integration tests passed.
- HTTP endpoint behaviour was validated.
- Input validation and error handling were tested.
- SQLite persistence was verified.
- Catalogue-only operation was validated.

Repository: [KingMart-API](https://github.com/Chibueze-Ikedinobi/KingMart-API)

## 2. Docker and Containerisation

The application was packaged as a Docker image to provide
a repeatable execution environment across the different
engineering repositories.

### Implementation

- Application container image development.
- Docker Compose service configuration.
- Container health checks.
- Persistent Docker volume configuration.
- Local network and port configuration.
- Application smoke testing.
- Container restart and persistence verification.

### Validation

- Docker image build completed successfully.
- Application containers started successfully.
- Application endpoints responded correctly.
- Synthetic orders remained available after container restart.
- Container smoke checks passed.

Repository: [KingMart-Containers](https://github.com/Chibueze-Ikedinobi/KingMart-Containers)

## 3. Continuous Integration and Delivery

[![KingMart Integration CI](https://github.com/Chibueze-Ikedinobi/KingMart-CICD/actions/workflows/ci.yml/badge.svg)](https://github.com/Chibueze-Ikedinobi/KingMart-CICD/actions/workflows/ci.yml)

GitHub Actions provides automated cross-repository
integration and application validation.

### Pipeline stages

1. Source code checkout.
2. Companion repository checkout.
3. Python test execution.
4. Docker image build.
5. Application container startup.
6. Integration and smoke testing.
7. Persistent storage verification.
8. Validation artifact publication.
9. Temporary resource cleanup.

### Execution results

| Execution | Integration Job Duration | Result |
|---|---|---|
| Initial pipeline | 41 seconds | Passed |
| Node.js compatibility update | 44 seconds | Passed |

During pipeline execution, an artifact action dependency
generated a Node.js 20 deprecation warning.

The artifact action was upgraded for Node.js 24 compatibility
and the integration pipeline was successfully re-executed.

### Pipeline evidence

- [Initial successful workflow](https://github.com/Chibueze-Ikedinobi/KingMart-CICD/actions/runs/52279343949)
- [Successful workflow following dependency upgrade](https://github.com/Chibueze-Ikedinobi/KingMart-CICD/actions/runs/52285591191)

Validation artifacts: kingmart-validation-logs.

The current pipeline implements continuous integration and
automated validation. Automated production delivery remains
a future extension.

Repository: [KingMart-CICD](https://github.com/Chibueze-Ikedinobi/KingMart-CICD)

## 4. Kubernetes Orchestration

The containerised application was deployed into a local
Kubernetes cluster using kind.

### Implementation

- Kubernetes namespace configuration.
- Declarative Deployment and Service manifests.
- Container health probes.
- Replica configuration.
- Application service exposure.
- Deployment revision management.
- Rolling updates and rollback.

### Deployment validation

The Kubernetes deployment was successfully started and
application health and catalogue endpoints were verified.

A controlled release update changed the application
version from v1 to v2.

The rollout completed successfully and the application
reported version v2.

A deployment rollback was then executed and the application
returned to version v1.

This exercise validated the Kubernetes release lifecycle,
deployment revision management and rollback procedures.

Repository: [KingMart-Kubernetes](https://github.com/Chibueze-Ikedinobi/KingMart-Kubernetes)

## 5. Infrastructure as Code and Configuration Management

Terraform and Ansible were implemented to demonstrate
declarative infrastructure provisioning and operational
configuration automation.

### Terraform implementation

- Docker network provisioning.
- Application preview container provisioning.
- Infrastructure state management.
- Execution plan generation.
- Infrastructure application and lifecycle management.
- Configuration drift verification.
- Controlled infrastructure destruction.

### Terraform validation

| Operation | Result |
|---|---|
| Infrastructure plan | 2 resources to create |
| Infrastructure provisioning | Successful |
| Application availability | Verified |
| Subsequent execution plan | No changes |
| Controlled infrastructure destruction | Successful |

### Ansible implementation

Ansible automates local operational configuration and
installation of the KingMart health-check command.

| Execution | Tasks Successful | Changes | Failures |
|---|---|---|---|
| Initial execution | 2 | 2 | 0 |
| Repeated execution | 2 | 0 | 0 |

The second execution demonstrated configuration idempotency.

Repository: [KingMart-Infrastructure](https://github.com/Chibueze-Ikedinobi/KingMart-Infrastructure)

## 6. Observability and Operational Reliability

Prometheus was configured to monitor application
availability and collect application request and error
metrics.

### Monitoring capabilities

- Application scrape health monitoring.
- HTTP request counters.
- Application error counters.
- Service availability alert rules.
- Controlled outage detection.
- Recovery verification.
- Database backup and restore validation.

### Controlled incident management exercise

The application container was intentionally stopped
to simulate a service availability incident.

Prometheus detected the unavailable application and
the ShopUnreachable alert entered the firing state.

Following application restart, monitoring confirmed
service availability and the alert cleared.

| Incident Stage | Observed Result |
|---|---|
| Normal operation | up=1 |
| Simulated outage | up=0 |
| Alert activation | ShopUnreachable firing |
| Service restoration | up=1 |
| Alert clearance | No firing availability alert |

The complete incident exercise window was 3 minutes
and 49 seconds, including manual execution and verification.
This is not an exact measurement of application downtime.

### Database backup and recovery

A synthetic order was persisted in the application database.

The SQLite database was copied from persistent container
storage and restored into a separate database file.

The recovery utility successfully verified one restored
order.

Following application restart, the original order remained
available through the API.

This validated backup restoration and persistent storage
without replacing the live application database.

### Operations testing

All eight automated monitoring and recovery utility tests
passed.

Repository: [KingMart-Observability](https://github.com/Chibueze-Ikedinobi/KingMart-Observability)

## Practical Engineering Validation

Core runtime validation was performed in the local Ubuntu
WSL2 environment and through GitHub Actions.

| Engineering Area | Validation Result |
|---|---|
| Python API integration tests | 26/26 passed |
| Docker image build | Passed |
| Container smoke testing | Passed |
| Persistent order storage | Passed |
| GitHub Actions integration | Passed |
| Kubernetes application deployment | Passed |
| Kubernetes rolling update | Passed |
| Kubernetes rollback | Passed |
| Terraform provisioning | Passed |
| Terraform no-change plan | Passed |
| Terraform resource cleanup | Passed |
| Ansible configuration automation | Passed |
| Ansible idempotency | Passed |
| Prometheus metrics collection | Passed |
| Service outage detection | Passed |
| Availability alert activation | Passed |
| Application recovery | Passed |
| Database backup restoration | Passed |
| Operations utility tests | 8/8 passed |

Runtime validation consolidated on 28 December 2026.

Supporting implementation files and validation evidence
are maintained within the specialist repositories.

## Engineering Lessons and Technical Decisions

### Separation of responsibilities

Modular repositories separate application development,
container engineering, CI automation, orchestration,
infrastructure management and operational monitoring.

### Repeatability

Docker, Terraform and Ansible reduce dependence on
manual environment configuration.

### Release reliability

Automated integration testing and Kubernetes rollout
verification provide repeatable release validation.

### Configuration consistency

Infrastructure planning and Ansible idempotency checks
help identify unexpected configuration changes.

### Operational visibility

Application metrics and availability alert rules provide
visibility into service failures and recovery.

### Data reliability

Persistent container storage and database recovery
verification demonstrate the importance of preserving
application data across operational changes.

## Local Application Environment

| Service | Local Address |
|---|---|
| Docker application | http://127.0.0.1:8080 |
| Kubernetes port forwarding | http://127.0.0.1:8081 |
| Terraform preview environment | http://127.0.0.1:8082 |
| Observability application | http://127.0.0.1:8083 |
| Prometheus | http://127.0.0.1:9090 |

These addresses apply when the corresponding local
environment is running.

## Project Scope and Future Enhancements

KingMart is a local DevOps engineering portfolio project
using synthetic retail data.

Current enhancements planned for future implementation:

- Azure cloud infrastructure provisioning.
- Managed Kubernetes deployment using AKS.
- Container registry publishing.
- Environment-based delivery pipelines.
- GitOps deployment using Argo CD.
- Grafana dashboards and Alertmanager notifications.
- Container vulnerability scanning.
- Centralised logging.
- Secrets management and authentication.
- Load testing and service-level objectives.
- Kubernetes scaling and self-healing validation.

## Author

**Chibueze John Bosco Ikedinobi**

DevOps | Cloud Engineering | Infrastructure Automation |
Application Reliability

[GitHub Profile](https://github.com/Chibueze-Ikedinobi)

## Engineering Challenges, Troubleshooting and Lessons Learned

During implementation and runtime validation, I encountered
technical challenges involving environment configuration,
CI workflow compatibility, Kubernetes deployment management,
configuration automation and application observability.

I also performed controlled failure exercises to examine
service availability, alert activation, application recovery
and database integrity.

| Engineering Challenge | Technical Learning |
|---|---|
| Docker and WSL2 connectivity | Runtime and environment diagnostics |
| GitHub Actions dependency warnings | Proactive dependency maintenance |
| Kubernetes context management | Environment targeting |
| Kubernetes rollback warnings | Declarative configuration consistency |
| Terraform infrastructure lifecycle | State management and drift detection |
| Ansible inventory warnings | Explicit execution targets and idempotency |
| Prometheus service outage | Availability monitoring and missing telemetry |
| Application counter resets | Metric lifecycle and persistence |
| SQLite backup recovery | Backup integrity and operational recoverability |

[Read the detailed engineering challenges and troubleshooting case studies](docs/engineering-challenges.md)


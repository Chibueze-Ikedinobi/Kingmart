# KingMart | Python API & DevOps Portfolio

KingMart is a personal DevOps simulation for a fictional retail store. It combines a lightweight Python HTTP API, SQLite persistence and operational endpoints with a scaffold for repeatable container builds, continuous integration, monitoring and infrastructure automation.

**Current milestone: API development and testing.** The application and recovery utility have been validated locally. Deployment configurations are included for future hands-on exercises; their execution is not claimed.

## Application capabilities

- Retrieve a product catalogue and create or list synthetic orders.
- Accept JSON order requests while retaining compatibility with the original plain-text requests.
- Persist orders in SQLite using parameterised queries.
- Return consistent JSON errors for invalid input, unsupported media and unavailable database operations.
- Expose service health, release version and Prometheus-compatible request/error counters.
- Support catalogue-only mode and simulated health failures for operational drills.

## Architecture

```mermaid
flowchart LR
    Client["Browser / cURL"] --> API["Python threaded HTTP API"]
    API --> DB[("SQLite orders")]
    API --> Health["Health & metrics"]
    Tests["Python integration tests"] --> API
    subgraph Prepared["Prepared deployment configurations — not runtime-verified"]
      CI["GitHub Actions"] --> Container["Docker image / Compose"]
      Monitor["Prometheus"] -. scrapes .-> Container
      IaC["OpenTofu / Ansible"] --> Preview["Local preview / operations"]
      K8s["Kubernetes"] --> Catalog["Catalogue-only replicas"]
    end
```

The Python server and SQLite database form the locally tested application. Kubernetes is designed for the stateless catalogue only; separate SQLite databases in multiple replicas would not provide a shared order history.

## API reference

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | HTML product page |
| GET | `/health` | Health and release version |
| GET | `/products` | Product names and prices in US cents |
| GET | `/orders` | Existing orders as ID/product pairs |
| POST | `/orders` | Create an order and return its ID |
| GET | `/metrics` | Prometheus-compatible counters |

HEAD is also supported for GET routes. Order routes are disabled in catalogue-only mode.

| Product | Price (cents) | USD |
| --- | ---: | ---: |
| Notebook | 499 | $4.99 |
| Backpack | 2999 | $29.99 |
| Pen | 125 | $1.25 |

### Example requests and responses

The API defaults to `http://127.0.0.1:8080`. It uses Python's standard library and does not require pip packages. With Python 3.12:

```bash
python3 app.py
```

In another terminal:

```bash
curl -i http://127.0.0.1:8080/health
curl -i http://127.0.0.1:8080/products
curl -i -H 'Content-Type: application/json' -d '{"item":"Pen"}' http://127.0.0.1:8080/orders
curl -i http://127.0.0.1:8080/orders
curl -i -H 'Content-Type: application/json' -d '{"item":"Banana"}' http://127.0.0.1:8080/orders
```

A successful order returns HTTP 201 and a body such as `{"id": 1}`. The actual ID depends on the database. An unknown product returns HTTP 400 with `{"error": "unknown product"}`.

The original command remains supported for compatibility:

```bash
curl -i -d Pen http://127.0.0.1:8080/orders
```

The preferred format is JSON. The legacy form content type accepts a bare product name, not a conventional form field such as `item=Pen`. Bodies must be UTF-8 and at most 1,024 bytes.

| HTTP status | Meaning in KingMart |
| --- | --- |
| 200 | Successful read |
| 201 | Order created |
| 400 | Malformed request or unknown product |
| 404 | Unknown route or disabled order route |
| 405 | Unsupported common method on a known route |
| 408 | Request body read timed out |
| 413 | Body exceeds the limit |
| 415 | Unsupported content type |
| 503 | Simulated health failure or database unavailable |

## Testing and verification

```bash
python3 -m unittest -v
```

The current revision passed **30 automated tests (26 API integration tests and 4 recovery tests)** on Python 3.12.16. Tests use loopback HTTP connections and temporary databases.

| Area | Verification |
| --- | --- |
| API integration | JSON and legacy orders, catalogue, response codes, validation, metrics, health and catalogue-only mode |
| Reliability | Simulated database failure, malformed request framing, concurrent orders and restart persistence |
| Backup utility | Restore verification and refusal to overwrite or use invalid input |
| Live local API | cURL smoke test; order data survived a full Python process restart |
| Deployment | YAML syntax parsed only; Docker, GitHub Actions, Prometheus, OpenTofu, Ansible and Kubernetes not executed in this review |

See [verification evidence](docs/verification.md) for precise results and limits. The suite can be rerun independently on WSL.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| HOST | 127.0.0.1 | Local bind address (Docker sets 0.0.0.0 internally) |
| DB_PATH | data/orders.db | SQLite file |
| VERSION | v1 | Release label |
| CATALOG_ONLY | unset | Set to 1 to disable order operations |
| FAIL_HEALTH | unset | Set to 1 to return HTTP 503 from health |

Metrics count handled requests and HTTP 5xx responses. The health endpoint signals the configured application state; it is not a comprehensive database readiness check.

## DevOps scope and project status

| Component | Status |
| --- | --- |
| Python API, SQLite and automated tests | Locally verified |
| GitHub Actions pipeline | Configuration included; run not verified |
| Docker and Compose | Configuration included; runtime not verified |
| Prometheus | Scrape and availability alert configuration included; not deployed |
| OpenTofu and Ansible | Local provisioning/configuration examples; not executed |
| Kubernetes | Two catalogue-only replicas and readiness configuration; not deployed |
| Release rollback and incident drill | Planned; no measured recovery time claimed |

The original scaffold covers these deployment stages in [the retained lab guide](docs/guide.md). A separate [incident template](docs/incident.md) is available for future exercises.

## Repository layout

```text
kingmart/
├── app.py
├── test_app.py
├── test_recover.py
├── Dockerfile
├── compose.yaml
├── .github/workflows/ci.yml
├── infra/main.tf
├── k8s/shop.yaml
├── ops/
│   ├── prometheus.yml
│   ├── rules.yml
│   ├── recover.py
│   └── site.yml
├── docs/
│   ├── guide.md
│   ├── incident.md
│   └── verification.md
├── .dockerignore
├── .gitignore
└── README.md
```

## Limitations and next steps

This is a local learning project, not a production storefront. It has no authentication, TLS termination, distributed database or rate limiting. The built-in Python server is not intended for public production deployment. Use synthetic data only and keep host-facing ports bound to loopback.

The next milestones are to validate container builds and CI runs, measure actual rollback and recovery times, exercise alerting, and verify infrastructure and Kubernetes behaviour. The Prometheus availability alert currently detects missing metrics scrapes, not every checkout or health failure.

## Author and attribution

**Chibueze Ikedinobi** — [GitHub](https://github.com/Chibueze-Ikedinobi)

Personal portfolio project adapted from the supplied KingMart teaching scaffold. The revised API, tests and documentation were prepared with AI assistance; the verification report distinguishes observed results from future deployment work.
## Companion DevOps repositories

KingMart is the flagship end-to-end project. The following focused repositories extend the same application with distinct engineering labs:

- [KingMart-API](https://github.com/Chibueze-Ikedinobi/KingMart-API) — API contracts, integration tests and smoke testing.
- [KingMart-Containers](https://github.com/Chibueze-Ikedinobi/KingMart-Containers) — Docker builds, Compose and persistence validation.
- [KingMart-CICD](https://github.com/Chibueze-Ikedinobi/KingMart-CICD) — cross-repository CI workflow and evidence artifacts.
- [KingMart-Kubernetes](https://github.com/Chibueze-Ikedinobi/KingMart-Kubernetes) — stateless orchestration, probes, scaling and rollouts.
- [KingMart-Infrastructure](https://github.com/Chibueze-Ikedinobi/KingMart-Infrastructure) — Terraform/OpenTofu and Ansible local infrastructure.
- [KingMart-Observability](https://github.com/Chibueze-Ikedinobi/KingMart-Observability) — Prometheus, incident response and SQLite recovery.

# DeployShield

**Dependency-Aware Deployment Safety and Business Reliability Platform**

A DevOps and SRE engineering project that detects business-level deployment failures that conventional infrastructure health checks may miss.

## Problem Statement

Healthy Kubernetes pods and successful HTTP responses do not necessarily guarantee successful business transactions.

DeployShield combines synthetic transaction validation, distributed tracing, dependency analysis and progressive delivery to improve release safety.

## Technology Stack

| Layer | Technology |
|---|---|
| Application | Python, FastAPI, HTTPX |
| Containers | Docker, Docker Compose |
| Orchestration | Kubernetes, Kind |
| CI | GitHub Actions |
| GitOps | Argo CD |
| Progressive Delivery | Argo Rollouts |
| Monitoring | Prometheus, Grafana |
| Distributed Tracing | OpenTelemetry, Jaeger |
| Testing | Python unittest |
| Operating System | CentOS Stream 9 |

## Architecture

    Customer
        |
    API Gateway
        |
    Order Service
       /       \
    Inventory   Payments

    OpenTelemetry --> Jaeger
                         |
                 Dependency Discovery
                         |
                 Blast Radius Analysis
                         |
    Stable Path --> Decision Engine <-- Canary Path
                         |
                    Argo Rollouts
                         |
              PROMOTE / PAUSE / ROLLBACK

    Metrics Exporter --> Prometheus --> Grafana

## Core Features

- Four containerized microservices.
- Kubernetes service discovery.
- Stable and candidate release isolation.
- Automated business transaction validation.
- Trace-derived dependency discovery.
- Transitive blast-radius analysis.
- Intelligent deployment decisions.
- Automated Argo Rollouts analysis.
- Real-time monitoring dashboards.
- Comparative reliability benchmarking.
- Automated testing and container build workflow.

## Verified Deployment Experiments

| Scenario | Decision | Argo Analysis |
|---|---|---|
| Faulty candidate | ROLLBACK | Failed |
| Shared inventory failure | PAUSE | Inconclusive |
| Healthy candidate | PROMOTE | Successful |

## Comparative Benchmark

90 synthetic payment transactions were evaluated across three application versions.

| Metric | v1 Healthy | v2 Faulty | v3 Healthy |
|---|---|---|---|
| Infrastructure health | 100% | 100% | 100% |
| HTTP success | 100% | 100% | 100% |
| Business success | 100% | 0% | 100% |
| Average probe latency | 11.44 ms | 27.30 ms | 12.05 ms |
| Business decision | PROMOTE | REJECT | PROMOTE |

Traditional infrastructure and HTTP checks incorrectly approved the faulty release in this experiment. Business-aware validation correctly rejected it.

## Final Observed Results

- 10/10 automated unit tests passed.
- 3/3 intelligent deployment scenarios passed.
- 10/10 application pods running.
- Zero application pod restarts.
- 20 distributed traces analyzed.
- Payment dependency blast radius: 3 services.
- Protected stable payment version: 3.0.0.

## Repository Structure

    services/        Application microservices
    engine/          Intelligent decision engine
    k8s/             Kubernetes manifests
    gitops/          Progressive delivery configuration
    observability/   Monitoring configuration
    infrastructure/  Infrastructure setup
    benchmarks/      Comparative experiments
    tests/           Automated tests
    docs/            Engineering documentation

## Local Development

Prerequisites: Python 3.12, Docker, Docker Compose, kubectl and Kind.

Create a Python environment:

    python3.12 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Run automated tests:

    python -m unittest discover -s tests -v

Start the basic application:

    docker compose up -d --build

Execute a synthetic checkout:

    curl -X POST http://127.0.0.1:8003/checkout \
      -H 'Content-Type: application/json' \
      -d '{"product_id":"LAPTOP","quantity":2}'

Stop the application:

    docker compose down

## Limitations

DeployShield is a local engineering prototype.

- Synthetic transactions rather than real payments.
- No persistent transaction database.
- Historical traces provide dependency evidence.
- Dependency analysis estimates potential impact.
- Shared dependency failures are inferred.
- Intelligent analysis gate runs on the host VM.
- Network endpoints require local configuration.
- Replica-based canary allocation.
- Isolated progressive validation paths.
- Small experimental sample sizes.
- Remote CI execution and Argo CD synchronization remain unverified.

## Documentation

- [Final validation](docs/final-validation.md)
- [Reliability experiments](docs/reliability-experiments.md)
- [Deployment results](docs/deployment-results.md)
- [Benchmark results](benchmarks/validation-results.json)


# DeployShield

**Dependency-aware deployment safety and business reliability**

[![DeployShield CI-CD](https://github.com/BushraMustafvi/DeployShield/actions/workflows/ci.yml/badge.svg)](https://github.com/BushraMustafvi/DeployShield/actions/workflows/ci.yml)

A hands-on DevOps and SRE engineering prototype that detects business-level release regressions that Kubernetes health checks and HTTP status checks alone can miss.

## Why DeployShield?

A payment service can return a healthy probe and an HTTP success response while the actual payment fails. DeployShield compares synthetic checkout outcomes for stable and candidate releases, uses trace-derived dependency evidence to estimate potential impact, and integrates the resulting release decision with Argo Rollouts.

![Animated DeployShield architecture](docs/screenshots/01-architecture.gif)

*Implemented local Kind laboratory architecture. The animation illustrates the flow, not live production traffic.*

## Key results

| Verified experiment | Result |
|---|---|
| Comparative benchmark | 90 synthetic payment requests across three versions |
| Faulty v2 | 100% health checks, 100% HTTP success, 0% business success |
| Release protection | 3/3 controlled scenarios validated |
| Automated reliability tests | 10/10 passed |
| Remote CI | 5/5 jobs successful: quality gate and four container builds/pushes |
| Local GitOps | Argo CD observed Synced and Healthy |
| Dependency evidence | 20 traces analyzed; three services in the payment impact set |

Results are from controlled local experiments and the recorded GitHub Actions run, not production-scale measurements.

## Architecture and release safety

- **Application:** Four containerized FastAPI microservices: gateway, orders, inventory and payments.
- **CI:** GitHub Actions verifies syntax, dependencies and reliability unit tests before building and publishing SHA-tagged images to GHCR.
- **GitOps:** Argo CD synchronizes the progressive-delivery manifests in the local Kind cluster. Images are loaded locally; the CI publication does not automatically deploy into Kind.
- **Release gate:** Argo Rollouts compares isolated stable and candidate order paths through a host-based Python analysis API.
- **Dependency analysis:** OpenTelemetry traces exported to Jaeger reveal service relationships. Missing trace evidence blocks promotion; the impact analysis estimates the affected upstream services.
- **Observability:** A separate metrics exporter monitors the original synthetic paths; Prometheus scrapes metrics and Grafana visualizes business success, latency and decisions.

| Controlled scenario | Engine decision | Argo analysis outcome |
|---|---|---|
| Stable passes; faulty candidate fails | ROLLBACK | Failed |
| Stable and candidate fail during a shared inventory outage | PAUSE | Inconclusive |
| Both pass with dependency evidence | PROMOTE | Successful |

![Verified release protection scenarios](docs/screenshots/03-release-protection.png)

The engine uses deterministic rules, not machine learning. A shared-dependency failure is inferred from the baseline and context, not conclusively diagnosed.

## Comparative benchmark

30 isolated synthetic payment requests were issued per application version.

| Metric | v1 Healthy | v2 Faulty | v3 Healthy |
|---|---:|---:|---:|
| Health-check success | 100% | 100% | 100% |
| HTTP success | 100% | 100% | 100% |
| Business success | 100% | 0% | 100% |
| Average probe latency | 11.44 ms | 27.30 ms | 12.05 ms |
| Business-aware policy | PROMOTE | REJECT | PROMOTE |

![Business reliability benchmark](docs/screenshots/02-business-benchmark.png)

The benchmark compares decisions based on different validation signals in isolated Docker containers. The progressive checkout and Argo Rollouts experiments are separate validations.

## Technology stack

| Layer | Technology |
|---|---|
| Application | Python 3.12, FastAPI, HTTPX |
| Containerization | Docker, Docker Compose |
| Orchestration | Kubernetes, Kind |
| Continuous integration | GitHub Actions, GHCR |
| GitOps and progressive delivery | Argo CD, Argo Rollouts |
| Monitoring and tracing | Prometheus, Grafana, OpenTelemetry, Jaeger |
| Testing and host | Python unittest, CentOS Stream 9 |

## Quick start — local application

Prerequisites: Python 3.12, Docker and Docker Compose. The full Kubernetes demonstration additionally requires kubectl, Kind, Argo Rollouts, Argo CD, Jaeger and the locally configured gate/port-forwards.

Run the unit tests:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Start the basic four-service application:

```bash
docker compose up -d --build
curl -X POST http://127.0.0.1:8003/checkout \
  -H 'Content-Type: application/json' \
  -d '{"product_id":"LAPTOP","quantity":2}'
```

Once finished:

```bash
docker compose down
```

### Reproduce the standalone benchmark

```bash
docker build --build-arg SERVICE=payments -t deployshield/payments:1.1.0 .
python benchmarks/compare_validation.py
```

The benchmark runs isolated temporary containers for the three payment versions and writes its results to `benchmarks/validation-results.json`. Running it again replaces the recorded local results with the new run. The full progressive delivery experiment requires additional local Kubernetes and tracing setup; its YAML and JSON manifests are provided, but the full setup is not yet packaged as a one-command installer.

## Repository layout

| Directory | Purpose |
|---|---|
| `services/` | FastAPI microservices and tracing instrumentation |
| `engine/` | Synthetic probes, dependency discovery, impact and release decisions |
| `k8s/` | Base and isolated canary workloads |
| `gitops/` | Progressive delivery and analysis configuration |
| `observability/` | Metrics and dashboard provisioning |
| `infrastructure/` | Manifest generation |
| `benchmarks/` | Reproducible comparative benchmark and recorded results |
| `tests/` | Automated reliability unit tests |
| `docs/` | Engineering documentation and visual evidence |

## Documentation and evidence

- [Visual evidence gallery](docs/screenshots/README.md)
- [Successful GitHub Actions run](https://github.com/BushraMustafvi/DeployShield/actions/runs/51258122425)
- [Final engineering validation](docs/final-validation.md)
- [Reliability experiments](docs/reliability-experiments.md)
- [Deployment results](docs/deployment-results.md)
- [Benchmark results (JSON)](benchmarks/validation-results.json)

## Limitations and next steps

DeployShield is a **local engineering prototype**, not a production-ready platform.

- Synthetic payments and no persistent transaction database.
- Historical gateway traces estimate dependency impact.
- Shared-dependency failures are inferred.
- The gate currently runs on the host VM and local endpoints require configuration.
- Replica-based canary allocation and isolated validation paths, not precise production traffic weighting.
- Small experimental samples; unit tests mock the probe and trace interfaces rather than running live Kubernetes.
- Future work: package the full lab setup, deploy the gate in-cluster, strengthen integration testing and connect immutable published images to GitOps.

# Shopping Cart: End-to-End DevOps Pipeline

A containerized Flask shopping cart API with automated testing, security scanning, deployment to AWS, HTTPS and monitoring.

## Architecture

```mermaid
flowchart LR
    Dev[Developer] -->|git push| GH[GitHub Actions]
    GH -->|push image| DH[Docker Hub]
    GH -->|deploy over SSH| EC2
    DH -->|pull image| EC2
    User -->|HTTPS| Nginx
    subgraph EC2[AWS EC2 with Docker Compose]
        Nginx --> API[Flask API]
        API --> DB[(PostgreSQL)]
        Prom[Prometheus] -->|scrapes /metrics| API
        Graf[Grafana] --> Prom
    end
```

## Tech stack

Python, Flask, PostgreSQL, Docker Compose, GitHub Actions, Pytest, Bandit, pip-audit, Trivy, Nginx, Let's Encrypt, AWS EC2, Terraform, Prometheus, Grafana

## CI/CD pipeline

1. **Test:** unit tests, static security scan and dependency audit
2. **Build and push:** build the image, scan it with Trivy, push to Docker Hub
3. **Deploy:** update the EC2 server with Docker Compose and run a health check

## Security

- Pipeline stops on fixable high or critical image vulnerabilities
- App container runs as a non-root user
- Deployment secrets are stored in GitHub Actions secrets
- `/metrics` is blocked publicly; Grafana is reachable only through an SSH tunnel

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | App and database status |
| GET | `/products` | List products |
| GET | `/cart/<user_id>` | View a cart |
| POST | `/cart/<user_id>/items` | Add an item |
| DELETE | `/cart/<user_id>/items/<product_id>` | Remove an item |

## Infrastructure as code

The `terraform/` folder creates a security group and an EC2 instance with Docker. It was used to build a separate test environment; the live server was set up manually.

## Run the tests

    pip install -r requirements-dev.txt
    pytest -v

## Live demo

[Open the shopping cart dashboard](https://35-154-133-154.sslip.io)

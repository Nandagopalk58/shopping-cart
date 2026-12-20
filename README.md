# Shopping Cart: Automated CI/CD and Cloud Deployment

A containerized shopping cart API (Flask) with a fully automated pipeline:
test, security scan, image build, registry push, and deploy to AWS EC2.

## Run locally

    python -m venv .venv && .venv\Scripts\activate    # Windows
    pip install -r requirements-dev.txt
    pytest
    docker compose up --build
    curl http://localhost:5000/health

## API

| Method | Path | Purpose |
|---|---|---|
| GET | /health | Liveness check |
| GET | /products | List products |
| GET | /cart/<user> | View cart with total |
| POST | /cart/<user>/items | Add `{"product_id": 1, "quantity": 2}` |
| DELETE | /cart/<user>/items/<product_id> | Remove item |

## GitHub secrets required

DOCKERHUB_USERNAME, DOCKERHUB_TOKEN, EC2_HOST, EC2_USER, EC2_SSH_KEY

## Roadmap

1. App, tests, Dockerfile, CI (this repo)
2. Push image to Docker Hub
3. AWS EC2 with Docker, automated SSH deploy
4. PostgreSQL via docker-compose (persistent carts)
5. Nginx reverse proxy + HTTPS (Let's Encrypt)
6. Prometheus + Grafana monitoring
7. Infrastructure as Code (Terraform)

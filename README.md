# Autoscaling API (FastAPI + Kubernetes + HPA)

A production-style demo that shows:
- Containerized FastAPI app
- Kubernetes deployment with Nginx Ingress
- Horizontal Pod Autoscaler (HPA) scaling based on CPU
- CI/CD with GitHub Actions
- k6 load testing

## 1) Local dev
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r app/requirements.txt
uvicorn app.main:app --reload
# open http://localhost:8000/health
```

## 2) Build & run Docker
```bash
docker build -t autoscaling-api:local .
docker run -p 8080:8080 --env DATABASE_URL="sqlite:////app/app.db" autoscaling-api:local
```

## 3) Kubernetes (assumes Nginx Ingress + metrics-server installed)
```bash
kubectl apply -f k8s/namespace.yaml
# create db secret
# kubectl apply -f k8s/secret.yaml (copy from secret.template.yaml)

kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
kubectl apply -f k8s/hpa.yaml
```

### Notes
- Replace the image in `k8s/deployment.yaml` with your container registry path.
- Provide a `DATABASE_URL` via Secret for Postgres in production. Defaults to SQLite if not set.

## 4) Load test with k6
```bash
# install k6, then:
k6 run k6/load.js --env BASE_URL=http://<your-lb-hostname>
```

## 5) Metrics (Prometheus/Grafana)
Install via Helm (example):
```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add grafana https://grafana.github.io/helm-charts
helm install kube-prometheus prometheus-community/kube-prometheus-stack -n monitoring --create-namespace
# Port-forward Grafana or expose via Ingress
kubectl -n monitoring get pods
```

## 6) CI/CD
- Push main to trigger `build-and-deploy` action.
- Save cluster credentials in repo secret `KUBECONFIG_CONTENT` (base64 or plain text kubeconfig).

## Endpoints
- `GET /health`
- `GET /users`
- `POST /users` (JSON: `{ "name": "...", "email": "..." }`)

## Next Steps (to impress recruiters)
- Add Redis caching for `/users`
- Add second microservice (e.g., analytics) communicating via internal service
- Record metrics: p99 latency, peak RPM, autoscaling speed
- Write a short blog post and include Grafana dashboard screenshots

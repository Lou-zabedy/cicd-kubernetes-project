# Task Manager API - CI/CD with GitHub Actions, Docker and Kubernetes

Flask REST API deployed through an automated pipeline: GitHub -> CI (lint, test, build, Trivy scan) -> GHCR -> CD -> Kubernetes.

## Endpoints
| Method | Path | Description |
|---|---|---|
| GET | /health | Liveness/readiness check |
| GET | /version | Running version and environment |
| GET | /tasks | List tasks |
| POST | /tasks | Create task `{"title": "..."}` |
| GET | /tasks/{id} | Get one task |
| DELETE | /tasks/{id} | Delete task |

## Run locally
```bash
pip install -r requirements-dev.txt
pytest && flake8 app tests
python -m app.main            # http://localhost:5000
```

## Run with Docker
```bash
docker build --build-arg APP_VERSION=1.0.0 -t taskapi:1.0.0 .
docker run -p 5000:5000 taskapi:1.0.0
curl localhost:5000/version
```

## Pipeline
- **ci.yml** - on PRs and pushes to `develop`/`main`: lint -> tests -> Docker build + Trivy scan. On push to `main` only (and only if all previous jobs pass) it publishes `ghcr.io/<owner>/<repo>:vX.Y.Z` and `:sha-<commit>`.
- **cd.yml** - after CI succeeds on `main`: applies ConfigMap/Service/Secret, deploys the new image, waits for rollout, checks `/version`, rolls back automatically on failure.
- Version comes from the `VERSION` file. Bump it in every release PR (images are immutable per version).

## Kubernetes setup (local, kind example)
```bash
kind create cluster --name cicd
# Register a self-hosted runner: repo -> Settings -> Actions -> Runners -> New self-hosted runner
# (install kubectl on that machine)
base64 -w0 ~/.kube/config     # paste into the KUBE_CONFIG_B64 secret
```
Repository secrets required: `KUBE_CONFIG_B64`, `APP_API_KEY`.
After the first publish, set the GHCR package visibility to **public** (or add an imagePullSecret).
Access the app: `kubectl port-forward svc/taskapi 8080:80` then `curl localhost:8080/version`.

## Useful commands
```bash
kubectl get pods,svc,deploy
kubectl rollout status deployment/taskapi
kubectl rollout history deployment/taskapi
kubectl rollout undo deployment/taskapi
kubectl describe pod <pod>; kubectl logs <pod>
```

## Release plan
1. **v1.0.0** - this baseline: PR `feature/initial` -> `develop` -> `main`.
2. **v1.1.0** - branch `feature/task-completion`: add `PATCH /tasks/<id>` (mark done) + test, set VERSION=1.1.0, PR -> main, watch rolling update.
3. **Failing CI demo** - push a branch with a broken assertion, show red run, no publish/deploy, then fix.
4. **v1.2.0** - document a bug (e.g. whitespace-only title or list ordering), fix it, update the test, VERSION=1.2.0.

Capture for each release: `git log --oneline`, workflow run link, image tag in GHCR, `kubectl rollout status`, and `/version` output into `docs/evidence/`.

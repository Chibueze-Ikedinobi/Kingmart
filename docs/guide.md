# KingMart | Original lab guide

> Supplied teaching guide retained for attribution and future exercises. The current API reference and verified results are in the repository README and docs/verification.md. This guide's deployment drills remain unverified. Legacy bare-product order commands continue to work.

A personal DevOps lab for a fictional store. Work through one lab at a time. Each lab ends with evidence to collect. The supplied files are starter material. Add your own decisions, measurements and changes before presenting this as a portfolio. Use only fake orders. The teaching server has no authentication and must stay local.

## 1 · Prepare Ubuntu

Windows users with a supported PC can open PowerShell as administrator and run `wsl --install -d Ubuntu`. Restart if prompted. Open Ubuntu, choose a Linux username and password, then check `wsl -l -v` in PowerShell. Look for version 2. See [Microsoft WSL setup](https://learn.microsoft.com/en-us/windows/wsl/install). Native Ubuntu users can skip this.

Run all remaining commands in Ubuntu. A command starting with sudo asks for the Linux password. It stays invisible as you type.

```bash
sudo apt update
sudo apt install -y git curl python3 unzip
mkdir -p ~/projects
cd ~/projects
```

Download kingmart.zip. On Windows, replace YOUR_USER below with your Windows profile folder. Type the first few letters and press Tab to complete paths. On native Ubuntu use ~/Downloads/kingmart.zip instead.

```bash
unzip "/mnt/c/Users/YOUR_USER/Downloads/kingmart.zip"
cd ~/projects/kingmart
ls -a
python3 --version
```

Keep the project in the Linux home directory. You should see .github, app.py, compose.yaml, Dockerfile, infra, k8s and ops. Start each new terminal with `cd ~/projects/kingmart`.

## 2 · Learn the application before automating it

Read app.py with `less app.py` and press q to leave. Look for the product prices in cents, the order database and the health endpoint.

```bash
python3 -m unittest -v
python3 app.py
```

Expect the current automated suite to pass (see docs/verification.md for the verified count). The server occupies this terminal. Open http://localhost:8080 in a browser. In a second Ubuntu terminal run these commands individually.

```bash
cd ~/projects/kingmart
curl -i http://localhost:8080/health
curl -i http://localhost:8080/products
curl -i -d Pen http://localhost:8080/orders
curl -i http://localhost:8080/orders
curl -i -d Banana http://localhost:8080/orders
```

Expect HTTP 200, 200, 201, 200 and 400. An unknown item should never create an order. Run the fourth command again to confirm. Stop the first server with Ctrl+C. Restart it and check that the Pen still exists. Stop it again. Save the results in docs/first-run.md. Explain the difference between HTTP 400 and HTTP 503.

## 3 · Package and run the shop

Choose one Docker installation. For personal learning on supported Windows systems use [Docker Desktop WSL integration](https://docs.docker.com/desktop/features/wsl/). Start Docker Desktop, select Linux containers and enable Ubuntu under Settings → Resources → WSL Integration. On native Ubuntu use [Docker Engine and the Compose plugin](https://docs.docker.com/engine/install/ubuntu/). Avoid installing a second engine inside an integrated WSL distribution. The commands below assume your account has Docker access. On native Linux follow the official permissions guidance. Docker group membership grants root-level privileges.

```bash
docker version
docker compose version
docker compose config
docker compose up -d --build --wait shop
docker compose ps
curl -fsS -d Notebook http://localhost:8080/orders
docker compose down
docker compose up -d --wait shop
curl -fsS http://localhost:8080/orders
```

Read Dockerfile from top to bottom. It starts with Python, creates a writable data directory and runs the app as a non-root user. Compose maps port 8080 to your laptop and stores orders in a named volume. The earlier Python run used a separate database under data/. Expect Notebook to survive container recreation. Avoid the -v option on down because it can delete volumes.

If the shop fails, run `docker compose logs --tail=50 shop`. If port 8080 is busy check whether the Python process is still open. If Docker cannot connect, start the engine and check WSL integration. Capture the healthy status and the persistence result.

## 4 · Publish your baseline and test every change

Create an empty public GitHub repository named kingmart-devops. Leave README, license and gitignore initialization unchecked. Set your Git identity if prompted, using your GitHub no-reply address for privacy. Use [GitHub authentication guidance](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/about-authentication-to-github) for HTTPS. Never paste tokens into source files or remote URLs.

```bash
git init -b main
git add .
git status --short
git diff --cached --stat
```

Review the staged paths. Stop if databases, keys, state files, personal details or credentials appear. Replace YOUR_HANDLE below.

```bash
git commit -m "Add KingMart lab baseline and CI checks"
git remote add origin https://github.com/YOUR_HANDLE/kingmart-devops.git
git push -u origin main
```

Open GitHub → Actions → KingMart CI. Expand each job step. The workflow tests Python, builds the image, starts a temporary container on GitHub and verifies orders. Your laptop remains separate. Deployment is manual in this lab. Use standard hosted runners for this public repository. No cloud account, paid runner or registry is required.

### Your first independent change

```bash
git switch -c feature/add-mug
nano test_app.py
```

Under the existing Pen price assertion add the following line at the same indentation. Save with Ctrl+O, Enter and exit with Ctrl+X.

```python
        self.assertEqual(self.read("/products")["Mug"], 899)
```

Run `python3 -m unittest -v`. Expect a missing Mug failure. Commit and push this test to your feature branch.

```bash
git add test_app.py
git commit -m "Define expected Mug price"
git push -u origin feature/add-mug
```

Open a pull request. Save the failed run link. Edit app.py and add `"Mug": 899` to PRODUCTS with a separating comma. Run the tests again.

```bash
python3 -m unittest -v
git add app.py
git commit -m "Add Mug to the catalog"
git push
```

Wait for green checks. Merge on GitHub, then run `git switch main && git pull --ff-only`. Save both CI links. Keep the existing v1 image for comparison.

## 5 · Release v2 and roll back a failure

```bash
RELEASE=v2 docker compose up -d --build --wait shop
curl -fsS http://localhost:8080/products
RELEASE=v2 FAIL_HEALTH=1 docker compose up -d shop
curl -i http://localhost:8080/health
docker compose logs --tail=15 shop
RELEASE=v1 docker compose up -d --no-build --wait shop
curl -fsS http://localhost:8080/health
curl -fsS http://localhost:8080/orders
```

Wait a few seconds after starting the faulty release before checking it. Expect 503, then a healthy v1 and the original Notebook. The injected fault changes the runtime configuration. This is a manual recovery drill. Write down the recovery time. For a stretch goal write a Bash script that waits for health, reverts to v1 on failure and exits nonzero after a failed release.

## 6 · Detect an outage

```bash
docker compose --profile monitor up -d --wait
curl -fsS http://localhost:8080/metrics
for i in {1..30}; do curl -fsS http://localhost:8080/products >/dev/null; sleep 1; done
```

Open http://localhost:9090/targets and confirm shop is UP. In the query screen graph `kingmart_requests_total` and `up{job="shop"}`. Metric scrapes and health checks also count as requests. Open http://localhost:9090/alerts.

```bash
date -u
docker compose stop shop
```

Wait about 35 seconds. Capture ShopUnreachable firing and note the time. Restore the service.

```bash
docker compose start shop
date -u
curl -fsS http://localhost:8080/health
```

Refresh the alerts page after the next scrape. Fill out docs/incident.md. Explain why this rule monitors metrics availability and could miss a broken checkout. Add an independent order test as a future improvement.

## 7 · Recover real test orders safely

Pause order submissions. Export a consistent SQLite snapshot from the Compose volume and restore to a fresh file. The original database stays intact.

```bash
mkdir -p backups restore
stamp=$(date +%s)
docker compose exec -T shop python -c "import sqlite3; sqlite3.connect('data/orders.db').backup(sqlite3.connect('/tmp/shop.db'))"
docker compose cp shop:/tmp/shop.db "backups/$stamp.db"
time python3 ops/recover.py "backups/$stamp.db" "restore/$stamp.db"
docker compose --profile monitor down
DB_PATH="restore/$stamp.db" python3 app.py
```

In another terminal run `curl -fsS http://localhost:8080/orders`. Compare with the pre-drill list and stop Python with Ctrl+C. Record elapsed time and order count. This tests local restoration. A lost laptop would also lose these copies.

## 8 · Practise infrastructure as code

Install [OpenTofu](https://opentofu.org/docs/intro/install/) for Linux and run `tofu version`. Ensure `docker image inspect kingmart:v1` succeeds. If missing, rebuild with `docker build -t kingmart:v1 .` and record that it now contains your current source. This exercise creates an isolated local Docker network and a preview container. It uses no AWS resources.

```bash
cd ~/projects/kingmart/infra
tofu init
tofu fmt
tofu validate
tofu plan
tofu apply
curl -fsS http://localhost:8082/products
tofu plan
```

Review the proposed resources before confirming. Expect a network and container, then no changes on the second plan. If the Docker provider cannot connect, check `docker context inspect` and the local socket used by your engine. After recording evidence, review `tofu plan -destroy` and run `tofu destroy` only for these disposable preview resources. Keep the dependency lock file. Never publish state.

```bash
cd ~/projects/kingmart
sudo apt install -y ansible
ansible-playbook ops/site.yml
ansible-playbook ops/site.yml
docker compose up -d --wait shop
./data/operations/check
docker compose down
```

The playbook installs a health check under the project directory. Look for changed=0 on the second run. Explain why a repeatable configuration matters when managing multiple hosts.

## 9 · Run two replicas on Kubernetes

Install [kind](https://kind.sigs.k8s.io/docs/user/quick-start/) and [kubectl](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/) inside Ubuntu. Choose Linux amd64 for an x86-64 PC. Keep Docker running. This lab uses only the stateless catalog because separate SQLite files in two pods would produce inconsistent order histories.

```bash
kind create cluster --name kingmart
kubectl config current-context
kind load docker-image kingmart:v1 --name kingmart
kubectl --context kind-kingmart apply -f k8s/
kubectl --context kind-kingmart rollout status deployment/shop --timeout=120s
kubectl --context kind-kingmart get pods
kubectl --context kind-kingmart port-forward service/shop 8081:80
```

Visit http://localhost:8081/products. Stop port forwarding with Ctrl+C. Confirm two pods are ready before the next drill.

```bash
pod=$(kubectl --context kind-kingmart get pods -l app=shop -o jsonpath='{.items[0].metadata.name}')
kubectl --context kind-kingmart delete pod "$pod"
kubectl --context kind-kingmart get pods -w
```

Press Ctrl+C once two pods are ready again. Compare pod names. Explain how the Deployment restored the desired count. For a bad rollout drill run these lines individually.

```bash
kubectl --context kind-kingmart set env deployment/shop FAIL_HEALTH=1
kubectl --context kind-kingmart rollout status deployment/shop --timeout=30s
kubectl --context kind-kingmart get pods
kubectl --context kind-kingmart rollout undo deployment/shop
kubectl --context kind-kingmart rollout status deployment/shop
```

The timeout is expected. Readiness should keep the broken replica out of service. Capture the two ready pods and the unready replacement. For ImagePullBackOff verify the local image tag and repeat kind load. When finished with this disposable cluster, use `kind delete cluster --name kingmart`. This removes everything inside it.

## 10 · Make the portfolio yours

1. Replace this guide as the repository landing page with your own one-page case study. Keep the original in docs/guide.md. State the project is a personal simulation and credit the supplied scaffold.
2. Draw the actual deployment path. Label GitHub's temporary runner, the manual local release, the persistent volume and the separate Kubernetes lab.
3. Include the failed and fixed pull request, a redacted alert screenshot, measured recovery time, restore evidence and a before/after pod list. Report only tests you performed.
4. Choose one improvement and implement it in a new branch. Good options include a health-based rollback script, a Grafana dashboard or a GitOps exercise using [Argo CD](https://argo-cd.readthedocs.io/en/stable/getting_started/). For GitOps use the k8s path, your own public repository and a disposable cluster with the image preloaded. Change replicas through Git and verify synchronization.
5. Record a three-minute walkthrough. Show a working shop, induce one failure, diagnose it, recover it and explain one limitation. Review screenshots and terminal history for personal details.
6. Clone your repository into a clean directory and follow your own instructions. Fix any missing steps before pinning the repository on GitHub.

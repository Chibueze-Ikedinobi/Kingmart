# Engineering Challenges, Troubleshooting and Lessons Learned

This document describes technical challenges, operational
observations and controlled failure exercises encountered
during the implementation and validation of KingMart.

## 1. Docker Environment Integration with Ubuntu WSL2

### Problem

During the initial containerisation phase, Docker commands
were unavailable within the Ubuntu WSL environment.

Running:

```bash
docker --version
```

returned:

```text
Command 'docker' not found
```

### Investigation

I needed to establish whether the issue was caused by a
missing Docker client or an unavailable container runtime.

I installed Docker Desktop and established Docker
connectivity from Ubuntu WSL2.

I then checked the client, Compose plugin and Docker daemon
using:

```bash
docker --version
docker compose version
docker info
```

### Resolution

I executed the Docker hello-world container to verify
communication between the client and the Docker daemon,
image retrieval and container execution.

```bash
docker run --rm hello-world
```

The container executed successfully.

### Engineering observation

The presence of the Docker CLI alone does not establish
that the container runtime is available.

A functional container environment requires successful
communication between the client and daemon, together
with working image retrieval and container execution.

### Lessons learned

- Validate the environment before investigating application errors.
- Distinguish client availability from daemon connectivity.
- Use small diagnostic containers to isolate platform issues.
- Confirm runtime connectivity before attempting application builds.

---

## 2. GitHub Actions Dependency Compatibility

### Problem

During the initial cross-repository integration pipeline,
GitHub Actions reported a Node.js 20 deprecation warning
associated with actions/upload-artifact@v4.

Although the pipeline completed successfully, the warning
identified a workflow dependency requiring maintenance.

### Investigation

I inspected the workflow execution using:

```bash
gh run list
gh run view 52279343949
```

The integration job passed and produced the expected
validation artifact.

The issue was therefore related to action runtime
compatibility rather than application functionality.

### Resolution

I upgraded the upload-artifact action to a version
compatible with Node.js 24.

The workflow change was committed and pushed, triggering
another integration pipeline execution.

```bash
gh run watch 52285591191
gh run view 52285591191
```

### Result

- Initial integration job: 41 seconds.
- Updated integration job: 44 seconds.
- Both executions completed successfully.
- Validation artifacts were generated.
- The previous deprecation warning was absent from the
  updated run summary.

### Lessons learned

A successful CI pipeline does not necessarily mean every
workflow dependency is healthy or maintainable.

Deprecation warnings should be investigated proactively
rather than ignored until they become blocking failures.

Workflow dependency changes should be followed by
automated regression and integration validation.

### Evidence

- [Initial workflow](https://github.com/Chibueze-Ikedinobi/KingMart-CICD/actions/runs/52279343949)
- [Updated workflow](https://github.com/Chibueze-Ikedinobi/KingMart-CICD/actions/runs/52285591191)

---

## 3. Kubernetes Context and Environment Validation

### Problem

After creating the local Kubernetes cluster, the cluster
context name was initially entered as a standalone
terminal command.

```text
kind-kingmart-lab: command not found
```

### Investigation

I verified the available clusters and active Kubernetes
context using:

```bash
kind get clusters
kubectl config current-context
```

I then explicitly queried the intended cluster:

```bash
kubectl --context kind-kingmart-lab get nodes -o wide
```

The control-plane node reported Ready.

### Resolution

Subsequent Kubernetes operations explicitly targeted
the intended context and application namespace.

This established that the cluster was operational and
the earlier error was related to command usage rather
than cluster availability.

### Lessons learned

- A Kubernetes context identifies a cluster configuration.
- Context names are not executable terminal commands.
- Verify the active cluster before deployment operations.
- Explicit context and namespace selection reduces the
  risk of applying changes to unintended environments.

---

## 4. Kubernetes Rollback and Configuration Consistency

### Scenario

A controlled rolling update was performed to change
the KingMart application version from v1 to v2.

Following the rollout, the application health endpoint
confirmed that version v2 was running.

A rollback was then executed:

```bash
kubectl --context kind-kingmart-lab \
-n kingmart-lab rollout undo deployment/shop
```

### Technical observation

Kubernetes reported that the deployment had previously
been managed using kubectl apply.

It warned that rolling back would not update the
last-applied-configuration annotation.

### Investigation

I examined deployment revision history and verified
the rollback status.

```bash
kubectl --context kind-kingmart-lab \
-n kingmart-lab rollout history deployment/shop
```

```bash
kubectl --context kind-kingmart-lab \
-n kingmart-lab rollout status deployment/shop
```

The application health endpoint subsequently reported
version v1.

### Result

The application rollback completed successfully.

However, the warning identified a potential configuration
consistency issue when imperative rollout commands are
combined with declarative manifest management.

### Engineering decision

For a consistently declarative release process, the
desired application version should be maintained in
version-controlled manifests.

Following an emergency rollback, the repository
configuration and live deployment should be reconciled
before the next deployment.

This is also a motivation for introducing GitOps.

### Lessons learned

- Successful rollback does not automatically guarantee
  configuration consistency.
- Desired configuration and live application state
  must remain aligned.
- Verify both rollout status and application behaviour.
- Maintain deployment manifests as the source of truth.

---

## 5. Terraform Provisioning and Configuration Drift

### Scenario

Terraform was used to provision a dedicated Docker network
and KingMart preview container.

The initial execution plan identified two resources
to create.

```text
Plan: 2 to add, 0 to change, 0 to destroy.
```

### Implementation

The execution plan was saved before applying changes.

```bash
terraform plan -out=kingmart.tfplan
terraform apply kingmart.tfplan
```

Infrastructure resources and application connectivity
were subsequently verified.

### Technical observation

A successful terraform apply is only one part of
infrastructure validation.

A subsequent plan was executed to determine whether
the actual infrastructure matched the declared
configuration.

The subsequent plan reported no changes.

### Controlled cleanup

The Terraform-managed resources were later destroyed
as part of a controlled infrastructure lifecycle
exercise.

Other Docker workloads were not part of this Terraform
configuration.

### Lessons learned

- Review infrastructure plans before applying changes.
- Maintain Terraform state separately from source code.
- Use repeated plans to identify unexpected changes.
- Understand the scope of resources managed by Terraform.
- Verify that infrastructure cleanup does not affect
  unrelated application environments.

---

## 6. Ansible Inventory and Configuration Idempotency

### Problem

During local Ansible execution, the following warnings
were observed:

```text
No inventory was parsed, only implicit localhost is available
```

```text
provided hosts list is empty, only localhost is available
```

The playbook was intended to configure the local
operational environment.

### Investigation

I examined the play recap to establish whether the
warnings were blocking configuration execution.

The initial execution completed with:

```text
ok=2 changed=2 unreachable=0 failed=0
```

The second execution completed with:

```text
ok=2 changed=0 unreachable=0 failed=0
```

The generated health-check command also returned a
successful application health response.

### Engineering observation

Although the local playbook completed successfully,
implicit inventory behaviour is less explicit than
maintaining a defined inventory configuration.

An explicit localhost inventory makes the intended
execution target clearer and improves repeatability.

The second execution demonstrated that the configuration
tasks were idempotent.

### Lessons learned

- Distinguish configuration warnings from task failures.
- Use explicit inventory definitions where possible.
- Review changed, failed and unreachable task counts.
- Validate automation by executing it more than once.
- Idempotency reduces unnecessary configuration changes.

---

## 7. Application Availability Incident and Prometheus Alerting

### Scenario

A controlled availability incident was introduced to
evaluate whether monitoring could detect application
failure and recovery.

Under normal conditions, Prometheus reported:

```text
up=1
```

The baseline recorded 310 requests and zero application
errors, with no firing availability alert.

### Failure injection

The application container was intentionally stopped:

```bash
docker compose stop shop
```

The monitoring probe was executed following a waiting
period to allow Prometheus to evaluate the scrape target
and configured alert rule.

```bash
python3 ops/probe.py --expect-up 0
```

### Observed behaviour

Prometheus reported:

```text
up=0
```

The ShopUnreachable alert entered the firing state.

Application request and error metric queries returned no
active series.

### Technical interpretation

The disappearance of application metrics during an
outage should not be interpreted as zero errors or
healthy service operation.

An unavailable application cannot provide fresh
metrics to Prometheus.

Monitoring should therefore evaluate scrape availability
alongside application-level metrics.

### Resolution

The application container was restarted:

```bash
docker compose start shop
```

Monitoring was subsequently verified using:

```bash
python3 ops/probe.py --expect-up 1
```

### Result

- Application availability restored.
- Prometheus scraping resumed.
- Application metrics became available.
- ShopUnreachable alert cleared.
- No application errors recorded in the recovery sample.

The full exercise window was 3 minutes and 49 seconds,
including manual actions and verification.

### Lessons learned

- Missing telemetry requires investigation.
- Availability and application error rates are different signals.
- Recovery should include monitoring verification.
- Alert clearance is an important recovery indicator.
- Incident duration should not be confused with exercise duration.

---

## 8. Application Counter Reset Following Restart

### Observation

Before the controlled outage, the application reported:

```text
kingmart_requests_total 310
```

After restarting the application, the monitoring probe
reported a request counter of 28.

### Investigation

The application had successfully recovered and Prometheus
was collecting metrics again.

The lower counter value was consistent with the
application's process-local metric implementation.

Restarting the Python application reset its in-memory
request counters.

### Engineering implication

A decrease in a cumulative application counter following
a process restart does not necessarily indicate lost
business transactions.

Monitoring and business data have different persistence
requirements.

For operational analysis, counter reset behaviour needs to
be considered when calculating request rates.

### Lessons learned

- Understand the lifecycle of application metrics.
- Distinguish runtime telemetry from persistent business data.
- Use appropriate time-series queries when calculating rates.
- Validate application restarts independently of data persistence.

---

## 9. SQLite Backup Integrity and Data Recovery

### Scenario

Following the monitoring incident exercise, database
recoverability was evaluated separately.

A synthetic order was created through the application API.

The application returned:

```json
{"id": 1}
```

Retrieving orders returned:

```json
[[1, "Pen"]]
```

### Recovery procedure

The application container was stopped before copying
the SQLite database from its persistent storage.

Stopping the application prevented ongoing application
writes during the backup copy.

The database backup was then restored into a separate
destination using the recovery utility.

### Result

The recovery utility returned:

```text
Verified 1 orders in restore/orders-20261228-130837.db
```

After restarting the original application container,
the synthetic order remained available through the API.

### Engineering interpretation

The exercise verified the restore utility and the
persistence of the original application data.

The restored database was created separately.
It was not used to replace the live application database.

The successful restore therefore demonstrates backup
recoverability rather than a complete live failover.

### Lessons learned

- Creating a backup does not prove that it is recoverable.
- Backup integrity must be tested through restoration.
- Avoid overwriting live data during recovery validation.
- Verify application behaviour after service restart.
- Keep generated databases and backups outside Git.

---

## Overall Engineering Lessons

KingMart demonstrates that application reliability depends
on more than successful source code execution.

The engineering lifecycle requires:

- Repeatable application builds.
- Automated regression testing.
- Dependency lifecycle management.
- Declarative infrastructure configuration.
- Deployment verification and recovery procedures.
- Configuration consistency and idempotency.
- Availability monitoring and meaningful telemetry.
- Tested backup and restoration procedures.
- Supporting technical evidence.

These exercises were performed in a controlled local
environment. They provide practical experience with
engineering and operational processes without claiming
production-scale incidents or production availability.

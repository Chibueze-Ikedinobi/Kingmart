# Verification report — revised KingMart

Review date: 27 December 2026  
Runtime: Python 3.12.16 on Linux, using disposable databases and loopback sockets.

This report records checks performed on the revised ZIP source in the review environment. It does not claim that these checks ran on the author's own computer or GitHub Actions.

## Baseline and revised suite

- Original source: 4 automated tests passed before edits.
- Revised source: 30 automated tests passed (26 API, 4 recovery).
- Command: `python3 -m unittest -v`.
- Python compilation: `python3 -m compileall -q app.py test_app.py test_recover.py ops/recover.py` succeeded (recheck after extracting).

Coverage includes both order request formats, order IDs and reads, bad JSON and JSON shapes, invalid products, empty and oversized bodies, invalid/duplicate length, incomplete bodies, chunked framing rejection, invalid UTF-8, unsupported media, unknown routes, unsupported methods, HEAD, query strings, health failure and recovery, request/error counters, catalogue-only mode, database failure, persistence, concurrent writes, and SQLite restore safety. Body timeout handling is implemented but was not separately exercised.

## Independent local API smoke test

Executed against a separate `python3 app.py` process with a fresh temporary database:

| Request | Observed status | Observed result |
| --- | ---: | --- |
| GET /health | 200 | ok=true, version=v1 |
| GET /products | 200 | Notebook=499, Backpack=2999, Pen=125 |
| POST /orders (JSON Notebook) | 201 | id=1 |
| POST /orders (legacy Pen) | 201 | id=2 |
| POST /orders (legacy Banana) | 400 | unknown product |
| GET /orders | 200 | [[1, "Notebook"], [2, "Pen"]] |
| GET /metrics | 200 | 7 preceding requests, 0 server errors |
| GET /orders after stopping and restarting the Python process | 200 | Same two orders |

The request count includes the startup health check. HTTP 400 does not increment the server-error counter. The separate automated health test verified HTTP 503 and recovery to HTTP 200.

## Configuration status

Six YAML files were parsed successfully with PyYAML (seven YAML documents including the two Kubernetes resources). This is only a YAML syntax check, not validation against the target platforms' schemas.

Docker/Compose, Kubernetes, OpenTofu, Ansible, and Prometheus tools were not available in the review environment. The GitHub Actions workflow was not dispatched. No container, CI, monitoring, infrastructure, Kubernetes, or end-to-end Docker-volume recovery drill is represented as completed.

## Changes and residual limits

- Added JSON support, bounded request input, safer database connection management, consistent path parsing and HTTP errors without changing the existing order response format or legacy cURL requests.
- Expanded the existing tests and added recovery utility tests. Added a JSON smoke request to the existing CI workflow, retaining legacy smoke coverage.
- The SQLite recovery utility now validates arguments, rejects existing destinations and removes failed partial restores. Restore comparisons assume the source is not being modified during recovery.
- Preserved Docker, Compose, Kubernetes, OpenTofu, Ansible and Prometheus architecture. Monitoring detects scrape failure rather than comprehensive application health.
- Added safe ignore patterns and replaced the tutorial landing page with a portfolio README. The supplied guide is preserved for future exercises.
- No production authentication, traffic throttling or distributed persistence has been added. Health is not a database readiness probe.
- The source ZIP did not contain the author's separately created `docs/first-run.md`; preserve that file when updating an existing WSL checkout.

## Test output

See [automated test log](test-results.txt) for the recorded test run.

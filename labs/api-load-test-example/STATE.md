---
title: "API Load Test State"
description: "Current progress, recorded evidence, limitations and next actions for API Load Test."
type: "session-state"
scope: "labs/api-load-test-example"
tags: ["architecture-labs", "api", "load-testing", "dotnet", "sql-server", "k6", "observability", "state", "handoff"]
---

# Current state

**As of:** 2026-12-27 (repository and recorded evidence review)

**Status:** In progress; historical results need revalidation against the shared stack.

## Implemented

- .NET 10 API, SQL Server seed data, connection-pool and scan-versus-index k6 workloads.
- Request correlation, structured logs, OpenTelemetry metrics and optional OTLP export.
- Prometheus, Grafana, Collector and Seq now belong to `shared/observability` (ADR 0003).
- The scan comparison changes only the index; the query and workload remain equivalent.

## Recorded evidence

See [results](results/README.md) for the August 2-3, 2026 runs:

- Initial scan/index comparison: exploratory; repeat with corrected SqlClient rate normalization.
- OTLP overhead: three paired connection-pool runs per mode found no penalty distinguishable
  from run-to-run variation on that test machine.
- Telemetry volume: one valid run per index state; receiver spans per request were stable,
  but indexed requests exported fewer spans per request to Seq. Disk growth is exploratory.
- Historical correlation and investigation smoke checks are documented in [next steps](next-steps.md).
  No new runtime validation was performed during this review.

## Resume here

1. Read [AGENTS.md](AGENTS.md), [README.md](README.md), and [next steps](next-steps.md).
2. Revalidate lightweight metrics/logs/traces and dashboard queries against the shared stack.
3. Complete volume measurements for the connection-pool workload; repeat the index comparison
   with alternating order and record event counts, sampling, and comparable host conditions.
4. Finish sampling, independent backend outage, retention and analysis-runbook acceptance checks.

Do not run heavy k6 workloads or delete SQL/telemetry volumes without approval. Preserve
historical results; use a new dated record for revalidation.

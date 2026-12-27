---
title: "Distributed Application State"
description: "Current progress, recorded evidence, limitations and next actions for Distributed Application."
type: "session-state"
scope: "labs/distributed-app-example"
tags: ["architecture-labs", "distributed-systems", "dotnet", "python", "grpc", "rabbitmq", "redis", "observability", "state", "handoff"]
---

# Current state

**As of:** 2026-12-27 (repository and recorded evidence review)

**Status:** In progress; end-to-end migration revalidation pending.

## Implemented

- React dashboard, .NET 10 API gateway, Python gRPC inventory service and RabbitMQ worker.
- PostgreSQL catalog, Redis cache-aside reads and asynchronous checkout messages.
- Application instrumentation and a shared observability-network connection to the Collector,
  Prometheus, Grafana and Jaeger (ADR 0003).
- Required configuration comes from the environment; example credentials are local-only.
- Migration provenance is in [SOURCE.md](SOURCE.md); older development notes are historical.

## Evidence and limitations

The repository contains runnable Compose definitions and an exercise runbook. No post-migration
end-to-end acceptance record, automated load workload or measured performance comparison was
located. No application or infrastructure validation was run during this review.

## Resume here

1. Read [AGENTS.md](AGENTS.md), [README.md](README.md) and the [exercise runbook](doc/exercise-runbook.md).
2. Validate Compose and build the gateway; start the shared stack before the lab.
3. Seed the catalog, prove cache miss/hit, checkout and worker consumption; verify distributed
   traces, stored Prometheus names and Grafana panels. Capture a dated evidence record.
4. Exercise safe dependency failures, then define a controlled workload before performance tests.
5. Consider rate limiting and TLS termination only after the baseline works; these remain proposals.

Preserve existing database and telemetry volumes; do not deploy the local demo to production.

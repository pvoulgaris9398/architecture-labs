---
title: "Realtime Communication State"
description: "Current progress, recorded evidence, limitations and next actions for Realtime Communication."
type: "session-state"
scope: "labs/realtime-communication-lab"
tags: ["architecture-labs", "realtime", "websocket", "sse", "long-polling", "grpc", "benchmarking", "state", "handoff"]
---

# Current state

**As of:** 2026-12-27 (repository and recorded evidence review)

**Status:** In progress; transport pilot recorded, controlled comparison pending.

## Implemented

- Independent raw WebSocket, SSE, long-polling and native gRPC server-streaming samples.
- WebSocket/SSE bounded queues, replay and slow-client experiments; interactive React
  walkthrough for WebSocket, SSE and long polling. Native gRPC uses a console subscriber.
- Shared observability stack and transport-specific Prometheus/Grafana metrics.
- Benchmark harness supports WebSocket, SSE and long polling under the same HTTP publish
  workload. Native gRPC does not yet have a benchmark adapter.
- SignalR, RabbitMQ, Kafka, MQTT and separate reliability comparisons remain planned.

## Recorded evidence

The [August 9 transport pilot](benchmarks/results/2026-08-09-transport-mechanics-pilot.md)
contains two repetitions per profile with 20-second windows:

- Long polling used more CPU at the higher measured subscriber/rate combinations.
- SSE and WebSocket exhibited ordering violations at 100 messages/second; long polling did not.
  Concurrent server-side broadcast is a possible explanation, not proven transport causation.
- The pilot excludes native gRPC (added later) and is insufficient for settled conclusions.
  No runtime revalidation was performed during this review.

## Resume here

1. Read [AGENTS.md](AGENTS.md), [README.md](README.md) and the [benchmark guide](benchmarks/README.md).
2. Revalidate the existing transport smoke tests and stored Prometheus/dashboard queries.
3. Isolate publisher concurrency while holding rate, subscribers, payload and duration fixed;
   explain ordering before treating it as an inherent transport property.
4. Add the gRPC adapter under an explicit comparable workload contract before benchmarking it.
5. Run the longer comparison only with approval, at least five measured repetitions per
   profile, valid publish schedules and documented environment and limitations.

Do not run heavy tests or destructive cleanup without approval; preserve local raw evidence.

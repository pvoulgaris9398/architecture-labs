---
title: "Log Returns Range Query State"
description: "Current progress, recorded evidence, limitations and next actions for Log Returns Range Query."
type: "session-state"
scope: "labs/log-returns-range-query"
tags: ["architecture-labs", "sql-server", "rowstore", "columnstore", "benchmarking", "analytics", "state", "handoff"]
---

# Current state

**As of:** 2026-12-27 (repository and saved local evidence review)

**Status:** In progress; exploratory SQL Server results available.

## Implemented

- SQL Server 2025 deterministic dataset: 1,000 securities, 10,000 observations per asset.
- Rowstore versus ordered clustered columnstore, validated cumulative-return equivalence.
- Narrow lookup, long-history timing and plan diagnostics, and ordered-build-quality scenarios.
- Run/result tables retain history across dataset rebuilds; .NET 10 report tools generate
  Markdown summaries and SVG charts under ignored `results/local/` directories.
- Diagnostic SQL includes current activity, last actual execution plans and resource usage.

## Saved evidence

Local reports from September 1-2, 2026 (SQL Server 17.0.4065.4):

- Single-asset pilot: 180 samples, zero paired checksum mismatches; rowstore faster through
  7,500 observations, columnstore faster at 10,000 in this run.
- Ten-asset timing sweep: 1,800 samples, zero paired checksum mismatches; pooled rowstore median
  lower through 5,000 observations, columnstore lower at 7,500 and 10,000. Individual assets
  crossed over at different measured intervals.
- Ordered-build comparison: 1,800 samples, zero paired checksum mismatches. Full-order build
  took about 60 seconds versus 41 seconds for partial order; full order had lower pooled query
  medians at all ten tested range sizes and fewer candidate segments for several sampled assets.

These are warm-cache, single-asset, MAXDOP 1, run-specific findings, not a universal crossover
or production tuning recommendation. Host context and repeatability still need review. The
local summaries and database evidence must remain available for further analysis; no benchmark
was rerun during this review.

## Resume here

1. Read [AGENTS.md](AGENTS.md), [README.md](README.md) and the
   [measurement model](notes/sql-server-evaluation-axes.md).
2. Preserve existing local reports and SQL results; inspect the paired samples and diagnostics
   to explain per-asset crossover and segment elimination before claiming causation.
3. Repeat under controlled host conditions and capture software versions, plans, CPU, I/O,
   resource use and rowgroup quality. Then vary cache, concurrency or parallelism separately.
4. Defer other database engines and the historical Python baseline comparison until approved.

The full runner rebuilds the large dataset. Do not run it as a smoke test or delete volumes
without approval.

# SQL Server Log Returns Storage

See [STATE.md](STATE.md) for the current session handoff and recorded evidence.

Status: in progress

## Question

How does a clustered rowstore index compare with an ordered clustered columnstore index when
summing precomputed log returns over asset and date ranges?

The initial experiment changes only the storage/index type. Both tables contain the same generated
data and receive the same single-threaded queries. The benchmark reports timings, not a conclusion.

The deterministic dataset contains 1,000 securities with 10,000 Monday-through-Friday observations
each. Exchange holidays are deliberately out of scope. Each log return is derived from its simple
return with `LOG(1 + simple_return)`.

## Run

Copy `.env.example` to `.env`, then run:

```bash
docker compose up -d
./run.sh
```

The root runner executes the automated benchmark set. To run exactly one documented scenario, run
its local wrapper instead:

```bash
cd scenarios/long-asset-history/timing-baseline
./run.sh
```

The setup creates 10,000,000 rows in each table. Before benchmarking, `run.sh` verifies dataset
invariants and compares `PRODUCT(1 + simple_return) - 1` with `EXP(SUM(log_return)) - 1` for fixed
canonical ranges. A validation failure stops the run. It then runs warm-cache queries against both
tables, followed by a repeated sweep over increasingly long ranges for sampled individual assets. Stop the
container with `docker compose down`; add `--volumes` only if you intentionally want to delete the
lab database.

Each execution is retained in `dbo.ExperimentRun`; its correctness and benchmark rows are retained
in `dbo.ScenarioResult`. Dataset rebuilds preserve this result history. Inspect recent runs with:

```sql
SELECT run.started_at, run.status, result.*
FROM dbo.ExperimentRun run
JOIN dbo.ScenarioResult result ON result.run_id = run.run_id
ORDER BY run.started_at DESC, result.scenario_id, result.storage_type;
```

## Scenarios

- [`narrow-lookup`](scenarios/narrow-lookup/README.md): interactively compare one security over one
  calendar year in SSMS, including correctness values, I/O and timing statistics, and actual plans.
- [`long-asset-history`](scenarios/long-asset-history/README.md): measure repeated cumulative ranges
  from 21 through 10,000 observations across 10 individual assets in `timing-baseline`, with a
  separate `diagnostics` companion for actual plans and resource evidence.
- [`ordered-build-quality`](scenarios/ordered-build-quality/README.md): compare default best-effort
  ordering with a documented full-order `ONLINE = ON, MAXDOP = 1` columnstore build.

## Connect with sqlcmd

With the container running and `sqlcmd` installed on your host, connect through port `1435`:

```bash
sqlcmd -S localhost,1435 -U sa -d LogReturnsLab -C
```

Enter the password from `.env` when prompted. At the `sqlcmd` prompt, try:

```sql
SELECT COUNT(*) FROM dbo.ReturnsRowstore;
GO
EXIT
```

The earlier Python application-code comparison is retained in `notes/python-baseline/`. ClickHouse,
Snowflake, and dbt are possible later phases but are not implemented yet.

See [`notes/sql-server-evaluation-axes.md`](notes/sql-server-evaluation-axes.md) for the measurement
model, dataset and query dimensions, SQL Server telemetry guidance, and planned crossover analysis.

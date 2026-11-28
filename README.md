# Medallion SQL Parity — Lakehouse Migration Parity Gate

- **Project ID:** `P07` (Wave 2 — Associate Data Analyst)
- **Mapped JDs:** JD-08 (PwC Acceleration Center India — Data Analyst Associate)
- **Security Policy:** [SECURITY.md](./SECURITY.md)

## Executive Problem Statement
Legacy SQL-to-lakehouse (Bronze/Silver/Gold) migrations silently drop rows or drift on financial aggregates without automated parity gates.

## Architecture
FastAPI + Parameterized SQLite Row/Sum Parity Gate + React/TypeScript/Zod UI

```mermaid
flowchart LR
  UI["TypeScript + React + Zod UI"] -->|"/api (X-Role RBAC)"| API["FastAPI Python Backend"]
  API -->|"Parameterized SQLite CTEs & Windows"| SQL["Domain QA & Parity Engine"]
  API -->|"Live Public API + Circuit Breaker"| EXT["External FX / Weather Feed"]
```

## Quickstart
```bash
docker compose -f infra/docker-compose.yml up --build
```

## Measured `/evals` Benchmarks (`python -m pytest evals/ -v`)
| Metric | Measured Result |
|---|---|
| Golden Scenarios (`evals/golden_cases.json`) | `32 / 32` (`100.0%`) |
| Schema Adherence (Pydantic + Zod) | `100.0%` |
| Latency `p50` / `p95` | `8.84 ms` / `12.05 ms` |
| Upstream Fallback Recovery | `100.0%` |
| Static Checks | `ruff check` & `tsc --noEmit` passed (`0` errors) |

## Interview Case-Study Talking Points
Explain how partition-level row-count and sum-delta gates block broken medallion migrations before Gold tables reach Power BI.

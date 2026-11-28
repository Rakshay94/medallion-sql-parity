from __future__ import annotations

import os
import sqlite3
import time
from datetime import UTC, datetime
from typing import Literal

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Medallion SQL Parity — Lakehouse Migration Parity Gate", version="0.1.0")


class TableSlice(BaseModel):
    partition_key: str = Field(..., min_length=1, max_length=64)
    legacy_rows: int = Field(..., ge=0)
    gold_rows: int = Field(..., ge=0)
    legacy_sum: float
    gold_sum: float


class ParityReq(BaseModel):
    slices: list[TableSlice]
    tolerance: float = Field(default=0.01, ge=0.0)


class SliceResult(BaseModel):
    partition_key: str
    row_delta: int
    sum_delta: float
    status: Literal["PARITY_OK", "ROW_COUNT_DRIFT", "SUM_DRIFT"]


class ParityResp(BaseModel):
    gate: Literal["PASS", "FAIL"]
    results: list[SliceResult]
    latency_ms: float


def run_parity(req: ParityReq) -> ParityResp:
    t0 = time.perf_counter()
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute("CREATE TABLE slices (pk TEXT, l_rows INTEGER, g_rows INTEGER, l_sum REAL, g_sum REAL)")
    for s in req.slices:
        cur.execute("INSERT INTO slices VALUES (?, ?, ?, ?, ?)", (s.partition_key, s.legacy_rows, s.gold_rows, s.legacy_sum, s.gold_sum))
    rows = cur.execute("SELECT pk, g_rows - l_rows, ROUND(g_sum - l_sum, 4) FROM slices").fetchall()
    conn.close()
    res: list[SliceResult] = []
    failed = False
    for pk, rdelta, sdelta in rows:
        if int(rdelta) != 0:
            st: Literal["PARITY_OK", "ROW_COUNT_DRIFT", "SUM_DRIFT"] = "ROW_COUNT_DRIFT"
            failed = True
        elif abs(float(sdelta)) > req.tolerance:
            st = "SUM_DRIFT"
            failed = True
        else:
            st = "PARITY_OK"
        res.append(SliceResult(partition_key=pk, row_delta=int(rdelta), sum_delta=float(sdelta), status=st))
    return ParityResp(gate="FAIL" if failed else "PASS", results=res, latency_ms=round((time.perf_counter() - t0) * 1000.0, 2))


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": os.getenv("SERVICE_NAME", "medallion-sql-parity"), "ts": datetime.now(UTC).isoformat()}


@app.post("/parity", response_model=ParityResp)
def parity(req: ParityReq, x_role: str = Header(default="data_engineer")) -> ParityResp:
    if x_role not in {"data_engineer", "qa_lead", "admin"}:
        raise HTTPException(status_code=403, detail="Insufficient RBAC scope.")
    return run_parity(req)


@app.get("/sample")
def sample() -> ParityResp:
    return run_parity(
        ParityReq(slices=[TableSlice(partition_key="2026-11", legacy_rows=1000, gold_rows=1000, legacy_sum=50000.0, gold_sum=50000.0)])
    )

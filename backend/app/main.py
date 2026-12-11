from __future__ import annotations

import json
import os
import subprocess
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Allow importing verifier from workspace root
import sys

WS = Path(os.environ.get("工作区", "/workspace"))
if str(WS) not in sys.path:
    sys.path.insert(0, str(WS))
if str(WS / "verifier") not in sys.path:
    sys.path.insert(0, str(WS))

from verifier.compare import compare_all, compare_one  # type: ignore
from verifier.samples import SAMPLES, STAGES  # type: ignore
from verifier.semantics import compile_expr, eval_expr, run_code  # type: ignore

DATA = WS / "data-run"
DATA.mkdir(parents=True, exist_ok=True)
STATE_PATH = DATA / "verify_state.json"
BUDGET_MS = int(os.environ.get("核验耗时上限毫秒", "15000"))

app = FastAPI(title="stackproof")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_state() -> dict[str, Any]:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {
        "stages": STAGES,
        "last_compare": [],
        "last_compile": {"ok": False, "log": "尚未运行"},
        "last_deps": {"ok": False, "admitted": -1, "axioms": -1, "log": "尚未运行"},
        "last_regression": {"ok": False, "log": "尚未运行"},
        "counters": {"compare": 0, "compile": 0, "deps": 0, "regression": 0},
        "updated_at": None,
    }


def save_state(st: dict[str, Any]) -> None:
    st["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    STATE_PATH.write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")


@app.get("/api/health")
def health():
    return {"ok": True, "service": "stackproof", "budget_ms": BUDGET_MS}


@app.get("/api/stages")
def stages():
    return {"stages": load_state()["stages"]}


class EvalBody(BaseModel):
    sample_id: str | None = None
    expr: dict | None = None


@app.post("/api/evaluate/run")
def evaluate_run(body: EvalBody | None = None):
    t0 = time.time()
    st = load_state()
    if body and body.expr:
        rows = [compare_one({"id": body.sample_id or "custom", "tag": "custom", "expr": body.expr})]
    elif body and body.sample_id:
        sample = next((s for s in SAMPLES if s["id"] == body.sample_id), None)
        rows = [compare_one(sample)] if sample else []
    else:
        rows = compare_all()
    st["last_compare"] = rows
    st["counters"]["compare"] = st["counters"].get("compare", 0) + 1
    elapsed = int((time.time() - t0) * 1000)
    save_state(st)
    return {
        "ok": all(r["match"] for r in rows) if rows else False,
        "elapsed_ms": elapsed,
        "within_budget": elapsed <= BUDGET_MS,
        "rows": rows,
        "trace": rows[0]["code"] if rows else [],
    }


@app.post("/api/proof/compile")
def proof_compile():
    t0 = time.time()
    st = load_state()
    coq = WS / "coq"
    log = ""
    ok = False
    if (coq / "Makefile").exists():
        # Prefer host make/coqc when mounted; otherwise report guidance
        try:
            p = subprocess.run(
                ["make", "-C", str(coq), "Proof_Smoke.vo"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
            )
            log = (p.stdout or "") + (p.stderr or "")
            ok = p.returncode == 0
        except FileNotFoundError:
            log = "make/coqc 不可用：请在含 Coq 8.18 的环境运行定理编译"
            ok = False
        except subprocess.TimeoutExpired:
            log = "coqc 超时"
            ok = False
    else:
        log = "缺少 coq/Makefile"
    st["last_compile"] = {"ok": ok, "log": log[-4000:]}
    st["counters"]["compile"] = st["counters"].get("compile", 0) + 1
    elapsed = int((time.time() - t0) * 1000)
    save_state(st)
    return {"ok": ok, "elapsed_ms": elapsed, "within_budget": elapsed <= BUDGET_MS, "log": log[-4000:]}


@app.post("/api/proof/check-deps")
def proof_check_deps():
    t0 = time.time()
    st = load_state()
    coq = WS / "coq"
    admitted = 0
    axioms = 0
    log = ""
    for p in coq.glob("*.v"):
        text = p.read_text(encoding="utf-8", errors="replace")
        admitted += text.count("Admitted") + text.count("admit.")
        axioms += text.count("\nAxiom ") + text.count("\nParameter ")
    # Try coqchk on smoke if tools exist
    try:
        p = subprocess.run(
            ["coqchk", "-silent", "-o", "-R", str(coq), "Stackproof", "Stackproof.Proof_Smoke"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
        log = (p.stdout or "") + (p.stderr or "")
        tool_ok = p.returncode == 0
    except Exception as e:
        log = f"coqchk 未执行: {e}"
        tool_ok = False
    ok = tool_ok and admitted == 0 and axioms == 0
    st["last_deps"] = {"ok": ok, "admitted": admitted, "axioms": axioms, "log": log[-4000:]}
    st["counters"]["deps"] = st["counters"].get("deps", 0) + 1
    elapsed = int((time.time() - t0) * 1000)
    save_state(st)
    return {
        "ok": ok,
        "admitted": admitted,
        "axioms": axioms,
        "elapsed_ms": elapsed,
        "within_budget": elapsed <= BUDGET_MS,
        "log": log[-4000:],
    }


@app.post("/api/regression/run")
def regression_run():
    t0 = time.time()
    st = load_state()
    rows = compare_all()
    ok = all(r["match"] for r in rows if r["tag"] == "normal")
    log = f"normal_match={ok}; total={len(rows)}"
    st["last_regression"] = {"ok": ok, "log": log, "rows": rows}
    st["counters"]["regression"] = st["counters"].get("regression", 0) + 1
    elapsed = int((time.time() - t0) * 1000)
    save_state(st)
    return {"ok": ok, "elapsed_ms": elapsed, "within_budget": elapsed <= BUDGET_MS, "log": log, "rows": rows}


@app.get("/api/state")
def state():
    return load_state()


@app.post("/api/report/export")
def report_export():
    st = load_state()
    lines = [
        "stackproof 核验报告",
        f"更新时间: {st.get('updated_at')}",
        f"对拍次数: {st['counters'].get('compare', 0)}",
        f"定理编译: {'通过' if st['last_compile'].get('ok') else '未通过'}",
        f"依赖核查: admitted={st['last_deps'].get('admitted')} axioms={st['last_deps'].get('axioms')}",
        f"回归: {'通过' if st['last_regression'].get('ok') else '未通过'}",
        "对拍摘要:",
    ]
    for r in st.get("last_compare") or []:
        lines.append(
            f"- {r['id']} tag={r['tag']} match={r['match']} src={r['source']} vm={r['vm']}"
        )
    text = "\n".join(lines) + "\n"
    out = DATA / "last_report.txt"
    out.write_text(text, encoding="utf-8")
    return {"ok": True, "path": str(out), "text": text}


@app.post("/api/workspace/reload")
def reload_ws():
    st = load_state()
    st["stages"] = STAGES
    save_state(st)
    return {"ok": True, "stages": STAGES}

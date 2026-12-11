from __future__ import annotations
from .semantics import eval_expr, compile_expr, run_code
from .samples import SAMPLES


def compare_one(sample: dict) -> dict:
    src = eval_expr(sample["expr"])
    code = compile_expr(sample["expr"]) + ["HALT"]
    vm = run_code(code)
    match = (
        src.ok == vm.ok
        and src.fault == vm.fault
        and (not src.ok or src.value == vm.value)
    )
    return {
        "id": sample["id"],
        "tag": sample["tag"],
        "match": match,
        "source": {"ok": src.ok, "value": src.value, "fault": src.fault, "stack_depth": src.stack_depth},
        "vm": {"ok": vm.ok, "value": vm.value, "fault": vm.fault, "stack_depth": vm.stack_depth},
        "code": code,
    }


def compare_all() -> list[dict]:
    return [compare_one(s) for s in SAMPLES]

from __future__ import annotations
from dataclasses import dataclass
from typing import Any

Fault = str  # underflow|divzero|oob|merged


@dataclass
class Outcome:
    ok: bool
    value: int | None = None
    fault: Fault | None = None
    stack_depth: int = 0


# Policy knobs (feature tips must unify these with Coq + VM)
POLICY = {
    "unsigned_sub": "saturate",  # saturate | trap
    "div_zero": "trap",  # trap | zero
    "shift_wide": "clear",  # clear | mod32
    "scratch_oob": "trap",  # trap | zero
}


def usub(a: int, b: int) -> Outcome:
    if a < b:
        if POLICY["unsigned_sub"] == "saturate":
            return Outcome(True, 0, stack_depth=1)
        return Outcome(False, fault="underflow")
    return Outcome(True, a - b, stack_depth=1)


def udiv(a: int, b: int) -> Outcome:
    if b == 0:
        if POLICY["div_zero"] == "zero":
            return Outcome(True, 0, stack_depth=1)
        return Outcome(False, fault="divzero")
    return Outcome(True, a // b, stack_depth=1)


def ushl(a: int, c: int) -> int:
    if POLICY["shift_wide"] == "clear":
        return 0 if c >= 32 else (a << c) & 0xFFFFFFFF
    return (a << (c % 32)) & 0xFFFFFFFF


Bin = dict[str, Any]


def eval_expr(ex: Bin, env: dict[str, int] | None = None, cells: list[int] | None = None) -> Outcome:
    env = dict(env or {})
    cells = list(cells or [0] * 16)
    k = ex.get("k")
    if k == "num":
        return Outcome(True, int(ex["n"]), stack_depth=1)
    if k == "var":
        if ex["x"] not in env:
            return Outcome(False, fault="oob")
        return Outcome(True, env[ex["x"]], stack_depth=1)
    if k == "bin":
        left = eval_expr(ex["a"], env, cells)
        if not left.ok:
            return left
        right = eval_expr(ex["b"], env, cells)
        if not right.ok:
            return right
        a, b = left.value or 0, right.value or 0
        op = ex["op"]
        if op == "add":
            return Outcome(True, a + b, stack_depth=1)
        if op == "sub":
            return usub(a, b)
        if op == "mul":
            return Outcome(True, a * b, stack_depth=1)
        if op == "div":
            return udiv(a, b)
        if op == "shl":
            return Outcome(True, ushl(a, b), stack_depth=1)
        if op == "lt":
            return Outcome(True, 1 if a < b else 0, stack_depth=1)
        if op == "and":
            return Outcome(True, 1 if (a and b) else 0, stack_depth=1)
        return Outcome(False, fault="merged")
    if k == "if":
        c = eval_expr(ex["c"], env, cells)
        if not c.ok:
            return c
        return eval_expr(ex["t"] if c.value else ex["f"], env, cells)
    if k == "let":
        rhs = eval_expr(ex["rhs"], env, cells)
        if not rhs.ok:
            return rhs
        env2 = dict(env)
        env2[ex["x"]] = rhs.value or 0
        return eval_expr(ex["body"], env2, cells)
    return Outcome(False, fault="merged")


def compile_expr(ex: Bin) -> list[str]:
    k = ex.get("k")
    if k == "num":
        return [f"PUSH {ex['n']}"]
    if k == "bin":
        return compile_expr(ex["a"]) + compile_expr(ex["b"]) + [ex["op"].upper()]
    if k == "if":
        t = compile_expr(ex["t"])
        f = compile_expr(ex["f"])
        return compile_expr(ex["c"]) + [f"JZ {len(t)+1}"] + t + [f"JMP {len(f)}"] + f
    return ["HALT"]


def run_code(code: list[str], stack: list[int] | None = None) -> Outcome:
    st = list(stack or [])
    pc = 0
    steps = 0
    while pc < len(code) and steps < 10000:
        steps += 1
        ins = code[pc]
        if ins.startswith("PUSH "):
            st.append(int(ins.split()[1]))
            pc += 1
        elif ins == "ADD":
            b, a = st.pop(), st.pop()
            st.append(a + b)
            pc += 1
        elif ins == "SUB":
            b, a = st.pop(), st.pop()
            o = usub(a, b)
            if not o.ok:
                return o
            st.append(o.value or 0)
            pc += 1
        elif ins == "MUL":
            b, a = st.pop(), st.pop()
            st.append(a * b)
            pc += 1
        elif ins == "DIV":
            b, a = st.pop(), st.pop()
            o = udiv(a, b)
            if not o.ok:
                return o
            st.append(o.value or 0)
            pc += 1
        elif ins == "HALT":
            if not st:
                return Outcome(False, fault="oob")
            return Outcome(True, st[-1], stack_depth=len(st))
        elif ins.startswith("JZ "):
            off = int(ins.split()[1])
            v = st.pop()
            pc = pc + 1 + off if v == 0 else pc + 1
        elif ins.startswith("JMP "):
            pc = pc + 1 + int(ins.split()[1])
        else:
            pc += 1
    return Outcome(False, fault="merged")

from __future__ import annotations

SAMPLES = [
    {"id": "add_ok", "tag": "normal", "expr": {"k": "bin", "op": "add", "a": {"k": "num", "n": 1}, "b": {"k": "num", "n": 2}}},
    {"id": "sub_under", "tag": "conflict", "expr": {"k": "bin", "op": "add", "a": {"k": "bin", "op": "sub", "a": {"k": "num", "n": 3}, "b": {"k": "num", "n": 7}}, "b": {"k": "num", "n": 5}}},
    {"id": "div_zero_mul0", "tag": "conflict", "expr": {"k": "bin", "op": "mul", "a": {"k": "bin", "op": "div", "a": {"k": "num", "n": 10}, "b": {"k": "num", "n": 0}}, "b": {"k": "num", "n": 0}}},
    {"id": "nest_mul_sub", "tag": "normal", "expr": {"k": "bin", "op": "mul", "a": {"k": "bin", "op": "add", "a": {"k": "num", "n": 2}, "b": {"k": "num", "n": 3}}, "b": {"k": "bin", "op": "sub", "a": {"k": "num", "n": 9}, "b": {"k": "num", "n": 4}}}},
    {"id": "shift_wide", "tag": "conflict", "expr": {"k": "bin", "op": "shl", "a": {"k": "bin", "op": "shl", "a": {"k": "num", "n": 1}, "b": {"k": "num", "n": 20}}, "b": {"k": "num", "n": 16}}},
]

STAGES = [
    {"id": "const_fold", "title": "常量折叠", "status": "open"},
    {"id": "algebra", "title": "代数化简", "status": "open"},
    {"id": "shortcircuit", "title": "短路编译", "status": "open"},
    {"id": "let_bind", "title": "局部绑定", "status": "open"},
    {"id": "peephole", "title": "窥孔净化", "status": "open"},
    {"id": "shift", "title": "移位合并", "status": "open"},
    {"id": "deadbranch", "title": "死分支剪枝", "status": "open"},
    {"id": "commute", "title": "交换降深", "status": "open"},
    {"id": "const_prop", "title": "常量传播", "status": "open"},
    {"id": "cmp_neg", "title": "比较取反", "status": "open"},
    {"id": "cse", "title": "公共子式", "status": "open"},
    {"id": "repeat", "title": "定界循环", "status": "open"},
    {"id": "scratch", "title": "暂存槽隔离", "status": "open"},
    {"id": "pipeline", "title": "多遍串联", "status": "open"},
]

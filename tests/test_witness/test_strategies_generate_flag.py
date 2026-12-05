"""Parameters switched off in the contract review ("generate": false) are never drawn (bug found 2026-12-05:
the per-parameter flag was ignored, only the method-level flag was honoured)."""

import json
from pathlib import Path

from meta_real_eval.benchmarks.contracts import load_contract
from meta_real_eval.benchmarks.strategies import generate_scenarios

REVIEWED = Path(__file__).resolve().parents[2] / "config" / "extensions_protocol" / "contracts_v1" / "reviewed"


def _p(name, kind="positional", default=False, generate=True):
    return {"name": name, "kind": kind, "has_default": default, "default": [0] if default else None,
            "generate": generate, "type": {"t": "int"}, "hints": [1, 2], "constraints": {}}


def _contract(ctor, methods):
    return {"task": "T", "class_name": "K", "properties": [], "constructor": {"params": ctor},
            "methods": {m: {"generate": True, "kind": "method", "params": ps} for m, ps in methods.items()}}


def _passed(call, params, name):
    """Whether parameter `name` received a value in this call (positionally, by keyword or as *args)."""
    pos = [p["name"] for p in params if p["kind"] not in ("keyword_only", "varargs", "varkw")]
    if name in call["kwargs"]:
        return True
    kind = next(p["kind"] for p in params if p["name"] == name)
    if kind == "varargs":
        return len(call["args"]) > len(pos)
    return name in pos and len(call["args"]) > pos.index(name)


def _calls(scenarios, contract):
    """(call, params) for every constructor call and method call in the scenarios."""
    for s in scenarios:
        yield s["meta"]["ctor"], contract["constructor"]["params"]
        for c in s["meta"]["calls"]:
            yield c, contract["methods"][c["callable"]]["params"]


def test_switched_off_optional_parameters_are_never_passed_and_the_others_still_are():
    f = [_p("a"), _p("b", default=True, generate=False), _p("c", default=True)]
    ctor = [_p("x", default=True, generate=False), _p("y", "keyword_only", default=True, generate=False),
            _p("z", "keyword_only", default=True), _p("rest", "varargs", generate=False)]
    c = _contract(ctor, {"f": f})
    calls = list(_calls(generate_scenarios(c, 40, 3, 3), c))
    for name in ("b", "x", "y", "rest"):
        assert not any(_passed(call, ps, name) for call, ps in calls if any(p["name"] == name for p in ps))
    assert any(_passed(call, f, "a") for call, ps in calls if ps is f)
    assert any(_passed(call, f, "c") for call, ps in calls if ps is f)       # passed by keyword after b
    assert any(_passed(call, ctor, "z") for call, ps in calls if ps is ctor)


def test_a_required_switched_off_parameter_makes_the_callable_ungeneratable():
    c = _contract([_p("x")], {"f": [_p("a")], "g": [_p("a", generate=False)]})
    scenarios = generate_scenarios(c, 30, 3, 3)
    assert scenarios and all(call["callable"] == "f" for s in scenarios for call in s["meta"]["calls"])
    assert generate_scenarios(_contract([_p("x", generate=False)], {"f": [_p("a")]}), 10, 3, 3) == []


def test_contracts_without_the_flag_generate_exactly_as_before():
    c = _contract([_p("x", default=True)], {"f": [_p("a"), _p("b", default=True)]})
    bare = json.loads(json.dumps(c))
    for p in bare["constructor"]["params"] + bare["methods"]["f"]["params"]:
        del p["generate"]
    assert [s["steps"] for s in generate_scenarios(bare, 20, 5, 3)] == \
           [s["steps"] for s in generate_scenarios(c, 20, 5, 3)]


def test_reviewed_contracts_never_pass_a_switched_off_parameter():
    checked = set()
    for f in sorted(REVIEWED.glob("*.json")):
        c = load_contract(f)
        if not c["support"]["supported"]:
            continue
        off = {(m, p["name"]) for m, rec in [("__init__", c["constructor"])] + list(c["methods"].items())
               for p in rec["params"] if p.get("generate") is False and p["kind"] != "varkw"}
        if not off:
            continue
        for s in generate_scenarios(c, 120, 21, 6):
            for m, call in [("__init__", s["meta"]["ctor"])] + [(x["callable"], x) for x in s["meta"]["calls"]
                                                                 if x["callable"] in c["methods"]]:   # not properties
                params = c["constructor"]["params"] if m == "__init__" else c["methods"][m]["params"]
                for om, name in off:
                    assert not (om == m and _passed(call, params, name)), (f.stem, m, name)
        checked |= {f.stem}
    # the four contracts in which the review switched off a parameter that has a value strategy
    assert {"RCE_csn_snippet_54", "RCE_post_snippet_112", "RCE_post_snippet_227", "RCE_post_snippet_295"} <= checked

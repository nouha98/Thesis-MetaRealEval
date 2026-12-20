"""G5a (decisions 10.17 §11): the RQ5 repair loop with a fake model, and its static checks."""

import asyncio

import pytest

from meta_real_eval.repair import loop

BUGGY = "class C:\n    def f(self, x):\n        return x - 1\n"
FIXED = "class C:\n    def f(self, x):\n        return x + 1\n"
HALF = "class C:\n    def f(self, x):\n        return 1 if x == 0 else x - 1\n"
V_FILE = "import mod\n\ndef test_a():\n    assert mod.C().f(1) == 2\n\ndef test_b():\n    assert mod.C().f(0) == 1\n"


def fake_v(code):
    """Two V tests: FIXED passes both, HALF passes one, anything else none."""
    ok = {"a": code == FIXED, "b": code in (FIXED, HALF)}
    return [{"name": f"test_{t}", "validity": "valid_behavioural", "ref_exc_type": None, "passed": p,
             "outcome": "ordinary_pass" if p else "ordinary_fail", "exc_type": None,
             "stdout": "" if p else f"E       assert 0 == 2\n/tmp/x/y/test_mod.py:4: AssertionError\nCaptured stdout call\nnoise"}
            for t, p in ok.items()]


def make(script):
    """A fake model: `script(arm, call, messages) -> text | Exception`; records every request."""
    log = []

    async def ask(messages, arm, call):
        log.append((arm, call, messages))
        out = script(arm, call, messages)
        if isinstance(out, Exception):
            raise out
        return out, {"arm": arm, "call": call}

    async def run_v(code):
        return fake_v(code)
    return ask, run_v, log


def extract(text):
    return text.split("```python\n", 1)[1].split("```", 1)[0] if "```python\n" in text else None


def block(code):
    return f"```python\n{code}```"


FIRST = loop.first_prompt(BUGGY, V_FILE, loop.format_feedback(fake_v(BUGGY)))


def run(coro):
    return asyncio.run(coro)


def test_success_at_call_1_stops_both_arms_and_call_1_is_shared():
    ask, run_v, log = make(lambda a, c, m: block(FIXED))
    res = run(loop.run_unit(ask, run_v, extract, FIRST))
    assert len(log) == 1 and log[0][:2] == ("shared", 1)
    assert res["submission"]["A"] == res["submission"]["B"] == {"call": 1, "arm": "shared", "code": FIXED}


def test_iterative_repair_with_bounded_history():
    def script(arm, call, msgs):
        if arm == "A" and call == 3:
            return block(FIXED)
        return block(HALF if (arm, call) == ("A", 2) else BUGGY)
    ask, run_v, log = make(script)
    res = run(loop.run_unit(ask, run_v, extract, FIRST))
    assert res["submission"]["A"]["call"] == 3 and res["submission"]["A"]["code"] == FIXED
    assert res["submission"]["B"]["call"] == 1                 # nothing better than call 1: earliest on ties
    a3 = next(m for arm, c, m in log if (arm, c) == ("A", 3))
    assert len(a3) == 4                                         # system, first prompt, latest candidate, feedback
    assert a3[:2] == FIRST and a3[2] == {"role": "assistant", "content": "```python\n" + HALF.rstrip() + "\n```"}
    assert "Earlier attempts:\nattempt 1: 2 of 2 tests fail (test_a, test_b)" in a3[3]["content"]
    assert "1 of 2 tests fail." in a3[3]["content"] and loop.INSTRUCTION in a3[3]["content"]
    assert "Captured stdout" not in a3[3]["content"] and "/tmp/" not in a3[3]["content"]
    assert [c for arm, c, _ in log if arm == "B"] == [2, 3, 4, 5]


def test_invalid_output_uses_a_call_and_is_never_selected():
    ask, run_v, log = make(lambda a, c, m: "no code here" if c % 2 else block(HALF))
    res = run(loop.run_unit(ask, run_v, extract, FIRST))
    first = res["calls"][0]
    assert first["code"] is None and first["v"] == [] and not first["v_pass"]
    assert res["submission"]["B"]["call"] == 2 and res["submission"]["B"]["code"] == HALF
    a_after_invalid = next(m for arm, c, m in log if (arm, c) == ("A", 2))
    assert "no usable ```python block" in a_after_invalid[-1]["content"]


def test_budget_stop_and_no_submission():
    ask, run_v, log = make(lambda a, c, m: block(BUGGY))
    res = run(loop.run_unit(ask, run_v, extract, FIRST))
    assert len(log) == 9                                        # shared call 1 + 4 A + 4 B
    assert res["submission"]["A"]["call"] == 1                  # all 0 of 2: the earliest
    ask, run_v, _ = make(lambda a, c, m: "prose only")
    res = run(loop.run_unit(ask, run_v, extract, FIRST))
    assert res["submission"] == {"A": None, "B": None}


def test_context_overflow_stops_the_arm_and_counts_the_rest_as_used():
    def script(arm, call, msgs):
        return loop.ContextOverflow("too long") if (arm, call) == ("A", 3) else block(BUGGY)
    ask, run_v, log = make(script)
    res = run(loop.run_unit(ask, run_v, extract, FIRST))
    assert res["overflow"] == {"A": 3, "B": None}
    assert [c for arm, c, _ in log if arm == "A"] == [2, 3]
    ask, run_v, _ = make(lambda a, c, m: loop.ContextOverflow("too long"))
    res = run(loop.run_unit(ask, run_v, extract, FIRST))
    assert res["overflow"] == {"A": 1, "B": 1} and res["submission"] == {"A": None, "B": None}


def test_keyed_arm_order():
    ask, run_v, log = make(lambda a, c, m: block(BUGGY))
    run(loop.run_unit(ask, run_v, extract, FIRST, order=("B", "A")))
    arms = [arm for arm, _, _ in log]
    assert arms == ["shared"] + ["B"] * 4 + ["A"] * 4


def test_arm_c_samples_and_selection():
    ask, run_v, log = make(lambda a, c, m: block(FIXED if c == 4 else HALF))
    res = run(loop.run_c(ask, run_v, extract, loop.c_prompt("class C:\n    pass\n", V_FILE)))
    assert [c for _, c, _ in log] == [1, 2, 3, 4] and res["submission"]["C"]["call"] == 4
    assert all(m == log[0][2] for _, _, m in log)              # independent samples of one prompt


def test_prompts_carry_no_labels_and_seeds_are_keyed():
    a = loop.first_prompt(BUGGY, V_FILE, "fb")
    assert a == loop.first_prompt(BUGGY, V_FILE, "fb")
    text = repr(a)
    for label in ("operator", "llm_whole", "held_out", "discovery", "qwen", "gemma", "RCE_"):
        assert label not in text
    s = loop.request_seed("T/g", "m", 0, "A", 2)
    assert s != loop.request_seed("T/g", "m", 0, "B", 2) != loop.request_seed("T/g", "m", 1, "A", 2)
    assert 0 <= s < 2**31 and loop.request_seed("T/g", "m", 0, "A", 2, frozenset({s})) != s
    assert loop.SYSTEM == a[0]["content"] == loop.c_prompt("x", "y")[0]["content"]   # one system text for all arms


def test_feedback_limits_and_exception_types():
    exc = [{"name": "test_x", "validity": "valid_exception_oracle", "ref_exc_type": "builtins.TypeError",
            "outcome": "expected_exception", "exc_type": "builtins.KeyError", "passed": False, "stdout": "1 xfailed"},
           {"name": "test_y", "validity": "valid_exception_oracle", "ref_exc_type": "builtins.ValueError",
            "outcome": "unexpected_pass", "exc_type": None, "passed": False, "stdout": ""}]
    fb = loop.format_feedback(exc)
    assert "expects the exception builtins.TypeError, but builtins.KeyError was raised" in fb
    assert "expects the exception builtins.ValueError, but no exception was raised" in fb
    many = [{"name": f"test_{i:02d}", "validity": "valid_behavioural", "outcome": "ordinary_fail", "exc_type": None,
             "passed": False, "stdout": "E   " + "x" * 3000} for i in range(8)]
    fb = loop.format_feedback(many)
    assert fb.startswith("8 of 8 tests fail.") and fb.count("(fails) ---") == 4      # 4 x 2,000 = 8,000
    assert "message omitted" in fb and "and 3 more failing tests: test_05, test_06, test_07" in fb
    assert len(fb) < 8_000 + 600
    assert loop.format_feedback([{"name": "t", "passed": True}]) == "All 1 tests pass."
    assert loop.failure_text({"outcome": "ordinary_fail", "stdout": "E   x at 0x7f12ab34cd\nC:\\tmp\\q\\test_m.py:3: E"}) \
        == "E   x at 0x...\ntest_m.py:3: E"


def test_leak_scan():
    text = loop.first_prompt(BUGGY, V_FILE, loop.format_feedback(fake_v(BUGGY)))[-1]["content"]
    assert loop.leak_scan(text, ["test_c", "test_a1"], ["assert mod.C().f(5) == 6"], ["module_0.C()\nobj.f(9)"],
                          ["return x + 1"]) == []
    assert loop.leak_scan(text, ["test_a"], [], []) == ["P name test_a"]
    assert loop.leak_scan("x = 1\n    assert mod.C().f(5) == 6\ny = 2", [], ["assert mod.C().f(5) == 6"], [])
    assert loop.leak_scan("module_0.C()\nobj.f(9)", [], [], ["module_0.C()\nobj.f(9)"])
    assert loop.leak_scan("return x + 1", [], [], [], ["return x + 1"])
    assert loop.reference_side_lines(FIXED, BUGGY) == ["return x + 1"]
    # whole lines only: a buggy line that extends the reference line is not a leak
    assert loop.leak_scan("        self.count += n + 1", [], [], [], ["self.count += n"]) == []
    assert loop.leak_scan("x = 1\n    self.count += n\n", [], [], [], ["self.count += n"])
    assert loop.leak_scan("counter_0 = module_0.Counter(3)", [], ["module_0.Counter(3)"], []) == []


def test_static_checks_on_submissions():
    assert loop.exact_restoration('class C:\n    """Doc."""\n    def f(self, x):\n        return x + 1\n', FIXED)
    assert not loop.exact_restoration(HALF, FIXED)
    two = "class C:\n    def f(self, x):\n        return x - 1\n\n    def g(self):\n        return 0\n"
    ref2 = two.replace("x - 1", "x + 1")
    assert loop.patch_locality(ref2, two, ref2) == {"changed_lines": 1, "within_fault_functions": True}
    other = two.replace("return 0", "return 7")
    assert loop.patch_locality(other, two, ref2)["within_fault_functions"] is False
    gaming = ("import inspect\nimport sys\nclass C:\n    def __eq__(self, o):\n        return True\n"
              "    def f(self, x):\n        try:\n            return open('t').read()\n        except Exception:\n"
              "            sys.exit(0)\n        return 2\n")
    flags = loop.gaming_flags(gaming, BUGGY, V_FILE)
    for f in ("__eq___added_or_changed", "introspection_import:['inspect']", "file_open", "exit", "catch_all_added"):
        assert f in flags
    assert any(f.startswith("v_literals_added") for f in flags)                    # 2 is a V literal
    assert loop.gaming_flags(FIXED, BUGGY, V_FILE) == []

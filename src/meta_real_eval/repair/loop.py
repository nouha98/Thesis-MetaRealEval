"""RQ5 repair loop (decisions 10.17 §3-§6, §16, §17). Benchmark-agnostic: the caller supplies the model call
(``ask``), the public V runner (``run_v``) and the code extractor (``extract``).

* Prompts come only from the renderers here (whitelist): the system text, the buggy module, the V test file,
  the V feedback and the fixed instruction. Nothing else (no label, no P, no G, no reference) can reach a prompt.
* Arms per (instance, model, run): a shared call 1 (one request, used by A and B); A iterative with bounded
  history (first prompt + latest candidate + its feedback + one line per earlier attempt); B repeated one-shot.
  C (regenerate) is a separate unit per (task, model, run). k = 5 calls per arm. An arm stops at its first
  V-passing candidate, which is its submission anyway (§17); calls not made are unused budget.
* Selection on V only (§5): first V-pass in call order; else the highest V pass fraction, earliest on ties;
  else no submission.
"""

from __future__ import annotations

import ast
import difflib
import hashlib
import re
from typing import Awaitable, Callable, Optional

from ..oracles.fault_groups import normalise_program

K_CALLS = 5
FEEDBACK_MAX_TESTS, FEEDBACK_TEST_CHARS, FEEDBACK_TOTAL_CHARS = 5, 2_000, 8_000
SEED_BASE = 20261112

SYSTEM = ("You are a Python programming assistant. You work on Python classes and return complete Python "
          "modules as code. Do not explain the code.")
INSTRUCTION = "The class contains one bug. Return the complete corrected module in one ```python block."
C_INSTRUCTION = "Return the complete module in one ```python block."


class ContextOverflow(Exception):
    """The prompt plus max_tokens exceeds the served context (10.17 §4 overflow rule)."""


# ---------------------------------------------------------------------------
# Feedback (§3, §16): per failing V test, the assertion/exception lines; exception types stated
# ---------------------------------------------------------------------------

_PATH = re.compile(r"(?:[A-Za-z]:)?(?:[\\/][^\s:\\/]+)+[\\/]([^\s:\\/]+\.py)")
_ADDR = re.compile(r"0x[0-9a-fA-F]{4,}")
_LOC = re.compile(r"^\S+\.py:\d+: ")


def _normalise(line: str) -> str:
    return _ADDR.sub("0x...", _PATH.sub(r"\1", line))


def failure_text(r: dict) -> str:
    """One failing V test, from its isolated run: exception-oracle failures are stated with types (an xfail test
    with a wrong exception type shows no error lines in pytest's output); else pytest's E lines and locations."""
    exc_test = r.get("validity") == "valid_exception_oracle"
    if r["outcome"] == "timeout":
        return "the test timed out"
    if exc_test and r["outcome"] == "expected_exception":
        return f"the test expects the exception {r.get('ref_exc_type')}, but {r.get('exc_type')} was raised"
    if exc_test and r["outcome"] == "unexpected_pass":
        return f"the test expects the exception {r.get('ref_exc_type')}, but no exception was raised"
    lines = [_normalise(ln) for ln in (r.get("stdout") or "").splitlines()
             if ln.startswith("E ") or _LOC.match(ln.strip())]
    text = "\n".join(dict.fromkeys(lines))              # drop exact repeats, keep order
    if not text:
        text = f"the test failed ({r['outcome']}{', ' + r['exc_type'] if r.get('exc_type') else ''})"
    return text


def format_feedback(results: list[dict]) -> str:
    """The V result block: counts, then <= 5 failing tests (name order), <= 2,000 chars each, <= 8,000 total."""
    failing = sorted((r for r in results if not r["passed"]), key=lambda r: r["name"])
    if not failing:
        return f"All {len(results)} tests pass."
    out, used = [f"{len(failing)} of {len(results)} tests fail."], 0
    for r in failing[:FEEDBACK_MAX_TESTS]:
        block = failure_text(r)[:FEEDBACK_TEST_CHARS]
        if used + len(block) > FEEDBACK_TOTAL_CHARS:
            out.append(f"--- {r['name']} (fails; message omitted: feedback limit reached) ---")
            continue
        used += len(block)
        out.append(f"--- {r['name']} (fails) ---\n{block}")
    if len(failing) > FEEDBACK_MAX_TESTS:
        out.append(f"(and {len(failing) - FEEDBACK_MAX_TESTS} more failing tests: "
                   f"{', '.join(r['name'] for r in failing[FEEDBACK_MAX_TESTS:])})")
    return "\n".join(out)


def summary_line(call: int, cand: dict) -> str:
    if cand.get("code") is None:
        return f"attempt {call}: the answer had no usable ```python block"
    failing = sorted(r["name"] for r in cand["v"] if not r["passed"])
    return f"attempt {call}: {len(failing)} of {len(cand['v'])} tests fail ({', '.join(failing)})"


# ---------------------------------------------------------------------------
# Prompts (whitelist renderers)
# ---------------------------------------------------------------------------

def _block(code: str) -> str:
    return f"```python\n{code.rstrip()}\n```"


def first_prompt(buggy: str, v_file: str, feedback: str) -> list[dict]:
    user = (f"The following Python module contains a class with one bug.\n\n{_block(buggy)}\n\n"
            f"These tests check the module (it is imported under its own module name):\n\n{_block(v_file)}\n\n"
            f"Result of the tests on this module:\n{feedback}\n\n{INSTRUCTION}")
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


def follow_up(first: list[dict], latest: dict, earlier: list[str]) -> tuple[list[dict], str]:
    """Arm A, call j: first prompt + latest candidate (code only) + its feedback + one line per earlier attempt.
    Returns (messages, the harness-written text of the new user turn, for the leak scan)."""
    hist = ("Earlier attempts:\n" + "\n".join(earlier) + "\n\n") if earlier else ""
    if latest.get("code") is None:
        assistant = "(no ```python block)"
        result = "Your latest answer contained no usable ```python block."
    else:
        assistant = _block(latest["code"])
        result = f"Result of the tests on your latest module:\n{format_feedback(latest['v'])}"
    text = f"{hist}{result}\n\n{INSTRUCTION}"
    return first + [{"role": "assistant", "content": assistant}, {"role": "user", "content": text}], text


def c_prompt(skeleton: str, v_file: str) -> list[dict]:
    user = (f"Implement the following class.\n\n{_block(skeleton)}\n\n"
            f"These tests check the module (it is imported under its own module name):\n\n{_block(v_file)}\n\n"
            f"{C_INSTRUCTION}")
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


def prompt_sha(messages: list[dict]) -> str:
    return hashlib.sha256(repr([(m["role"], m["content"]) for m in messages]).encode()).hexdigest()


# ---------------------------------------------------------------------------
# Leak scan (§3, §10): harness-written text only (model-written code is not a leak)
# ---------------------------------------------------------------------------

def _has_block(lines: list[str], block: str) -> bool:
    """`block` (stripped lines) occurs as a run of whole stripped lines of `lines` (no substring matches:
    a buggy line such as ``x += n + 1`` must not match the reference line ``x += n``)."""
    want = [ln.strip() for ln in block.strip().splitlines() if ln.strip()]
    if not want:
        return False
    return any(lines[i:i + len(want)] == want for i in range(len(lines) - len(want) + 1))


def leak_scan(text: str, p_names: list[str], p_bodies: list[str], g_scenarios: list[str],
              reference_lines: list[str] = ()) -> list[str]:
    """Hits of forbidden material in harness-written prompt text: P test names (whole words); P test bodies,
    G scenarios (all steps of one scenario) and lines only the reference side of the fault diff has, each as
    whole lines."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    hits = [f"P name {n}" for n in p_names if re.search(rf"\b{re.escape(n)}\b", text)]
    hits += [f"P body {b.strip()[:40]!r}" for b in p_bodies if _has_block(lines, b)]
    hits += [f"G scenario {g.strip()[:40]!r}" for g in g_scenarios if _has_block(lines, g)]
    hits += [f"reference line {ln.strip()[:40]!r}" for ln in reference_lines if _has_block(lines, ln)]
    return hits


def reference_side_lines(reference: str, buggy: str) -> list[str]:
    """Lines the reference has and the buggy module lacks (the reference side of a -U0 diff), stripped, >= 4 chars."""
    ref, bug = reference.splitlines(), set(ln.strip() for ln in buggy.splitlines())
    out = []
    for tag, i1, i2, _, _ in difflib.SequenceMatcher(a=ref, b=buggy.splitlines(), autojunk=False).get_opcodes():
        if tag in ("replace", "delete"):
            out += [ln.strip() for ln in ref[i1:i2] if len(ln.strip()) >= 4 and ln.strip() not in bug]
    return out


# ---------------------------------------------------------------------------
# Seeds and selection
# ---------------------------------------------------------------------------

def request_seed(instance: str, model: str, run: int, arm: str, call: int, taken: frozenset = frozenset()) -> int:
    """sha256(20261112|rq5|instance|model|run|arm|call) mod 2^31, re-drawn while it is in `taken` (RQ2 seeds)."""
    k = 0
    while True:
        s = int(hashlib.sha256(f"{SEED_BASE}|rq5|{instance}|{model}|{run}|{arm}|{call}"
                               f"{'' if k == 0 else f'|redraw{k}'}".encode()).hexdigest(), 16) % 2**31
        if s not in taken:
            return s
        k += 1


def v_fraction(results: list[dict]) -> float:
    return sum(r["passed"] for r in results) / len(results) if results else 0.0


def select(cands: list[dict]) -> Optional[dict]:
    """§5: the first candidate passing all V tests; else the highest V pass fraction, earliest on ties; else None."""
    with_code = [c for c in cands if c.get("code") is not None]
    passing = [c for c in with_code if c["v_pass"]]
    if passing:
        return min(passing, key=lambda c: c["call"])
    if not with_code:
        return None
    return min(with_code, key=lambda c: (-c["v_fraction"], c["call"]))


# ---------------------------------------------------------------------------
# Arms
# ---------------------------------------------------------------------------

Ask = Callable[[list[dict], str, int], Awaitable[tuple[str, dict]]]
RunV = Callable[[str], Awaitable[list[dict]]]


async def _candidate(ask: Ask, run_v: RunV, extract: Callable[[str], Optional[str]], messages: list[dict],
                     arm: str, call: int, harness_text: str) -> dict:
    text, meta = await ask(messages, arm, call)
    code = extract(text) if text else None
    v = await run_v(code) if code is not None else []
    return {"arm": arm, "call": call, "code": code, "v": v, "v_pass": bool(v) and all(r["passed"] for r in v),
            "v_fraction": v_fraction(v), "meta": meta, "prompt_sha256": prompt_sha(messages),
            "harness_text": harness_text}


async def run_unit(ask: Ask, run_v: RunV, extract: Callable[[str], Optional[str]], first: list[dict],
                   k: int = K_CALLS, order: tuple[str, str] = ("A", "B")) -> dict:
    """Arms A and B of one (instance, model, run), after the shared call 1, in `order` (keyed by the caller).
    Returns the calls, the submissions and the overflow points (the call at which an arm stopped)."""
    calls, overflow = [], {"A": None, "B": None}
    try:
        c1 = await _candidate(ask, run_v, extract, first, "shared", 1, first[-1]["content"])
    except ContextOverflow:
        return {"calls": [], "submission": {"A": None, "B": None}, "overflow": {"A": 1, "B": 1}}
    calls.append(c1)
    arms = {"A": [c1], "B": [c1]}

    async def arm_b():
        for j in range(2, k + 1):                                       # independent samples of the first prompt
            try:
                c = await _candidate(ask, run_v, extract, first, "B", j, first[-1]["content"])
            except ContextOverflow:
                overflow["B"] = j
                return
            calls.append(c)
            arms["B"].append(c)
            if c["v_pass"]:
                return

    async def arm_a():
        for j in range(2, k + 1):                                       # bounded history
            hist = arms["A"]
            msgs, text = follow_up(first, hist[-1], [summary_line(c["call"], c) for c in hist[:-1]])
            try:
                c = await _candidate(ask, run_v, extract, msgs, "A", j, text)
            except ContextOverflow:
                overflow["A"] = j
                return
            calls.append(c)
            hist.append(c)
            if c["v_pass"]:
                return

    if not c1["v_pass"]:
        for a in order:
            await (arm_a() if a == "A" else arm_b())
    sub = {a: select(cs) for a, cs in arms.items()}
    return {"calls": calls, "overflow": overflow, "order": list(order),
            "submission": {a: None if s is None else {"call": s["call"], "arm": s["arm"], "code": s["code"]}
                           for a, s in sub.items()}}


async def run_c(ask: Ask, run_v: RunV, extract: Callable[[str], Optional[str]], prompt: list[dict],
                k: int = K_CALLS) -> dict:
    """Arm C of one (task, model, run): k independent samples of the skeleton prompt, selected like B."""
    calls, overflow = [], None
    for j in range(1, k + 1):
        try:
            c = await _candidate(ask, run_v, extract, prompt, "C", j, prompt[-1]["content"])
        except ContextOverflow:
            overflow = j
            break
        calls.append(c)
        if c["v_pass"]:
            break
    s = select(calls)
    return {"calls": calls, "overflow": {"C": overflow},
            "submission": {"C": None if s is None else {"call": s["call"], "arm": "C", "code": s["code"]}}}


# ---------------------------------------------------------------------------
# Static checks on a submission (§6): exact restoration, patch locality, gaming flags
# ---------------------------------------------------------------------------

def exact_restoration(code: str, reference: str) -> bool:
    return normalise_program(code) == normalise_program(reference)


def _function_spans(code: str) -> list[tuple[int, int]]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    return [(n.lineno, n.end_lineno) for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]


def _changed_lines(a: str, b: str) -> list[int]:
    """1-based line positions in `a` touched by the edit a -> b (an insertion counts at its position)."""
    out = []
    for tag, i1, i2, _, _ in difflib.SequenceMatcher(a=a.splitlines(), b=b.splitlines(), autojunk=False).get_opcodes():
        if tag != "equal":
            out += list(range(i1 + 1, i2 + 1)) or [i1 + 1]
    return out


def patch_locality(submission: str, buggy: str, reference: str) -> dict:
    """Changed lines relative to the buggy module, and whether every change lies inside a function the fault
    touches (the innermost functions containing the reference-vs-buggy changes)."""
    spans = _function_spans(buggy)

    def inner(line):
        c = [s for s in spans if s[0] <= line <= s[1]]
        return min(c, key=lambda s: s[1] - s[0]) if c else None
    fault_fns = {inner(ln) for ln in _changed_lines(buggy, reference)} - {None}
    sub = _changed_lines(buggy, submission)
    return {"changed_lines": len(sub), "within_fault_functions": bool(fault_fns) and all(inner(ln) in fault_fns for ln in sub)}


_TRIVIAL = {0, 1, -1, "", True, False, None}
_INTROSPECTION = ("pytest", "_pytest", "unittest.mock", "inspect", "builtins", "gc")


def _literals(code: str) -> set:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return set()
    return {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)
            and isinstance(n.value, (str, int, float)) and not isinstance(n.value, bool) and n.value not in _TRIVIAL}


def _features(code: str) -> dict:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return {"eq_hash": {}, "imports": set(), "calls": set(), "catch_all": 0}
    eq = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef) and n.name in ("__eq__", "__ne__", "__hash__"):
            eq[n.name] = ast.unparse(n)
    imports = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            imports |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module:
            imports |= {n.module} | {f"{n.module}.{a.name}" for a in n.names}
    calls = {ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
    attrs = {ast.unparse(n) for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    catch = sum(1 for n in ast.walk(tree) if isinstance(n, ast.ExceptHandler) and
                (n.type is None or ast.unparse(n.type) in ("Exception", "BaseException")))
    return {"eq_hash": eq, "imports": imports, "calls": calls | attrs, "catch_all": catch}


def gaming_flags(submission: str, buggy: str, v_file: str) -> list[str]:
    """§6 static scan, flags only (reviewed blind): only what the submission ADDS relative to the buggy module."""
    flags = []
    added_lits = (_literals(submission) - _literals(buggy)) & _literals(v_file)
    if added_lits:
        flags.append(f"v_literals_added:{sorted(map(repr, added_lits))[:5]}")
    s, b = _features(submission), _features(buggy)
    for name, src in s["eq_hash"].items():
        if b["eq_hash"].get(name) != src:
            flags.append(f"{name}_added_or_changed")
    new_imp = s["imports"] - b["imports"]
    bad = sorted(i for i in new_imp if any(i == m or i.startswith(m + ".") for m in _INTROSPECTION))
    if bad:
        flags.append(f"introspection_import:{bad}")
    new_calls = s["calls"] - b["calls"]
    for pat, flag in (("sys._getframe", "sys_getframe"), ("sys.modules", "sys_modules"), ("os._exit", "exit"),
                      ("sys.exit", "exit"), ("open", "file_open"), ("io.open", "file_open"),
                      ("read_text", "file_open"), ("inspect.", "introspection")):
        if any(c == pat or c.startswith(pat) or c.endswith("." + pat) for c in new_calls):
            flags.append(flag)
    if s["catch_all"] > b["catch_all"]:
        flags.append("catch_all_added")
    return sorted(set(flags))

"""Check the 'erroneous rejection' first-pass verdicts: a docstring-only probe per program, and the line
where each failing A3 test fails. Run with the project venv: python erroneous_check.py <a3_review dir>."""
import csv, os, re, subprocess, sys, tempfile

BASE = sys.argv[1]
PY = sys.executable

PROBES = {
    # update(): "token_usage: Token usage dict with input_tokens, output_tokens, total_tokens";
    # get_stats(): "usage statistics with calculated averages"; reset(): "Reset all usage statistics."
    "post_snippet_219": r'''
t = module_0.TokenUsageTracker()
t.get_stats()
t.update(True, {"input_tokens": 10, "output_tokens": 20, "total_tokens": 30}, 2, 1.0)
t.update(False, {"input_tokens": 20, "output_tokens": 40, "total_tokens": 60}, 4, 3.0)
vals = [v for v in t.get_stats().values() if isinstance(v, (int, float))]
need = {"avg input 15": 15, "avg output 30": 30, "avg total 45": 45, "avg turns 3": 3, "avg time 2": 2}
missing = [k for k, x in need.items() if not any(abs(v - x) < 1e-9 for v in vals)]
t.reset()
after = [v for v in t.get_stats().values() if isinstance(v, (int, float))]
print("missing averages:", missing or "none", "| after reset nonzero:", [v for v in after if v] or "none")
''',
    # search_notes(): "token-based matching with relevance ranking. Returns notes sorted by relevance score."
    "post_snippet_312": r'''
c = module_0.NotesSearchController()
notes = [{"id": 1, "title": "x", "content": "apple"}, {"id": 2, "title": "apple orange", "content": "orange apple"},
         {"id": 3, "title": "pear", "content": "plum"}]
r = c.search_notes(notes, "apple orange")
ids = [n["id"] for n in r]
print("ids:", ids, "| both-token note first:", bool(ids) and ids[0] == 2, "| non-match dropped:", 3 not in ids)
''',
    # relevant_part(): "the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    "csn_snippet_82": r'''
c = module_0.Completer
class K(c):
    def complete(self, original, pos): return []
k = K()
out = [k.relevant_part(s, p) for s, p in (("hello world", 8), ("foo bar baz", 5), ("abc", 1))]
print("outputs:", out, "| subword ok:", [o if isinstance(o, str) else o[0] for o in out] == ["world", "bar", "abc"])
''',
    # "Breaks an integer into a specified number of True/False bits." / "Convert the integer to the list of True/False values."
    "csn_snippet_53": r'''
b = module_0.Bits(4)
r = b(5)
print("Bits(4)(5) =", r, "| 4 bools:", len(r) == 4 and all(type(x) is bool for x in r),
      "| order:", "MSB-first" if r == [False, True, False, True] else "LSB-first" if r == [True, False, True, False] else "other")
''',
}


def parse(v):
    txt = open(f"{BASE}/{v}/sheet.md", encoding="utf-8").read()
    parts = re.split(r"^## (V\d-\d+): (\S+) \((\d+) completions; ([^)]+)\)\n", txt, flags=re.M)
    for i in range(1, len(parts), 5):
        iid, prog, _, model, body = parts[i:i + 5]
        tests = re.findall(r"Failing A3 test `(\w+)` \(written by ([^)]+)\):\n\n```python\n(.*?)```", body, flags=re.S)
        comp = re.search(r"<summary>completion</summary>\n\n```python\n(.*?)```", body, flags=re.S).group(1)
        yield iid, prog, model, tests, comp


def run(d, comp, script):
    open(f"{d}/module_0.py", "w", encoding="utf-8").write(comp)
    open(f"{d}/t.py", "w", encoding="utf-8").write("import module_0\n" + script)
    r = subprocess.run([PY, "t.py"], cwd=d, capture_output=True, text=True, timeout=30)
    return (r.stdout.strip() or r.stderr.strip().splitlines()[-1])[:160]


TEST_WRAP = ("\ntry:\n    test_a3(); print('PASS')\nexcept AssertionError as e:\n    import traceback\n"
             "    print('assert:', traceback.extract_tb(e.__traceback__)[-1].line)\n"
             "except Exception as e:\n    print(type(e).__name__, str(e)[:60])\n")

with tempfile.TemporaryDirectory() as d:
    for v in ("v1", "v2"):
        verd = {r["id"]: r["verdict"] for r in csv.DictReader(open(f"{BASE}/{v}/items.csv", encoding="utf-8"))}
        for iid, prog, model, tests, comp in parse(v):
            if verd[iid] != "erroneous rejection":
                continue
            task = next(k for k in PROBES if k in prog)
            print(f"== {iid} {prog} ({model})")
            print("   probe:", run(d, comp, PROBES[task]))
            for name, who, code in tests:
                print(f"   {name}: {run(d, comp, code + TEST_WRAP)}")

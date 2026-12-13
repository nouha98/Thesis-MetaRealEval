"""Checks for the first pass on the dropped tests (decisions 10.15, part A): a docstring-only probe per shown pool
program, and the line where each dropped test fails on it. The static screen is not used here (10.15).
Run with the project venv: python dropped_check.py <a3_review dir>  (output: dropped_check_out.txt)."""
import os, re, subprocess, sys, tempfile

BASE = sys.argv[1]
PY = sys.executable

PROBES = {
    # class docstring: "Yaml data available are: 'build_dir' : build_dir, ... 'template' : [], 'tools_supported': []"
    "csn_snippet_142": r'''
d = module_0.ProjectTemplate.get_project_template()
doc = {"export_dir": "", "includes": [], "linker_file": None, "macros": [], "misc": {}, "sources": [], "target": "",
       "template": [], "tools_supported": [], "build_dir": "build", "debugger": None, "name": "Default", "output_type": "exe"}
diff = {k: d.get(k, "<missing>") for k, v in doc.items() if d.get(k, "<missing>") != v}
print("keys differing from the docstring list (default call):", diff or "none")
''',
    # "Breaks an integer into a specified number of True/False bits." / "Convert the integer to the list of True/False values."
    "csn_snippet_53": r'''
b = module_0.Bits(4)
r = b(5)
print("Bits(4)(5) =", r, "| 4 bools:", len(r) == 4 and all(type(x) is bool for x in r),
      "| order:", "MSB-first" if r == [False, True, False, True] else "LSB-first" if r == [True, False, True, False] else "other")
''',
    # relevant_part(): "the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    # word positions are stated; a position on a separator and pos == len(original) are not (shown for the record)
    "csn_snippet_82": r'''
class K(module_0.Completer):
    def complete(self, original, pos): return []
k = K()
def sub(o): return o if isinstance(o, str) else o[0]
words = [k.relevant_part(s, p) for s, p in (("hello world", 8), ("foo bar baz", 5), ("abc", 1))]
edge = {f"{s!r},{p}": k.relevant_part(s, p) for s, p in (("ab cd", 2), ("a b", 1), ("abc", 3))}
print("return type:", type(words[0]).__name__, "| word positions ok:", [sub(o) for o in words] == ["world", "bar", "abc"],
      "| edge (not stated):", edge)
''',
    # update(): "token_usage: Token usage dict with input_tokens, output_tokens, total_tokens";
    # get_stats(): "usage statistics with calculated averages"
    "post_snippet_219": r'''
t = module_0.TokenUsageTracker()
t.update(True, {"input_tokens": 10, "output_tokens": 20, "total_tokens": 30}, 2, 1.0)
t.update(False, {"input_tokens": 20, "output_tokens": 40, "total_tokens": 60}, 4, 3.0)
s = t.get_stats()
vals = [v for v in s.values() if isinstance(v, (int, float))]
need = {"avg input 15": 15, "avg output 30": 30, "avg total 45": 45, "avg turns 3": 3, "avg time 2": 2}
missing = [k for k, x in need.items() if not any(abs(v - x) < 1e-9 for v in vals)]
print("missing averages:", missing or "none", "| avg keys:", sorted(k for k in s if "avg" in k))
''',
}

TEST_WRAP = ("\ntry:\n    test_a3(); print('PASS')\nexcept AssertionError as e:\n    import traceback\n"
             "    print('assert:', traceback.extract_tb(e.__traceback__)[-1].line)\n"
             "except Exception as e:\n    import traceback\n"
             "    print(type(e).__name__, str(e)[:60], '| at:', traceback.extract_tb(e.__traceback__)[-1].line)\n")


def parse():
    txt = open(f"{BASE}/dropped/sheet.md", encoding="utf-8").read()
    parts = re.split(r"^## (D\d-\d+): (\S+) \(`([^`]+)`, written by ([^)]+)\)\n", txt, flags=re.M)
    for i in range(1, len(parts), 5):
        iid, task, name, model, body = parts[i:i + 5]
        test = re.search(r"</details>\s*\n```python\n(.*?)```", body, flags=re.S).group(1)
        progs = re.findall(r"<summary>pool program (\d+) of \d+: group (\w+)[^<]*</summary>\n\n```python\n(.*?)```",
                           body, flags=re.S)
        yield iid, task, name, model, test, progs


def run(d, code, script):
    open(os.path.join(d, "module_0.py"), "w", encoding="utf-8").write(code)
    open(os.path.join(d, "t.py"), "w", encoding="utf-8").write("import module_0\n" + script)
    r = subprocess.run([PY, "t.py"], cwd=d, capture_output=True, text=True, timeout=30)
    return (r.stdout.strip() or (r.stderr.strip().splitlines() or ["<no output>"])[-1])[:220]


out = []
with tempfile.TemporaryDirectory() as d:
    for iid, task, name, model, test, progs in parse():
        key = next(k for k in PROBES if k in task)
        out.append(f"== {iid} {task} {name} ({model})")
        for n, gid, code in progs:
            out.append(f"   program {n} ({gid[:12]}) probe: {run(d, code, PROBES[key])}")
            out.append(f"   program {n} ({gid[:12]}) test:  {run(d, code, test + TEST_WRAP)}")
open(os.path.join(BASE, "checks", "dropped_check_out.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))

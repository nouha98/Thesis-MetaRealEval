"""Static screen: string keys and attribute names that a validity test reads but its skeleton never mentions."""
import ast, csv, re, sys
base = sys.argv[1]
txt = open(f"{base}/validity/sheet.md", encoding="utf-8").read()
verd = {r["id"]: r["verdict"] for r in csv.DictReader(open(f"{base}/validity/items.csv", encoding="utf-8"))}
parts = re.split(r"^## (T\d-\d+): (\S+) \(([^)]+)\)\n", txt, flags=re.M)
for i in range(1, len(parts), 4):
    iid, task, model, body = parts[i:i + 4]
    skel = re.search(r"<summary>skeleton</summary>\n\n```python\n(.*?)```", body, flags=re.S).group(1)
    code = re.search(r"</details>\s*\n```python\n(.*?)```", body, flags=re.S).group(1)
    tree = ast.parse(code)
    local = {n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
    found = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str):
            found.add(("key", n.slice.value))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args \
                and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
            found.add(("key", n.args[0].value))
        if isinstance(n, ast.Attribute) and not (isinstance(n.value, ast.Name) and n.value.id in ("module_0", "pytest", "math")):
            found.add(("attr", n.attr))
    undoc = sorted(f"{k}:{v}" for k, v in found if not re.search(rf"\b{re.escape(v)}\b", skel)
                   and v not in ("append", "items", "values", "keys", "get", "count", "startswith", "split", "strip",
                                 "lower", "upper", "join", "raises", "approx", "inf", "isclose", "splitlines"))
    undoc = [u for u in undoc if u.split(":", 1)[1] not in local]
    if undoc:
        print(f"{iid:7s} {verd[iid]:15s} {task:22s} {undoc}")

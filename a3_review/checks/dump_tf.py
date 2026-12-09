import csv, re, sys
base = sys.argv[1]; out = sys.argv[2]
def parse(v):
    txt = open(f"{base}/{v}/sheet.md", encoding="utf-8").read()
    parts = re.split(r"^## (V\d-\d+): (\S+) \((\d+) completions; ([^)]+)\)\n", txt, flags=re.M)
    items = {}
    for i in range(1, len(parts), 5):
        iid, prog, n, model, body = parts[i:i+5]
        tests = re.findall(r"Failing A3 test `(\w+)` \(written by ([^)]+)\):\n\n```python\n(.*?)```", body, flags=re.S)
        comp = re.search(r"<summary>completion</summary>\n\n```python\n(.*?)```", body, flags=re.S)
        items[iid] = dict(prog=prog, model=model, tests=tests, comp=comp.group(1) if comp else "")
    return items
with open(out, "w", encoding="utf-8") as f:
    allp = {}
    for v in ("v1", "v2"):
        items = parse(v)
        verd = {r["id"]: r["verdict"] for r in csv.DictReader(open(f"{base}/{v}/items.csv", encoding="utf-8"))}
        for iid, it in items.items():
            allp.setdefault(it["prog"], []).append(iid)
            if verd[iid] != "true fault": continue
            f.write(f"\n######## {iid} {it['prog']} ({it['model']})\n")
            for name, who, code in it["tests"]:
                f.write(f"--- test {name} by {who}\n{code}")
            f.write(f"--- completion\n{it['comp']}")
    f.write("\n\nSHARED PROGRAMS:\n" + "\n".join(f"{p}: {ids}" for p, ids in allp.items() if len(ids) > 1))
print("ok")

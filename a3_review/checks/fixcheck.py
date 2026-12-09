import re, subprocess, sys, os, json
txt=open("tf.txt",encoding="utf-8").read().split("\n\nSHARED")[0]
def fix219(c): return re.sub(r"""(["'])(input|output|total)\1""", r"\1\2_tokens\1", c)
def fix312(c):
    return re.sub(r"\n([ \t]+)(scored_notes\.append\(\((?:score, note|note, score)\)\))", r"\n\1if score > 0:\n\1    \2", c, count=1)
def run(comp, test, tag):
    d=os.path.abspath("runs"); open(f"{d}/module_0.py","w",encoding="utf-8").write(comp)
    open(f"{d}/t.py","w",encoding="utf-8").write("import module_0\n"+test+"\ntry:\n    test_a3(); print('PASS')\nexcept AssertionError as e:\n    import traceback; tb=traceback.extract_tb(e.__traceback__)[-1]; print('FAIL assert line:', tb.line)\nexcept Exception as e:\n    print('FAIL', type(e).__name__, e)\n")
    r=subprocess.run([os.environ["PY"],"t.py"],cwd=d,capture_output=True,text=True,timeout=30)
    return (r.stdout.strip() or r.stderr.strip()[-200:])
for blk in txt.split("######## ")[1:]:
    head=blk.splitlines()[0]; iid=head.split()[0]
    fx = fix219 if "post_snippet_219" in head else fix312 if "post_snippet_312" in head else None
    if not fx: continue
    comp=blk.split("--- completion\n")[1]; fixed=fx(comp)
    tests=re.findall(r"--- test (\w+) by (\S+)\n(.*?)(?=--- test |--- completion)", blk, flags=re.S)
    print(f"== {head}  (fix applied: {fixed!=comp})")
    for name, who, code in tests:
        print(f"   {name:10s} orig: {run(comp,code,'o')[:110]}")
        print(f"   {'':10s} fixed: {run(fixed,code,'f')[:110]}")

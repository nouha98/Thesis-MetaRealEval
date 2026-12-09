import re, subprocess, os
txt=open("tf.txt",encoding="utf-8").read().split("\n\nSHARED")[0]
CORRECT='''import abc
class Completer:
    @abc.abstractmethod
    def complete(self, original, pos):
        pass
    def relevant_part(self, original, pos):
        start = original.rfind(' ', 0, pos) + 1
        end = original.find(' ', pos)
        if end == -1:
            end = len(original)
        return original[start:end]
'''
d=os.path.abspath("runs")
def run(comp, test):
    open(f"{d}/module_0.py","w",encoding="utf-8").write(comp)
    open(f"{d}/t.py","w",encoding="utf-8").write("import module_0\n"+test+"\ntry:\n    test_a3(); print('PASS')\nexcept AssertionError as e:\n    import traceback; print('FAIL assert:', traceback.extract_tb(e.__traceback__)[-1].line)\nexcept Exception as e:\n    print('FAIL', type(e).__name__, str(e)[:60])\n")
    return subprocess.run([os.environ["PY"],"t.py"],cwd=d,capture_output=True,text=True,timeout=30).stdout.strip()
for blk in txt.split("######## ")[1:]:
    head=blk.splitlines()[0]
    if "csn_snippet_82" not in head: continue
    comp=blk.split("--- completion\n")[1]
    m=re.search(r"def relevant_part.*?(?=\n    def |\Z)", comp, flags=re.S)
    body=[l.strip() for l in m.group(0).splitlines() if l.strip() and not l.strip().startswith(("'''",'"""',"Calculate","`original`"))][1:]
    print("==", head); print("   impl:", " | ".join(body)[:200])
    for name, who, code in re.findall(r"--- test (\w+) by (\S+)\n(.*?)(?=--- test |--- completion)", blk, flags=re.S):
        print(f"   {name}: orig {run(comp,code)[:45]:45s} | correct-string {run(CORRECT,code)[:50]}")

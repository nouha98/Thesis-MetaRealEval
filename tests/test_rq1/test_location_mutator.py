"""Placeholder prompts and the validation funnel (Feature 1, protocol 10.19)."""

from __future__ import annotations

import ast

from meta_real_eval.rq1 import location_mutator as lm
from meta_real_eval.rq1.mutation_sites import enumerate_sites, parse, splice

from .test_mutation_sites import SRC, box_scope

# Pinned: the prompt texts are cache keys and part of the pre-registration (10.19). A change
# here must be a dated protocol amendment.
PINNED = {
    "S1": "f560989c4ffc4489e27162759b0467330f15dfab237fb862118ae26ef4b65885",
    "S2": "35071f72f4e6a789e559a2fe8312093d9f0e1a45ae7a5ae94cc14515fae5e606",   # shared system prompt (review 2026-12-24)
}


def site(subkind, original=None):
    for s in enumerate_sites(SRC, box_scope):
        if s.subkind == subkind and (original is None or s.original == original):
            return s
    raise KeyError((subkind, original))


def test_prompt_hashes_are_pinned():
    assert lm.prompt_hashes() == PINNED


def test_arms_differ_only_in_the_instruction():
    """S1 − S2 is an instruction contrast: same system prompt, same text before and after the
    instruction paragraph, byte for byte (10.19 §3)."""
    w = site("while_test")
    s1, s2 = lm.messages(SRC, w, "S1"), lm.messages(SRC, w, "S2")
    assert s1[0] == s2[0] == {"role": "system", "content": lm.SYSTEM}
    head = lm.TASK.format(code=lm.code_with_placeholder(SRC, w))
    for arm, m in (("S1", s1), ("S2", s2)):
        u = m[1]["content"]
        assert u == head + lm.INSTRUCTIONS[arm].format(orig=w.original) + lm.END
        assert u.count(lm.PLACEHOLDER) == 1
        assert "```\ns > 100\n```" in u
        assert u.endswith('Please conclude your response with "DONE."')
        assert u.count("Option ") == 3
    assert "Please consider changes such as" in s1[1]["content"]
    assert "Please consider changes such as" not in s2[1]["content"]
    assert "trivial operator swap" in s2[1]["content"] and "trivial operator swap" not in s1[1]["content"]
    assert set(lm.PROMPTS) == set(lm.ARMS) and len({lm.PROMPTS[a][0] for a in lm.ARMS}) == 1


def test_long_module_is_cut_around_the_placeholder():
    long_src = SRC + "\n".join(f"X{i} = {i}" for i in range(400)) + "\n"
    s = next(x for x in enumerate_sites(long_src, box_scope) if x.subkind == "while_test")
    code = lm.code_with_placeholder(long_src, s)
    assert lm.PLACEHOLDER in code and len(code.split("\n")) <= 200


def test_empty_gap_placeholder_sits_inside_the_parentheses():
    gaps = [s for s in enumerate_sites(SRC, box_scope) if s.subkind == "all_args" and s.original == ""]
    assert {s.method for s in gaps} == {"Box.__init__", "Box.kind"}          # super().__init__() and str()
    for s in gaps:
        assert "(" + lm.PLACEHOLDER + ")" in lm.code_with_placeholder(SRC, s)
    s = next(g for g in gaps if g.method == "Box.kind")
    assert lm.validate(SRC, s, "0")["status"] == "ok"                       # str() -> str(0)


def test_parse_options_takes_three_fenced_blocks():
    text = ("Option 1: ...\n```python\na >= b\n```\nbecause.\nOption 2:\n```\r\nx\r\n```\n"
            "Option 3:\n```\ny\n```\n```\nextra\n```\nDONE.")
    assert lm.parse_options(text) == ["a >= b", "x", "y"]
    assert lm.parse_options("") == [] and lm.parse_options(None) == []


def test_funnel_statuses():
    w = site("while_test")
    assert lm.validate(SRC, w, "s >= 100")["status"] == "ok"
    assert lm.validate(SRC, w, "  s > 100  ")["status"] == "identical"
    assert lm.validate(SRC, w, "s>100")["status"] == "identical"            # same AST
    assert lm.validate(SRC, w, "s >= 100\nprint(1)")["status"] == "multi_line"
    assert lm.validate(SRC, w, "s >= (100")["status"] == "syntax"
    assert lm.validate(SRC, w, "eval('s') > 100")["status"] == "denied"
    assert lm.validate(SRC, w, "self.pos.x > 100")["status"] in ("ok", "scope")   # 'os.' inside a name is not denied
    assert lm.validate(SRC, w, "self.pos.x > 100")["status"] == "ok"


def test_planted_scope_violations_are_caught():
    arg = site("arg", "extra")
    assert lm.validate(SRC, arg, "extra), (s")["status"] in ("scope", "syntax")
    assert lm.validate(SRC, arg, "extra, s")["status"] == "scope"            # one argument became two
    allargs = site("all_args", "s, extra, key=abs")
    assert lm.validate(SRC, allargs, "s)(extra")["status"] == "scope"        # the call itself changed shape
    assert lm.validate(SRC, allargs, "s, extra")["status"] == "ok"           # dropping an argument is allowed
    kw = site("keyword", "key=abs")
    assert lm.validate(SRC, kw, "abs")["status"] == "scope"                  # keyword became positional
    assert lm.validate(SRC, kw, "key=len")["status"] == "ok"
    hdr = site("for_header")
    assert lm.validate(SRC, hdr, "i, v in enumerate(self.items[1:])")["status"] == "ok"


def test_callee_answer_that_repeats_the_arguments_is_reduced():
    callee = site("callee", "max")
    r = lm.validate(SRC, callee, "min(s, extra, key=abs)")
    assert r["status"] == "ok" and r["replacement"] == "min"
    r2 = lm.validate(SRC, callee, "min(s, extra)")                          # different args: kept, then scope
    assert r2["replacement"] == "min(s, extra)" and r2["status"] == "ok"    # a Call is a valid callee expression


def test_scope_ok_only_on_the_anchor():
    w = site("while_test")
    ref = parse(SRC)
    assert lm.scope_ok(ref, parse(splice(SRC, w, "s >= 100")), w)
    other = SRC.replace("s = s // 2", "s = s // 3")
    assert not lm.scope_ok(ref, parse(other), w)


def test_static_flags():
    w = site("while_test")
    code = lm.validate(SRC, w, "total_s > 100")["code"]
    assert lm.site_flags(code, w)["unbound_name"] == ["total_s"]
    code2 = lm.validate(SRC, w, "self.limit_value > s")["code"]
    assert lm.site_flags(code2, w)["unknown_self_attr"] == ["limit_value"]
    code3 = lm.validate(SRC, w, "self.count > s")["code"]
    assert lm.site_flags(code3, w) == {"unbound_name": [], "unknown_self_attr": []}
    comp = site("comp_iter")
    code4 = lm.validate(SRC, comp, "sorted(self.items, key=lambda z: -z)")["code"]
    assert lm.site_flags(code4, comp)["unbound_name"] == []

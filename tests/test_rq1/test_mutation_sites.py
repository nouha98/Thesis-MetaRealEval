"""Site enumeration for location-based LLM mutation (Feature 1, protocol 10.19)."""

from __future__ import annotations

import ast

from meta_real_eval.rq1.mutation_sites import (
    KINDS, LLMORPHEUS_KINDS, Site, check_spans, coverage, draw_sites, edit_kind, edit_spans, edited_nodes,
    enumerate_sites, node_at, operator_point_spans, splice,
)
from meta_real_eval.rq1 import location_mutator as lm
from meta_real_eval.stage0.corpus_builder import generate_mutants

SRC = '''import math

LABEL = "naïve café"  # non-ASCII before every site: byte offsets differ from characters


def helper(x):
    return x + 1


class Box(object):
    """A box."""

    LIMIT = 3

    def __init__(self, items, scale=2):
        """Make it."""
        super().__init__()
        self.items = list(items)
        self.scale = scale
        self.count = 0

    def total(self, extra=helper(1)):
        """Sum."""
        def inner(y=len("ä")):
            return y
        s = 0
        for i, v in enumerate(self.items):
            if v > self.LIMIT and i % 2 == 0:
                s += v * self.scale
            elif v < 0:
                s -= 1
        while s > 100:
            s = s // 2
        self.count += 1
        msg = f"total {len(self.items)} é"
        vals = [w * 2 for w in self.items if w]
        print(
            msg,
            s,
        )
        return max(s, extra, key=abs) + math.floor(1.5)

    def kind(self, x):
        match x:
            case 1:
                return "one"
        return str()

    def ratio(self) -> float:
        r: float = self.count / max(1, len(self.items))
        return r
'''


def box_scope(tree):
    for n in tree.body:
        if isinstance(n, ast.ClassDef) and n.name == "Box":
            return [m for m in n.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]
    return []


def by_sub(sites):
    out = {}
    for s in sites:
        out.setdefault(s.subkind, []).append(s.original)
    return out


def test_every_kind_found_and_exclusions_hold():
    sites = enumerate_sites(SRC, box_scope)
    subs = by_sub(sites)
    assert subs["if_test"] == ["v > self.LIMIT and i % 2 == 0", "v < 0"]
    assert subs["while_test"] == ["s > 100"]
    assert subs["match_subject"] == ["x"]
    assert subs["for_target"] == ["i, v"] and subs["for_iter"] == ["enumerate(self.items)"]
    assert subs["for_header"] == ["i, v in enumerate(self.items)"]
    assert subs["comp_iter"] == ["self.items"] and subs["comp_if"] == ["w"]
    assert "super" not in subs["callee"]                         # inner super() skipped ...
    assert "super().__init__" in subs["callee"]                  # ... the outer callee is a site
    assert "max(s, extra, key=abs)" not in subs["callee"]
    assert "max" in subs["callee"] and "key=abs" in subs["keyword"]
    assert "s, extra, key=abs" in subs["all_args"]
    assert "" in subs["all_args"]                                # str(): the empty gap
    # f-string parts, nested defaults and decorators-args, the multi-line print are not sites
    flat = [s.original for s in sites]
    assert "len(self.items)" not in flat or all(s.line != 36 for s in sites if s.original == "len(self.items)")
    assert 'len("ä")' not in flat and "helper(1)" not in flat
    assert "print" not in subs["callee"] and "msg" not in subs.get("arg", [])
    # py_expr covers the statements LLMorpheus cannot reach
    assert "s // 2" in subs["assign_value"] and "1" in subs["augassign_value"]
    assert "self.count / max(1, len(self.items))" in subs["annassign_value"]
    assert {s.kind for s in sites} == set(KINDS)


def test_spans_are_exact_bytes_and_splice_round_trips():
    sites = enumerate_sites(SRC, box_scope)
    assert check_spans(SRC, sites) == []
    for s in sites:
        assert splice(SRC, s, s.original) == SRC
    assert len({s.site_id for s in sites}) == len(sites)


def test_enumeration_is_deterministic_and_json_round_trips():
    a, b = enumerate_sites(SRC, box_scope), enumerate_sites(SRC, box_scope)
    assert a == b
    assert [Site.from_json(s.to_json()) for s in a] == a


def test_without_extension_only_llmorpheus_kinds():
    assert {s.kind for s in enumerate_sites(SRC, box_scope, include_extension=False)} <= set(LLMORPHEUS_KINDS)


def test_draws_are_nested_keyed_and_independent():
    sites = enumerate_sites(SRC, box_scope)
    d6 = draw_sites("T", sites, seed=1, n_primary=6)
    d9 = draw_sites("T", sites, seed=1, n_primary=9)
    assert [s.site_id for s in d6.primary] == [s.site_id for s in d9.primary][:6]
    assert all(s.kind in LLMORPHEUS_KINDS for s in d9.primary)
    assert all(s.kind == "py_expr" for s in d9.extension) and len(d9.extension) == 2
    assert draw_sites("T", sites, seed=2, n_primary=6).primary != d6.primary or len(sites) < 7
    assert d6.extension == d9.extension                      # independent of the primary size


def test_operator_points_map_stage0_mutants_to_their_nodes():
    mutants = generate_mutants("", SRC, "", ["AOR", "ROR"], max_per_operator=20, seed=3)
    dicts = [{"description": m.description, "code": m.code} for m in mutants]
    spans = operator_point_spans(SRC, dicts)
    assert spans
    data = SRC.encode("utf-8")
    for m in mutants:
        es = edit_spans(SRC, m.code)
        assert es and len(es) == 1
        a, b = es[0]
        assert any(x <= a and b <= y for x, y in spans), (m.description, data[a:b])
    sites = enumerate_sites(SRC, box_scope)
    d = draw_sites("T", sites, seed=1, n_primary=6, operator_points=spans)
    assert d.enriched and all(any(s.start <= a and b <= s.end for a, b in spans) for s in d.enriched)


def test_edit_kind_locates_site_edits_and_other_edits():
    sites = enumerate_sites(SRC, box_scope)
    cond = next(s for s in sites if s.subkind == "while_test")
    assert edit_kind(SRC, splice(SRC, cond, "s >= 100"), sites) == "cond"
    ret = next(s for s in sites if s.subkind == "return_value" and s.original == "r")
    assert edit_kind(SRC, splice(SRC, ret, "-r"), sites) == "other"
    assert edit_kind(SRC, SRC.replace('"""Sum."""', '"""Total."""'), sites) == "none"   # docstrings ignored
    tree_nodes = edited_nodes(SRC, splice(SRC, cond, "s >= 100"))
    assert tree_nodes is not None and len(tree_nodes[1]) == 1


def test_coverage_counts_reachable_code():
    sites = enumerate_sites(SRC, box_scope)
    c = coverage(SRC, box_scope, sites)
    assert c["statements"] > 0 and c["operator_points"] > 0
    assert c["llmorpheus"]["statements_covered"] < c["with_py_expr"]["statements_covered"] <= c["statements"]
    assert c["llmorpheus"]["operator_points_covered"] <= c["with_py_expr"]["operator_points_covered"] <= c["operator_points"]


# ---------------------------------------------------------------------------
# nested and overlapping sites (review of 2026-12-24, point 6)
# ---------------------------------------------------------------------------

NEST = '''class Calc:
    def run(self, value, limit, xs):
        result = calculate(value + 1, limit)
        self.out(g(value), key=h())
        calculate()
        total = sum(x for x in xs)
        both = f(value, (y for y in xs))
        two = calculate(value,
                        limit)
        for k, v in pairs(xs):
            self.n += v
        if check(value, limit):
            return calculate(value + 1, limit)
        return total
'''

SENTINEL = {"all_args": "zz, yy", "keyword": "key=zz", "for_header": "zz in yy"}


def calc_scope(tree):
    return [m for m in tree.body[0].body if isinstance(m, ast.FunctionDef)]


def nest_sites():
    return enumerate_sites(NEST, calc_scope)


def originals(sites, line):
    return sorted((s.subkind, s.original) for s in sites if s.line == line)


def test_nested_and_overlapping_sites_are_listed_once_each():
    sites = nest_sites()
    assert not check_spans(NEST, sites)
    assert originals(sites, 3) == sorted([
        ("callee", "calculate"), ("arg", "value + 1"), ("arg", "limit"), ("all_args", "value + 1, limit"),
        ("assign_value", "calculate(value + 1, limit)")])
    assert originals(sites, 4) == sorted([                 # outer and inner calls, and h()'s empty gap
        ("callee", "self.out"), ("arg", "g(value)"), ("keyword", "key=h()"), ("all_args", "g(value), key=h()"),
        ("callee", "g"), ("arg", "value"), ("callee", "h"), ("all_args", "")])
    assert originals(sites, 5) == sorted([("callee", "calculate"), ("all_args", "")])
    # a bare generator argument shares the call's parentheses: not an argument site; its iterator is
    assert originals(sites, 6) == sorted([("callee", "sum"), ("comp_iter", "xs"),
                                          ("assign_value", "sum(x for x in xs)")])
    # a parenthesised generator argument lies inside the call's parentheses: an argument site
    assert ("arg", "(y for y in xs)") in originals(sites, 7)
    assert ("all_args", "value, (y for y in xs)") in originals(sites, 7)
    # a call over two physical lines gives no site at all (10.19 §1), nor does its statement
    assert originals(sites, 8) == [] and originals(sites, 9) == []
    assert len({s.site_id for s in sites}) == len(sites)
    gaps = [s for s in sites if s.original == ""]
    assert len(gaps) == 2 and all(s.start == s.end and NEST.encode()[s.start:s.start + 1] == b")" for s in gaps)


def test_every_site_replaced_alone_leaves_every_other_location_intact():
    """Each site, replaced on its own: the module parses, the scope check accepts it, every edited
    node lies inside the site's anchor, and every site that does not overlap it is still found, with
    the same text, at its shifted position."""
    sites = nest_sites()
    ref = ast.parse(NEST)
    ref_bytes = NEST.encode()
    for s in sites:
        repl = "zz" if s.original == "" else SENTINEL.get(s.subkind, "zz")
        code = splice(NEST, s, repl)
        tree = ast.parse(code)
        assert lm.scope_ok(ref, tree, s), s.site_id
        anchor = node_at(ref, s.anchor)
        a_lo = _offset(NEST, anchor.lineno, anchor.col_offset)
        a_hi = _offset(NEST, anchor.end_lineno, anchor.end_col_offset)
        for lo, hi in edit_spans(NEST, code):
            assert a_lo <= lo and hi <= a_hi, (s.site_id, lo, hi)
        shift = len(repl.encode()) - (s.end - s.start)
        after = {(o.subkind, o.original, o.start, o.end) for o in enumerate_sites(code, calc_scope)}
        for o in sites:
            if o.end <= s.start and not (s.start == s.end == o.end):
                assert (o.subkind, o.original, o.start, o.end) in after, (s.site_id, o.site_id)
            elif o.start >= s.end and not (s.start == s.end == o.start):
                assert (o.subkind, o.original, o.start + shift, o.end + shift) in after, (s.site_id, o.site_id)
        assert code.encode()[:s.start] == ref_bytes[:s.start]
        assert code.encode()[s.start + len(repl.encode()):] == ref_bytes[s.end:]


def _offset(src, line, col):
    data = src.encode()
    starts = [0] + [i + 1 for i, b in enumerate(data) if b == 0x0A]
    return starts[line - 1] + col


def test_answers_that_spill_into_a_neighbouring_site_are_rejected():
    sites = {(s.line, s.subkind, s.original): s for s in nest_sites()}
    inner = sites[(4, "arg", "value")]                     # inside g(...), inside self.out(...)
    assert lm.validate(NEST, inner, "value + 1")["status"] == "ok"
    assert lm.validate(NEST, inner, "value), (zz")["status"] == "scope"       # parses, but self.out gains an argument
    gap = sites[(4, "all_args", "")]                       # h()'s empty gap
    assert lm.validate(NEST, gap, "value")["status"] == "ok"
    assert lm.validate(NEST, gap, "), zz=(1")["status"] in ("scope", "syntax")
    outer_arg = sites[(4, "arg", "g(value)")]
    assert lm.validate(NEST, outer_arg, "g(value), zz")["status"] == "scope"
    callee = sites[(5, "callee", "calculate")]
    assert lm.validate(NEST, callee, "calculate(1)")["status"] == "ok"        # a call is a valid callee: calculate(1)()
    hdr = sites[(10, "for_header", "k, v in pairs(xs)")]
    assert lm.validate(NEST, hdr, "k, v in pairs(xs[1:])")["status"] == "ok"

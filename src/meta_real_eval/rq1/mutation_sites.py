"""Mutation sites for location-based LLM mutation (Feature 1, RQ1-S; protocol 10.19).

This is the Python adaptation of LLMorpheus's location selection (Tip, Bell and Schaefer,
TSE 2025). It is a *second* fault-generation methodology next to the Stage 0 operators and
the whole-source LLM mutator (``llm_mutator.py``, which stays unchanged). It is
benchmark-agnostic: the input is a module's source text and a scope function returning the
function definitions that may be mutated (Tier 2: ``bench.sdl_scope(task)``, the methods of
the class under test).

**Site kinds.** LLMorpheus places a placeholder at the conditions of if / switch / while /
do-while, at for-loop parts and headers, and at a call's callee, each argument and the whole
argument list. In Python these are:

* ``cond``: ``If.test`` (``elif`` included), ``While.test``, ``Match.subject``;
* ``loop``: ``For.target``, ``For.iter``, and the header ``target in iter``;
* ``loop_comp`` / ``cond_comp``: a comprehension's iterator and its ``if`` filters (Python
  has comprehensions, JavaScript does not; tagged so that a sensitivity can drop them);
* ``call``: the callee (``Call.func``, receiver included), each positional argument, each
  keyword argument (``key=value`` as one unit), and ``all_args`` (first to last argument when
  there are at least two, or the empty gap inside ``()`` when there are none). The inner
  ``super()`` call is skipped, as LLMorpheus skips ``super``.

``py_expr`` is *not* an LLMorpheus kind. It is the value of a ``Return``, ``Assign``,
``AugAssign`` or ``AnnAssign`` statement, added because LLMorpheus's kinds cannot reach the
state updates and arithmetic in Python methods (protocol 10.19, P2). It is drawn in its own
stratum and never pooled with the LLMorpheus kinds.

**Eligibility.** A site lies inside the body of a scoped function; it is not part of a nested
function's decorators, arguments or annotations; it is not inside an f-string (the positions
of f-string parts differ between Python 3.11 and 3.12); and it lies on one physical line
(start line == end line). A call contributes sites only if the whole call lies on one physical
line. (LLMorpheus's own default, ``maxLinesInPlaceHolder = 1``, also admits a call over two lines;
the stricter rule is simpler to state. The RealClassEval references are stored one statement per
line, and none of their 4,060 in-scope calls spans two lines, so neither version removes a site
there; protocol 10.19 §1.) An argument, keyword or ``all_args`` site must lie strictly inside its
call's parentheses: a bare generator argument (``sum(x for x in xs)``), whose AST span includes
the call's own parentheses, is therefore not an argument site (its iterator and filters still
are).

**Spans** are UTF-8 byte offsets into the source (``ast`` column offsets are byte offsets),
so a replacement is spliced in byte for byte and every other byte of the module stays
identical. Each site records the AST path of an *anchor* node and the fields of that anchor a
replacement may change; ``location_mutator.scope_ok`` checks that a mutant differs from the
reference nowhere else.

**Draws** are keyed by ``sha256(seed|f1-sites|task|draw|site_id)``, so a larger draw always
contains the smaller one (S = 6 is inside S = 9 is inside S = 12).
"""

from __future__ import annotations

import ast
import copy
import hashlib
import re
import warnings
from dataclasses import asdict, dataclass, field
from typing import Callable, Iterable, Optional

from ..stage0.corpus_builder import _ARITH_REPLACEMENTS, _CMP_REPLACEMENTS, _binop_slots, _cmp_slots

FORMAT = 1
LLMORPHEUS_KINDS = ("cond", "loop", "loop_comp", "cond_comp", "call")
EXTENSION_KINDS = ("py_expr",)
KINDS = LLMORPHEUS_KINDS + EXTENSION_KINDS
_KIND_ORDER = {k: i for i, k in enumerate(KINDS)}
_SUBKIND_ORDER = {s: i for i, s in enumerate((
    "if_test", "while_test", "match_subject", "for_header", "for_target", "for_iter", "comp_iter", "comp_if",
    "callee", "all_args", "arg", "keyword", "return_value", "assign_value", "augassign_value", "annassign_value"))}
SEED_TAG = "f1-sites"
_NESTED_DEF_SKIP = ("decorator_list", "args", "returns", "type_params")

Scope = Callable[[ast.Module], list]


@dataclass(frozen=True)
class Site:
    site_id: str              # "<subkind>@<start>-<end>", unique within a module
    kind: str                 # one of KINDS
    subkind: str
    method: str               # qualified name of the scoped function ("Class.method")
    start: int                # UTF-8 byte offsets of the span in the source
    end: int
    line: int                 # 1-based line of the span
    original: str             # source text of the span ("" for an empty all_args gap)
    anchor: tuple             # AST path ((field, index | None), ...) of the anchor node
    mask: Optional[tuple]     # anchor fields a replacement may change; None = the whole anchor
    call_args: Optional[str] = None   # callee sites: ast.dump of the call's args + keywords

    def to_json(self) -> dict:
        d = asdict(self)
        d["anchor"] = [list(p) for p in self.anchor]
        d["mask"] = list(self.mask) if self.mask is not None else None
        return d

    @staticmethod
    def from_json(d: dict) -> "Site":
        return Site(**{**d, "anchor": tuple(tuple(p) for p in d["anchor"]),
                       "mask": tuple(d["mask"]) if d.get("mask") is not None else None})


# ---------------------------------------------------------------------------
# parsing helpers
# ---------------------------------------------------------------------------

def parse(source: str) -> ast.Module:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        return ast.parse(source)


def line_starts(data: bytes) -> list[int]:
    return [0] + [i + 1 for i, b in enumerate(data) if b == 0x0A]


def node_span(starts: list[int], node: ast.AST) -> tuple[int, int]:
    return starts[node.lineno - 1] + node.col_offset, starts[node.end_lineno - 1] + node.end_col_offset


def node_at(tree: ast.AST, path: Iterable) -> ast.AST:
    """The node at an AST path ((field, index | None), ...); raises LookupError if it does not exist."""
    cur = tree
    for fname, idx in path:
        val = getattr(cur, fname, None)
        if val is None:
            raise LookupError(fname)
        if idx is not None:
            if not isinstance(val, list) or idx >= len(val):
                raise LookupError(f"{fname}[{idx}]")
            val = val[idx]
        if not isinstance(val, ast.AST):
            raise LookupError(fname)
        cur = val
    return cur


def _qualname(tree: ast.Module, fn: ast.AST) -> str:
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and fn in node.body:
            return f"{node.name}.{fn.name}"
    return fn.name


def _paths(tree: ast.AST) -> dict[int, tuple]:
    """id(node) -> AST path, for every node of the tree."""
    out: dict[int, tuple] = {id(tree): ()}
    stack = [(tree, ())]
    while stack:
        node, path = stack.pop()
        for fname, val in ast.iter_fields(node):
            if isinstance(val, ast.AST):
                p = path + ((fname, None),)
                out[id(val)] = p
                stack.append((val, p))
            elif isinstance(val, list):
                for i, item in enumerate(val):
                    if isinstance(item, ast.AST):
                        p = path + ((fname, i),)
                        out[id(item)] = p
                        stack.append((item, p))
    return out


def _body_nodes(fn: ast.AST) -> Iterable[ast.AST]:
    """Nodes in the body of ``fn`` that may hold a site: nested functions' decorators,
    arguments and annotations are skipped, and so is everything inside an f-string."""
    stack = list(reversed(fn.body))
    while stack:
        node = stack.pop()
        yield node
        if isinstance(node, ast.JoinedStr):
            continue
        children = []
        for fname, val in ast.iter_fields(node):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) and fname in _NESTED_DEF_SKIP:
                continue
            if isinstance(val, ast.AST):
                children.append(val)
            elif isinstance(val, list):
                children.extend(v for v in val if isinstance(v, ast.AST))
        stack.extend(reversed(children))


def _is_docstring(stmt: ast.AST) -> bool:
    return isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str)


# ---------------------------------------------------------------------------
# enumeration
# ---------------------------------------------------------------------------

def enumerate_sites(source: str, scope: Scope, *, include_extension: bool = True) -> list[Site]:
    """Every eligible site of ``source`` inside the functions returned by ``scope``, in a fixed
    order (byte offset, then kind and subkind). Deterministic for a given source."""
    tree = parse(source)
    data = source.encode("utf-8")
    starts = line_starts(data)
    paths = _paths(tree)
    sites: dict[tuple, Site] = {}

    def add(kind, subkind, method, lo_node, hi_node, anchor, mask=None, call_args=None):
        if lo_node.lineno != hi_node.end_lineno:
            return
        a = starts[lo_node.lineno - 1] + lo_node.col_offset
        b = starts[hi_node.end_lineno - 1] + hi_node.end_col_offset
        _put(kind, subkind, method, a, b, lo_node.lineno, anchor, mask, call_args)

    def _put(kind, subkind, method, a, b, line, anchor, mask, call_args=None):
        key = (kind, subkind, a, b)
        if key in sites:
            return
        sites[key] = Site(site_id=f"{subkind}@{a}-{b}", kind=kind, subkind=subkind, method=method, start=a, end=b,
                          line=line, original=data[a:b].decode("utf-8"), anchor=paths[id(anchor)],
                          mask=tuple(mask) if mask is not None else None, call_args=call_args)

    for fn in scope(tree):
        method = _qualname(tree, fn)
        for node in _body_nodes(fn):
            if isinstance(node, (ast.If, ast.While)):
                add("cond", "if_test" if isinstance(node, ast.If) else "while_test", method, node.test, node.test, node.test)
            elif isinstance(node, ast.Match):
                add("cond", "match_subject", method, node.subject, node.subject, node.subject)
            elif isinstance(node, (ast.For, ast.AsyncFor)):
                add("loop", "for_target", method, node.target, node.target, node.target)
                add("loop", "for_iter", method, node.iter, node.iter, node.iter)
                add("loop", "for_header", method, node.target, node.iter, node, mask=("target", "iter"))
            elif isinstance(node, ast.comprehension):
                add("loop_comp", "comp_iter", method, node.iter, node.iter, node.iter)
                for cond in node.ifs:
                    add("cond_comp", "comp_if", method, cond, cond, cond)
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id == "super":
                    continue
                if node.end_lineno != node.lineno:                     # one physical line (10.19 §1)
                    continue
                args_dump = ast.dump(ast.Tuple(elts=list(node.args) + list(node.keywords), ctx=ast.Load()))
                add("call", "callee", method, node.func, node.func, node.func, call_args=args_dump)
                inside = _paren_interior(data, starts, node)
                if inside is None:
                    continue
                lo, hi = inside

                def within(n_lo, n_hi):
                    a, b = node_span(starts, n_lo)[0], node_span(starts, n_hi)[1]
                    return lo <= a and b <= hi

                for a in node.args:
                    if within(a, a):
                        add("call", "arg", method, a, a, a)
                for k in node.keywords:
                    if within(k, k):
                        add("call", "keyword", method, k, k, k)
                every = list(node.args) + list(node.keywords)
                if len(every) >= 2:
                    first = min(every, key=lambda n: (n.lineno, n.col_offset))
                    last = max(every, key=lambda n: (n.end_lineno, n.end_col_offset))
                    if within(first, last):
                        add("call", "all_args", method, first, last, node, mask=("args", "keywords"))
                elif not every:
                    gap = _empty_gap(data, starts, node)
                    if gap is not None:
                        _put("call", "all_args", method, gap[0], gap[1], node.lineno, node, ("args", "keywords"))
            elif include_extension and isinstance(node, (ast.Return, ast.Assign, ast.AugAssign, ast.AnnAssign)):
                if node.value is not None:
                    sub = {ast.Return: "return_value", ast.Assign: "assign_value", ast.AugAssign: "augassign_value",
                           ast.AnnAssign: "annassign_value"}[type(node)]
                    add("py_expr", sub, method, node.value, node.value, node.value)
    return sorted(sites.values(), key=lambda s: (s.start, s.end, _KIND_ORDER[s.kind], _SUBKIND_ORDER[s.subkind]))


def _paren_interior(data: bytes, starts: list[int], call: ast.Call) -> Optional[tuple[int, int]]:
    """Byte span strictly between the call's own ``(`` (the first one after the callee) and its
    final ``)``; None if the call text does not have that shape."""
    a, b = node_span(starts, call)
    i = node_span(starts, call.func)[1]
    while i < b and data[i:i + 1] in (b" ", b"\t"):
        i += 1
    if data[i:i + 1] != b"(" or data[b - 1:b] != b")":
        return None
    return i + 1, b - 1


def _empty_gap(data: bytes, starts: list[int], call: ast.Call) -> Optional[tuple[int, int]]:
    """Byte span strictly between the final ``(`` and ``)`` of a call without arguments."""
    a, b = node_span(starts, call)
    text = data[a:b]
    if not text.endswith(b")"):
        return None
    j = len(text) - 1
    i = j - 1
    while i >= 0 and text[i:i + 1] in (b" ", b"\t"):
        i -= 1
    if i < 0 or text[i:i + 1] != b"(":
        return None
    return a + i + 1, a + j


def check_spans(source: str, sites: list[Site]) -> list[str]:
    """Problems with the recorded spans (empty list = all good): the bytes of every span must
    equal ``original``, a single-node span must equal ``ast.get_source_segment`` of its anchor,
    and site ids must be unique."""
    tree = parse(source)
    data = source.encode("utf-8")
    problems = []
    if len({s.site_id for s in sites}) != len(sites):
        problems.append("duplicate site ids")
    for s in sites:
        if data[s.start:s.end].decode("utf-8") != s.original:
            problems.append(f"{s.site_id}: span bytes differ from original")
        if s.mask is None:
            seg = ast.get_source_segment(source, node_at(tree, s.anchor))
            if seg != s.original:
                problems.append(f"{s.site_id}: get_source_segment {seg!r} != {s.original!r}")
    return problems


def splice(source: str, site: Site, replacement: str) -> str:
    data = source.encode("utf-8")
    return (data[:site.start] + replacement.encode("utf-8") + data[site.end:]).decode("utf-8")


# ---------------------------------------------------------------------------
# coverage diagnostics (protocol 10.19, P2)
# ---------------------------------------------------------------------------

def coverage(source: str, scope: Scope, sites: list[Site]) -> dict:
    """How much of the scoped code the sites can reach.

    * statements: every statement in the scoped bodies except docstrings and nested
      definitions; covered if some site lies in it and in none of its nested statements;
    * operator points: BinOp nodes with an AOR replacement and Compare nodes with an ROR
      replacement inside the scoped bodies; covered if a site span contains the node.
    Reported for the LLMorpheus kinds alone and with ``py_expr``.
    """
    tree = parse(source)
    data = source.encode("utf-8")
    starts = line_starts(data)
    stmts, points = [], []
    for fn in scope(tree):
        for node in _body_nodes(fn):
            if isinstance(node, ast.stmt) and not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) \
                    and not _is_docstring(node):
                stmts.append(node)
            if (isinstance(node, ast.BinOp) and type(node.op) in _ARITH_REPLACEMENTS) or \
                    (isinstance(node, ast.Compare) and any(type(o) in _CMP_REPLACEMENTS for o in node.ops)):
                points.append(node_span(starts, node))
    stmt_spans = [(node_span(starts, s), s) for s in stmts]

    def innermost(a, b):
        best = None
        for (x, y), s in stmt_spans:
            if x <= a and b <= y and (best is None or (y - x) < (best[0][1] - best[0][0])):
                best = ((x, y), s)
        return best[1] if best else None

    out = {"statements": len(stmts), "operator_points": len(points)}
    for label, kinds in (("llmorpheus", LLMORPHEUS_KINDS), ("with_py_expr", KINDS)):
        ss = [s for s in sites if s.kind in kinds]
        covered = {id(innermost(s.start, s.end)) for s in ss} - {id(None)}
        out[label] = {
            "sites": len(ss),
            "statements_covered": sum(id(s) in covered for s in stmts),
            "operator_points_covered": sum(any(s.start <= a and b <= s.end for s in ss) for a, b in points),
        }
    return out


# ---------------------------------------------------------------------------
# Stage 0 operator points (enriched draw)
# ---------------------------------------------------------------------------

_OP_SITE = re.compile(r" at (arithmetic|comparison) site (\d+)$")


def operator_point_spans(source: str, operator_mutants: list[dict]) -> list[tuple[int, int]]:
    """Byte spans of the BinOp / Compare nodes edited by stored Stage 0 AOR / ROR mutants.

    Stage 0 numbers its slots in ``ast.walk`` order of the parsed mutation source
    (``corpus_builder._binop_slots`` / ``_cmp_slots``) and writes the slot index into the
    description ("... at comparison site 3"); the same enumeration is used here, so the
    mapping needs no regeneration. SDL mutants (statement deletions) have no such point."""
    tree = parse(source)
    starts = line_starts(source.encode("utf-8"))
    binops, cmps = _binop_slots(tree), _cmp_slots(tree)
    spans = set()
    for m in operator_mutants:
        hit = _OP_SITE.search(m.get("description") or "")
        if not hit:
            continue
        idx = int(hit.group(2))
        slots = binops if hit.group(1) == "arithmetic" else [n for n, _ in cmps]
        if idx < len(slots):
            spans.add(node_span(starts, slots[idx]))
    return sorted(spans)


# ---------------------------------------------------------------------------
# draws
# ---------------------------------------------------------------------------

def rank_key(seed: int, task: str, draw: str, site_id: str) -> str:
    return hashlib.sha256(f"{seed}|{SEED_TAG}|{task}|{draw}|{site_id}".encode("utf-8")).hexdigest()


@dataclass
class Draws:
    primary: list[Site] = field(default_factory=list)
    extension: list[Site] = field(default_factory=list)
    enriched: list[Site] = field(default_factory=list)

    def to_json(self) -> dict:
        return {k: [s.site_id for s in getattr(self, k)] for k in ("primary", "extension", "enriched")}


def draw_sites(task: str, sites: list[Site], *, seed: int, n_primary: int, n_extension: int = 2,
               n_enriched: int = 2, operator_points: Optional[list[tuple[int, int]]] = None) -> Draws:
    """The three draws of one task (protocol 10.19), each the first n of its candidates in keyed
    order. Draws of different sizes are therefore nested, and the draws are independent of each
    other: a site may be in two draws, in which case its generations serve both (the runner
    generates once per site id), while every draw is analysed on its own and never pooled.

    * primary: sites of the LLMorpheus kinds;
    * extension: ``py_expr`` sites;
    * enriched: LLMorpheus-kind sites whose span contains a Stage 0 AOR / ROR edit point.
    """
    def ranked(cands, draw):
        return sorted(cands, key=lambda s: rank_key(seed, task, draw, s.site_id))

    prim = ranked([s for s in sites if s.kind in LLMORPHEUS_KINDS], "primary")[:n_primary]
    ext = ranked([s for s in sites if s.kind in EXTENSION_KINDS], "extension")[:n_extension]
    pts = operator_points or []
    enr_c = [s for s in sites if s.kind in LLMORPHEUS_KINDS and any(s.start <= a and b <= s.end for a, b in pts)]
    enr = ranked(enr_c, "enriched")[:n_enriched]
    return Draws(primary=prim, extension=ext, enriched=enr)


# ---------------------------------------------------------------------------
# where an existing mutant's edit lies (kind-matched sensitivity, protocol 10.19 P3)
# ---------------------------------------------------------------------------

def _blank_docstrings(tree: ast.AST) -> ast.AST:
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body \
                and _is_docstring(node.body[0]):
            node.body[0] = ast.Pass()
    return tree


def _positioned(node: ast.AST) -> bool:
    return getattr(node, "lineno", None) is not None and getattr(node, "end_lineno", None) is not None


def _diff(a: ast.AST, b: ast.AST, out: list, anc: Optional[ast.AST]) -> None:
    """Append to ``out`` the smallest positioned reference nodes whose subtrees differ.
    ``anc`` is the nearest positioned ancestor of ``a`` (comprehension, arguments, withitem and
    match_case nodes carry no position, so a difference in them is charged to the ancestor)."""
    if ast.dump(a) == ast.dump(b):
        return
    here = a if _positioned(a) else anc
    if type(a) is not type(b):
        out.append(here)
        return
    for (_, va), (_, vb) in zip(ast.iter_fields(a), ast.iter_fields(b)):
        if isinstance(va, ast.AST) and isinstance(vb, ast.AST):
            _diff(va, vb, out, here)
        elif isinstance(va, list) and isinstance(vb, list):
            if len(va) != len(vb):
                out.append(here)
                return
            for x, y in zip(va, vb):
                if isinstance(x, ast.AST) and isinstance(y, ast.AST):
                    _diff(x, y, out, here)
                elif x != y:
                    out.append(here)
                    return
        elif (va is None) != (vb is None) or (not isinstance(va, ast.AST) and va != vb):
            out.append(here)
            return


def edit_spans(reference: str, mutant: str) -> Optional[list[tuple[int, int]]]:
    """Byte spans (in the reference) of the smallest positioned reference nodes whose subtrees
    differ in the mutant, docstrings ignored. None if the mutant does not parse or a difference
    has no positioned ancestor below the module (for example statements added at module level)."""
    try:
        ref, mut = _blank_docstrings(parse(reference)), _blank_docstrings(parse(mutant))
    except (SyntaxError, ValueError):
        return None
    nodes: list = []
    _diff(ref, mut, nodes, None)
    if any(n is None for n in nodes):
        return None
    starts = line_starts(reference.encode("utf-8"))
    return [node_span(starts, n) for n in nodes]


def edited_nodes(reference: str, mutant: str) -> Optional[tuple[ast.Module, list[ast.AST]]]:
    """The parsed mutant and its smallest positioned nodes that differ from the reference
    (docstrings ignored): the region on which ``location_mutator.flags_for_tree`` flags a
    whole-source or operator mutant. None if either side does not parse or a difference has no
    positioned ancestor."""
    try:
        ref, mut = _blank_docstrings(parse(reference)), parse(mutant)
    except (SyntaxError, ValueError):
        return None
    probe = _blank_docstrings(copy.deepcopy(mut))
    nodes: list = []
    _diff(probe, ref, nodes, None)
    if any(n is None for n in nodes):
        return None
    # map the nodes of the docstring-blanked copy back onto the real mutant tree by position
    by_pos = {(type(n).__name__, n.lineno, n.col_offset, n.end_lineno, n.end_col_offset): n
              for n in ast.walk(mut) if _positioned(n)}
    out = [by_pos.get((type(n).__name__, n.lineno, n.col_offset, n.end_lineno, n.end_col_offset)) for n in nodes]
    if any(n is None for n in out):
        return None
    return mut, out


def edit_kind(reference: str, mutant: str, sites: list[Site], kinds=LLMORPHEUS_KINDS) -> Optional[str]:
    """The kind of the site whose span contains every edited node of ``mutant`` (the smallest such
    site), "other" if the edit lies outside every site of ``kinds``, or None if the edit cannot be
    located. Used to restrict whole-source mutants to edits inside LLMorpheus-kind sites."""
    spans = edit_spans(reference, mutant)
    if spans is None:
        return None
    if not spans:
        return "none"
    lo, hi = min(a for a, _ in spans), max(b for _, b in spans)
    inside = [s for s in sites if s.kind in kinds and s.start <= lo and hi <= s.end]
    if not inside:
        return "other"
    return min(inside, key=lambda s: s.end - s.start).kind

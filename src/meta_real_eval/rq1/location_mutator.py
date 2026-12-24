"""Placeholder prompts and option validation for location-based LLM mutation (Feature 1,
RQ1-S; protocol 10.19). Pure functions: no model call, no file access. The runner
(``scripts/run_site_mutation.py``) sends the messages and stores the answers.

**Arms.** Both arms run on the same sites, with the same system prompt (LLMorpheus's), the same
code context, original fragment and three-option answer format, and the same generation
settings. Only the instruction paragraph of the user message differs, so S1 − S2 compares the
two instructions and nothing else:

* ``S1``: LLMorpheus-style prompt replication, adapted to Python and the RQ1 model settings:
  LLMorpheus's own system prompt and ``template-full`` text (Tip, Bell and Schaefer, TSE 2025,
  Fig. 7), with Python code. It is an adaptation, not a reproduction (LLMorpheus is written for
  JavaScript/TypeScript and its default is temperature 0);
* ``S2``: the fault instruction of our whole-source mutator (``realclasseval``: "exactly ONE
  subtle semantic fault ... realistic ... NOT a trivial operator swap ... MUST differ"), restated
  for a placeholder. LLMorpheus's sentence suggesting operator, constant, variable or call
  changes is left out, because it contradicts that instruction.

The prompt texts are pinned by a test; changing a byte changes every cache key.

**Validation funnel** of one option (``validate``), in order, every rejection counted:
``multi_line`` → ``identical`` (same text) → ``denied`` (safety list) → ``syntax`` (the spliced
module does not parse) → ``scope`` (the module differs from the reference outside the site's
anchor) → ``identical`` (same AST) → ``ok``. Callee answers that repeat the call's arguments are
reduced to the callee first (LLMorpheus's ``removeRedundantArgs``). Static flags (unbound name,
unknown ``self`` attribute) are recorded, never used as filters.
"""

from __future__ import annotations

import ast
import builtins
import copy
import hashlib
import json
import re
from typing import Optional

from .mutation_sites import Site, node_at, parse, splice

PLACEHOLDER = "<PLACEHOLDER>"
CONTEXT_MAX_LINES = 200      # LLMorpheus: a longer snippet is cut to the placeholder line ± 100
CONTEXT_HALF = 100
MAX_OPTIONS = 3
ARMS = ("S1", "S2")

# LLMorpheus, Fig. 7(b) (SystemPrompt-MutationTestingExpert). The system prompt of BOTH arms
# (10.19 §3, review of 2026-12-24): only the instruction paragraph of the user message differs.
SYSTEM = (
    "You are an expert in mutation testing. Your job is to make small changes to a project's code in order to "
    "find weaknesses in its test suite. If none of the tests fail after you make a change, that indicates that "
    "the tests may not be as effective as the developers might have hoped, and provide them with a starting "
    "point for improving their test suite."
)

_OPTION = (
    "Option {i}: The PLACEHOLDER can be replaced with:\n"
    "```\n"
    "<code fragment>\n"
    "```\n"
    "This would result in different behavior because <brief explanation>.\n"
)
_FORMAT = (
    "Provide three answers as fenced code blocks containing a single line of code, using the following template:\n"
    "\n" + "\n".join(_OPTION.format(i=i) for i in (1, 2, 3)) + "\n"
    'Please conclude your response with "DONE."'
)

# The user message is TASK + INSTRUCTIONS[arm] + END; TASK and END are byte-identical in both arms.
# LLMorpheus, Fig. 7(a) (template-full.hb):
TASK = (
    "Your task is to apply mutation testing to the following code:\n"
    "```\n{code}\n```\n"
    "\n"
    "by replacing the PLACEHOLDER with "
)
END = "\n" + _FORMAT
INSTRUCTIONS = {
    # LLMorpheus's instruction, with its sentence suggesting kinds of change
    "S1": (
        "a buggy code fragment that has different behavior than the original code fragment, which was:\n"
        "```\n{orig}\n```\n"
        "Please consider changes such as using different operators, changing constants, referring to different "
        "variables, object properties, functions, or methods.\n"
    ),
    # our whole-source instruction (realclasseval._LLM_MUTATION_SYSTEM_PROMPT), every sentence restated for
    # a placeholder except "Return the complete modified class ..." (the answer format is END). LLMorpheus's
    # sentence suggesting operator changes is left out: it contradicts "NOT a trivial operator swap".
    "S2": (
        "a code fragment that introduces exactly ONE subtle semantic fault. The fault must be realistic (a mistake "
        "a developer might make), keep the code syntactically valid, and NOT be a trivial operator swap. The "
        "replacement MUST differ from the original code fragment: returning it unchanged is a failed answer. The "
        "original code fragment was:\n"
        "```\n{orig}\n```\n"
    ),
}
S1_USER = TASK + INSTRUCTIONS["S1"] + END
S2_USER = TASK + INSTRUCTIONS["S2"] + END

PROMPTS = {"S1": (SYSTEM, S1_USER), "S2": (SYSTEM, S2_USER)}

# Safety list, kept minimal on purpose: the whole-source mutants had no such filter, so anything
# beyond dynamic code execution, process control, blocking input and scope-changing syntax would
# treat the two procedures differently. A pattern refuses an answer only if the original fragment
# does not already match it. (LLMorpheus has its own list of JavaScript tokens.)
DENIED = tuple(re.compile(p) for p in (
    r"(?<![\w.])(exec|eval|compile|exit|quit|breakpoint|input|__import__)\s*\(",
    r"\bsubprocess\b",
    r"\bos\s*\.\s*(system|popen|remove|unlink|rmdir|removedirs|kill|_exit|exec\w*|spawn\w*)\b",
    r"\bshutil\s*\.\s*(rmtree|move)\b",
    r"\bsys\s*\.\s*exit\b",
    r"\b(yield|await)\b",
    r":=",
))

_FENCE = re.compile(r"```[^\n\r]*\r?\n(.*?)\r?\n```", re.DOTALL)
_PH_PARENS = re.compile(r"\(\s*" + re.escape(PLACEHOLDER) + r"\s*\)")


def prompt_hashes() -> dict:
    """sha256 of each arm's system and user template, recorded in the protocol and the run manifest."""
    return {arm: hashlib.sha256(json.dumps(PROMPTS[arm]).encode("utf-8")).hexdigest() for arm in ARMS}


def code_with_placeholder(source: str, site: Site) -> str:
    """The module with the site's span replaced by the placeholder; LLMorpheus's whitespace
    normalisation inside parentheses; cut to the placeholder line ± 100 lines if longer than 200."""
    code = splice(source, site, PLACEHOLDER)
    code = _PH_PARENS.sub("(" + PLACEHOLDER + ")", code)
    lines = code.split("\n")
    if len(lines) > CONTEXT_MAX_LINES:
        idx = next(i for i, ln in enumerate(lines) if PLACEHOLDER in ln)
        lines = lines[max(0, idx - CONTEXT_HALF):min(len(lines), idx + CONTEXT_HALF)]
    return "\n".join(lines)


def messages(source: str, site: Site, arm: str) -> list[dict]:
    system, user = PROMPTS[arm]
    return [{"role": "system", "content": system},
            {"role": "user", "content": user.format(code=code_with_placeholder(source, site), orig=site.original)}]


def parse_options(text: str) -> list[str]:
    """The contents of the fenced code blocks of an answer, in order, at most three (LLMorpheus's
    regex, also accepting CRLF and a language tag after the fence)."""
    return [m.group(1) for m in _FENCE.finditer(text or "")][:MAX_OPTIONS]


def _strip_redundant_args(site: Site, repl: str) -> str:
    """Callee site: an answer such as ``obj.other(x, y)`` that repeats the call's own arguments is
    reduced to ``obj.other`` (LLMorpheus's removeRedundantArgs)."""
    if site.subkind != "callee" or "(" not in repl:
        return repl
    try:
        node = ast.parse(repl, mode="eval").body
    except SyntaxError:
        return repl
    if isinstance(node, ast.Call) and site.call_args is not None:
        args = ast.dump(ast.Tuple(elts=list(node.args) + list(node.keywords), ctx=ast.Load()))
        if args == site.call_args:
            seg = ast.get_source_segment(repl, node.func)
            if seg:
                return seg
    return repl


def _masked_dump(tree: ast.AST, site: Site) -> str:
    """``ast.dump`` of the tree with the site's anchor (or its masked fields) replaced by a sentinel."""
    t = copy.deepcopy(tree)
    sentinel = ast.Name(id="__SITE__", ctx=ast.Load())
    if site.mask is None:
        *parent_path, (fname, idx) = site.anchor
        parent = node_at(t, parent_path)
        if idx is None:
            setattr(parent, fname, sentinel)
        else:
            getattr(parent, fname)[idx] = sentinel
    else:
        anchor = node_at(t, site.anchor)
        for f in site.mask:
            setattr(anchor, f, [sentinel] if isinstance(getattr(anchor, f), list) else sentinel)
    return ast.dump(t, include_attributes=False)


def scope_ok(reference_tree: ast.AST, mutant_tree: ast.AST, site: Site) -> bool:
    """True if the mutant differs from the reference only at the site's anchor: the anchor path
    must exist in the mutant (same node type when only some fields may change) and both trees
    must be equal once the anchor is masked."""
    try:
        node_at(mutant_tree, site.anchor)
        if site.mask is not None and type(node_at(mutant_tree, site.anchor)) is not type(node_at(reference_tree, site.anchor)):
            return False
        return _masked_dump(reference_tree, site) == _masked_dump(mutant_tree, site)
    except LookupError:
        return False


def validate(source: str, site: Site, option: str, reference_tree: Optional[ast.AST] = None) -> dict:
    """One option through the funnel. Returns {"status", "replacement", "code"?}."""
    repl = option.strip()
    if "\n" in repl or "\r" in repl:
        return {"status": "multi_line", "replacement": repl}
    repl = _strip_redundant_args(site, repl)
    if repl == site.original.strip():
        return {"status": "identical", "replacement": repl}
    if any(p.search(repl) and not p.search(site.original) for p in DENIED):
        return {"status": "denied", "replacement": repl}
    code = splice(source, site, repl)
    try:
        mtree = parse(code)
    except (SyntaxError, ValueError):
        return {"status": "syntax", "replacement": repl}
    rtree = reference_tree if reference_tree is not None else parse(source)
    if not scope_ok(rtree, mtree, site):
        return {"status": "scope", "replacement": repl}
    if ast.dump(mtree, include_attributes=False) == ast.dump(rtree, include_attributes=False):
        return {"status": "identical", "replacement": repl}
    return {"status": "ok", "replacement": repl, "code": code}


# ---------------------------------------------------------------------------
# static flags (recorded for every source; never filters)
# ---------------------------------------------------------------------------

_BUILTINS = set(dir(builtins)) | {"__class__", "__name__", "__file__"}


def _module_names(tree: ast.Module) -> set[str]:
    names = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names |= {(a.asname or a.name).split(".")[0] for a in node.names}
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                names |= {n.id for n in ast.walk(t) if isinstance(n, ast.Name)}
        elif isinstance(node, (ast.If, ast.Try, ast.With)):
            for sub in ast.walk(node):
                if isinstance(sub, (ast.Import, ast.ImportFrom)):
                    names |= {(a.asname or a.name).split(".")[0] for a in sub.names}
                elif isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                    names.add(sub.id)
    return names


def _function_names(fn: ast.AST) -> set[str]:
    names = set()
    for node in ast.walk(fn):
        if isinstance(node, ast.arg):
            names.add(node.arg)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            names.add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node is not fn:
            names.add(node.name)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            names.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names |= {(a.asname or a.name).split(".")[0] for a in node.names}
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            names |= set(node.names)
    return names


def _enclosing(tree: ast.Module, path) -> tuple[Optional[ast.AST], Optional[ast.ClassDef]]:
    fn = cls = None
    cur = tree
    for fname, idx in path:
        val = getattr(cur, fname)
        cur = val[idx] if idx is not None else val
        if isinstance(cur, ast.ClassDef):
            cls = cur
        elif isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
            fn = cur
    return fn, cls


def _class_attrs(cls: ast.ClassDef) -> set[str]:
    attrs = set()
    for node in ast.walk(cls):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            attrs.add(node.name)
        elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in ("self", "cls") \
                and isinstance(node.ctx, (ast.Store, ast.Del)):
            attrs.add(node.attr)
    for node in cls.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                attrs |= {n.id for n in ast.walk(t) if isinstance(n, ast.Name)}
    return attrs


def flags_for_tree(tree: ast.Module, region: list[ast.AST]) -> dict:
    """Flags for the code inside ``region`` (nodes of ``tree``):

    * ``unbound_name``: a loaded name bound nowhere in scope (builtins, module level, the
      enclosing function, or a comprehension or lambda inside the region);
    * ``unknown_self_attr``: ``self.x`` read where the class assigns or defines no ``x`` (only for
      classes without base classes other than ``object``, whose inherited attributes are known).
    The same function flags whole-source and operator mutants (on their edited nodes), so the
    flag sensitivity treats every source alike.
    """
    return _flags(tree, region)


def _flags(tree: ast.Module, region: list[ast.AST]) -> dict:
    if not region:
        return {"unbound_name": [], "unknown_self_attr": []}
    paths = {}
    stack = [(tree, ())]
    targets = {id(r) for r in region}
    while stack and len(paths) < len(targets):
        node, path = stack.pop()
        if id(node) in targets:
            paths[id(node)] = path
        for fname, val in ast.iter_fields(node):
            if isinstance(val, ast.AST):
                stack.append((val, path + ((fname, None),)))
            elif isinstance(val, list):
                stack.extend((v, path + ((fname, i),)) for i, v in enumerate(val) if isinstance(v, ast.AST))
    fn, cls = _enclosing(tree, paths.get(id(region[0]), ()))
    bound = _BUILTINS | _module_names(tree) | (_function_names(fn) if fn is not None else set())
    unbound, unknown = set(), set()
    plain_class = cls is not None and all(isinstance(b, ast.Name) and b.id == "object" for b in cls.bases)
    known = _class_attrs(cls) if cls is not None else set()
    for r in region:
        local = {n.id for n in ast.walk(r) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        local |= {a.arg for n in ast.walk(r) if isinstance(n, ast.Lambda) for a in ast.walk(n.args) if isinstance(a, ast.arg)}
        for n in ast.walk(r):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in bound and n.id not in local:
                unbound.add(n.id)
            if plain_class and isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "self" \
                    and isinstance(n.ctx, ast.Load) and n.attr not in known and not n.attr.startswith("__"):
                unknown.add(n.attr)
    return {"unbound_name": sorted(unbound), "unknown_self_attr": sorted(unknown)}


def site_flags(code: str, site: Site) -> dict:
    """Static flags of a validated site mutant: the region is the node at the site's anchor (or its
    masked fields) in the mutant."""
    tree = parse(code)
    anchor = node_at(tree, site.anchor)
    if site.mask is None:
        region = [anchor]
    else:
        region = []
        for f in site.mask:
            v = getattr(anchor, f)
            region += [x for x in v if isinstance(x, ast.AST)] if isinstance(v, list) else ([v] if isinstance(v, ast.AST) else [])
    return _flags(tree, region)

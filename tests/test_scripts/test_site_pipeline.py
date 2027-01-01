"""Feature 1 scripts (protocol 10.19): attempts, the no-answer policy, summary, export, compare."""

import asyncio
import json
import sys
from argparse import Namespace
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import freeze_sites as fs  # noqa: E402
import run_site_mutation as rsm  # noqa: E402
import site_common as sc  # noqa: E402

from meta_real_eval.oracles.fault_groups import build_groups  # noqa: E402
from meta_real_eval.rq1 import location_mutator as lm  # noqa: E402
from meta_real_eval.rq1.mutation_sites import coverage, enumerate_sites, operator_point_spans  # noqa: E402
from tests.test_rq1.test_mutation_sites import SRC, box_scope  # noqa: E402


def draft_for(tmp_path: Path) -> tuple[Path, dict]:
    sites = enumerate_sites(SRC, box_scope)
    info = {"source": SRC, "sites": sites, "operator_points": operator_point_spans(SRC, []),
            "coverage": coverage(SRC, box_scope, sites)}
    rec = sc.task_draft("T", info, 20261112)
    d = {"prompt_hashes": lm.prompt_hashes(), "tasks": {"T": rec}, "python": "3.12"}
    p = tmp_path / "draft.json"
    p.write_text(json.dumps(d), encoding="utf-8")
    return p, rec


def while_site():
    return next(s for s in enumerate_sites(SRC, box_scope) if s.subkind == "while_test")


def fake_ask(answers):
    calls = []

    async def ask(messages, attempt):
        calls.append(attempt)
        return answers[attempt - 1], {"seed": attempt}
    return ask, calls


def fenced(*opts):
    return "\n".join(f"Option {i}:\n```\n{o}\n```\nbecause." for i, o in enumerate(opts, 1)) + "\nDONE."


def test_run_unit_stops_at_the_first_attempt_with_an_ok_option():
    ask, calls = fake_ask([fenced("s > 100", "s >= (100"), fenced("s >= 100", "s < 100", "s > 100")])
    u = asyncio.run(rsm.run_unit(ask, SRC, while_site(), "S2"))
    assert calls == [1, 2] and u["status"] == "ok" and u["n_ok"] == 2
    assert [r["status"] for r in u["attempts"][0]["results"]] == ["identical", "syntax"]
    assert [r["status"] for r in u["attempts"][1]["results"]] == ["ok", "ok", "identical"]
    ok = u["attempts"][1]["results"][0]
    assert ok["code_sha256"] == sc.sha256(ok["code"]) and ok["flags"] == {"unbound_name": [], "unknown_self_attr": []}


def test_run_unit_gives_up_after_four_attempts_without_an_ok_option():
    ask, calls = fake_ask(["no code here"] * 4)
    u = asyncio.run(rsm.run_unit(ask, SRC, while_site(), "S1"))
    assert calls == [1, 2, 3, 4] and u["status"] == "no_ok" and u["n_ok"] == 0


class FlakyClient:
    def __init__(self, fail_times):
        self.fail_times, self.seeds = fail_times, []

    async def complete_detailed(self, model, messages, **kw):
        self.seeds.append(kw["seed"])
        if len(self.seeds) <= self.fail_times:
            raise TimeoutError("gateway 408")
        return SimpleNamespace(choices=[fenced("s >= 100")], meta={"usage": {"prompt_tokens": 5, "completion_tokens": 7}},
                               finish_reasons=["stop"])


def test_no_answer_policy_same_seed_then_one_redraw_then_missing():
    ok = FlakyClient(fail_times=4)                     # 1 + 3 redos fail, the re-drawn seed answers
    ask = rsm.make_ask(ok, "m", 1, "T", "w", "S1", 100, 0.9)
    text, meta = asyncio.run(ask([], 1))
    assert len(set(ok.seeds[:4])) == 1 and ok.seeds[4] != ok.seeds[0] and meta["redraw"] == 1
    assert len(meta["transport_errors"]) == 4
    gone = FlakyClient(fail_times=99)
    with pytest.raises(rsm.MissingTransport):
        asyncio.run(rsm.make_ask(gone, "m", 1, "T", "w", "S1", 100, 0.9)([], 1))
    assert len(gone.seeds) == 1 + sc.SAME_SEED_REDOS + sc.REDRAWS


def test_transport_errors_are_told_apart_from_refused_requests():
    import httpx
    import openai
    from meta_real_eval.core.llm_client import TransportFailure
    req = httpx.Request("POST", "http://gateway/v1/chat/completions")

    def status(code):
        return openai.APIStatusError("x", response=httpx.Response(code, request=req), body=None)
    assert rsm.is_transport(TransportFailure("no response", []))
    assert rsm.is_transport(openai.APITimeoutError(request=req)) and rsm.is_transport(openai.APIConnectionError(request=req))
    assert all(rsm.is_transport(status(c)) for c in (408, 409, 500, 503))
    assert rsm.is_transport(TimeoutError("408")) and rsm.is_transport(ConnectionError("reset"))
    assert not rsm.is_transport(openai.OpenAIError("Missing credentials. Please pass an `api_key`"))
    assert not any(rsm.is_transport(status(c)) for c in (400, 401, 403, 404, 422))


def test_a_refused_request_is_not_redone_and_stops_the_run(tmp_path, monkeypatch):
    """2026-12-26 pilot log: without credentials every call failed in the client and each was redone as
    'no answer'. A refused request now stops the run at once, and nothing is written."""
    import openai
    draft, rec = draft_for(tmp_path)

    class FakeClient:
        calls = 0

        def __init__(self, llm, cache):
            pass

        async def complete_detailed(self, model, messages, **kw):
            FakeClient.calls += 1
            raise openai.OpenAIError("Missing credentials. Please pass an `api_key`")

    import meta_real_eval.core.llm_client as llm_client
    monkeypatch.setattr(llm_client, "InnkubeClient", FakeClient)
    monkeypatch.setattr(rsm, "sources_for", lambda cfg, args, d: {"T": SRC})
    args = Namespace(draft=draft, out=tmp_path / "pilot", model="m", max_concurrent=1, max_tokens=50, temperature=0.9,
                     s=6, tasks="all", ungated=True)
    cfg = SimpleNamespace(extensions=SimpleNamespace(seed=20261112))
    with pytest.raises(rsm.RequestRefused, match="OpenAIError: Missing credentials"):
        asyncio.run(rsm.run(args, cfg, SimpleNamespace(llm=None)))
    assert FakeClient.calls <= 2 * len(sc.drawn_site_ids(rec, 6))     # at most one call per unit: no redo
    assert not list(args.out.rglob("units/**/*.json"))


def test_run_refuses_to_start_without_gateway_credentials():
    with pytest.raises(SystemExit, match="INNKUBE_API_KEY and INNKUBE_BASE_URL not set"):
        rsm.require_credentials({})
    with pytest.raises(SystemExit, match="INNKUBE_API_KEY not set"):
        rsm.require_credentials({"INNKUBE_API_KEY": "", "INNKUBE_BASE_URL": "http://gw"})
    assert rsm.require_credentials({"INNKUBE_API_KEY": "k", "INNKUBE_BASE_URL": "http://gw"}) is None


def test_recheck_accepts_a_stored_ok_option_and_catches_tampering():
    """G3b: an ok option is re-checked on the stored code, independently of the run's own check."""
    from meta_real_eval.rq1.mutation_sites import parse
    site, rtree = while_site(), parse(SRC)
    ok = lm.validate(SRC, site, "s >= 100")
    assert ok["status"] == "ok" and rsm.recheck_option(SRC, rtree, site, ok) is None
    outside = {**ok, "code": ok["code"].replace("class", "class ", 1)}               # an edit outside the span
    assert rsm.recheck_option(SRC, rtree, site, outside) == "bytes outside the site differ"
    assert rsm.recheck_option(SRC, rtree, site, {**ok, "replacement": "s > 100"}) == \
        "the span does not hold the stored one-line replacement"
    broken = {"code": SRC.encode()[:site.start].decode() + "s >=" + SRC.encode()[site.end:].decode(), "replacement": "s >="}
    assert rsm.recheck_option(SRC, rtree, site, broken) == "does not parse"
    same = {"code": SRC, "replacement": site.original}
    assert rsm.recheck_option(SRC, rtree, site, same) == "same program as the reference"


def test_seeds_differ_by_arm_model_attempt_and_redraw():
    base = sc.request_seed(1, "T", "w", "S1", "m", 1)
    assert base == sc.request_seed(1, "T", "w", "S1", "m", 1)
    others = {sc.request_seed(1, "T", "w", "S2", "m", 1), sc.request_seed(1, "T", "w", "S1", "n", 1),
              sc.request_seed(1, "T", "w", "S1", "m", 2), sc.request_seed(1, "T", "w", "S1", "m", 1, 1)}
    assert base not in others and len(others) == 4


def write_unit(out, model, site, arm, status_codes):
    results = []
    for code in status_codes:
        if code is None:
            results.append({"status": "syntax", "replacement": "x"})
        else:
            results.append({"status": "ok", "replacement": "x", "code": code, "flags": {}})
    sc.write_json_atomic(sc.unit_path(out, model, "T", site.site_id, arm),
                         {"task": "T", "site_id": site.site_id, "kind": site.kind, "subkind": site.subkind, "arm": arm,
                          "model": model, "status": "ok", "attempts": [{"attempt": 1, "n_options": len(results),
                                                                         "results": results, "meta": {}}]})


def test_summary_coverage_rule_and_export_feed_build_groups(tmp_path):
    draft, rec = draft_for(tmp_path)
    by_id = sc.sites_by_id(rec)
    prim = [by_id[i] for i in rec["draws"]["primary"][:6]]
    out = tmp_path / "pilot"
    w = while_site()
    m1 = lm.validate(SRC, w, "s >= 100")["code"]
    m2 = lm.validate(SRC, w, "s > 101")["code"]
    for model in ("a", "b"):
        write_unit(out, model, prim[0], "S2", [m1, None])
        write_unit(out, model, prim[1], "S2", [m2])
        write_unit(out, model, prim[0], "S1", [m1])
    res = rsm.summary(Namespace(draft=draft, out=out))
    assert res["coverage_rule"][6] == {"tasks": 1, "qualified": 1, "share": 1.0} and res["chosen_S"] == 6
    assert res["coverage_rule_met"] and res["coverage_at_chosen_S"] == 1.0
    assert res["attempts"]["a|S2"] == {"units": 2, "attempts_per_unit": 1.0, "share_units_ok": 1.0}
    assert res["funnel"]["a|S2|" + prim[0].kind]["ok"] >= 1
    exp = rsm.export(Namespace(draft=draft, out=out))
    recs = [json.loads(line) for line in Path(exp["file"]).read_text(encoding="utf-8").splitlines()]
    assert exp["records"] == 6 and {r["source"] for r in recs} == {"llm_site"}
    groups = build_groups(recs)["T"]
    assert len(groups) == 2                                    # m1 (both models, both arms) and m2
    assert any(len(g["members"]) == 4 for g in groups.values())


def test_summary_rule_fails_when_one_model_has_too_few_programs(tmp_path):
    draft, rec = draft_for(tmp_path)
    by_id = sc.sites_by_id(rec)
    out = tmp_path / "pilot"
    code = lm.validate(SRC, while_site(), "s >= 100")["code"]
    write_unit(out, "a", by_id[rec["draws"]["primary"][0]], "S2", [code])
    res = rsm.summary(Namespace(draft=draft, out=out))
    assert res["coverage_rule"][6]["qualified"] == 0
    # no S in {6, 9, 12} meets the rule: S = 12, and the coverage reached is reported (10.19 §8)
    assert not res["coverage_rule_met"] and res["chosen_S"] == 12 and res["coverage_at_chosen_S"] == 0.0


def test_compare_reports_differences(tmp_path, capsys):
    draft, _ = draft_for(tmp_path)
    other = json.loads(draft.read_text(encoding="utf-8"))
    assert fs.compare(Namespace(a=draft, b=draft)) == 0
    other["tasks"]["T"]["sites"] = other["tasks"]["T"]["sites"][1:]
    p = tmp_path / "other.json"
    p.write_text(json.dumps(other), encoding="utf-8")
    assert fs.compare(Namespace(a=draft, b=p)) == 1
    assert "sites differs" in capsys.readouterr().out


def test_run_command_with_a_fake_client_writes_units_resumes_and_redoes_units_without_an_answer(tmp_path, monkeypatch):
    """10.19 §4 (as RQ5, 10.18): a unit whose calls get no answer is not written; a rerun redoes it."""
    draft, rec = draft_for(tmp_path)
    dead = rec["draws"]["primary"][0]                     # every call for this site gets no answer, until healed

    class FakeClient:
        calls = 0
        healed = False

        def __init__(self, llm, cache):
            pass

        async def complete_detailed(self, model, messages, **kw):
            FakeClient.calls += 1
            if dead in kw["cache_salt"] and not FakeClient.healed:
                raise TimeoutError("408")
            return SimpleNamespace(choices=[fenced("None", "0")], meta={"usage": {"prompt_tokens": 3}},
                                   finish_reasons=["stop"])

    import meta_real_eval.core.llm_client as llm_client
    monkeypatch.setattr(llm_client, "InnkubeClient", FakeClient)
    monkeypatch.setattr(rsm, "sources_for", lambda cfg, args, d: {"T": SRC})
    args = Namespace(draft=draft, out=tmp_path / "pilot", model="m", max_concurrent=2, max_tokens=50, temperature=0.9,
                     s=6, tasks="all", ungated=True)
    cfg = SimpleNamespace(extensions=SimpleNamespace(seed=20261112))
    res = asyncio.run(rsm.run(args, cfg, SimpleNamespace(llm=None)))
    n_units = 2 * len(sc.drawn_site_ids(rec, 6))
    assert res["units"] == n_units and res["no_answer_not_written"] == 2
    assert not sc.unit_path(args.out, "m", "T", dead, "S1").exists()           # not written: not a model outcome
    assert FakeClient.calls >= 2 * (1 + sc.SAME_SEED_REDOS + sc.REDRAWS)        # same seed x4, then one redraw
    summ = rsm.summary(Namespace(draft=draft, out=args.out, s=6))
    assert summ["units_missing_transport"] == {"m|S1": 1, "m|S2": 1}
    FakeClient.healed = True                                                    # the gateway answers again
    again = asyncio.run(rsm.run(args, cfg, SimpleNamespace(llm=None)))
    assert again["skipped"] == n_units - 2 and "no_answer_not_written" not in again
    assert json.loads(sc.unit_path(args.out, "m", "T", dead, "S1").read_text(encoding="utf-8"))["status"] in ("ok", "no_ok")
    first = FakeClient.calls
    third = asyncio.run(rsm.run(args, cfg, SimpleNamespace(llm=None)))
    assert third["skipped"] == n_units and FakeClient.calls == first           # resume: nothing re-sent
    assert rsm.summary(Namespace(draft=draft, out=args.out, s=6))["units_missing_transport"] == {}


def test_token_budget_stops_new_units_and_a_later_run_finishes_them(tmp_path, monkeypatch):
    """10.19 §4: once the model's units have used the budget, no unit starts; nothing is written for
    the units not started, and a later run (after the author decides) does them."""
    draft, rec = draft_for(tmp_path)

    class FakeClient:
        def __init__(self, llm, cache):
            pass

        async def complete_detailed(self, model, messages, **kw):
            return SimpleNamespace(choices=[fenced("None", "0")], meta={"usage": {"prompt_tokens": 3, "completion_tokens": 2}},
                                   finish_reasons=["stop"])

    import meta_real_eval.core.llm_client as llm_client
    monkeypatch.setattr(llm_client, "InnkubeClient", FakeClient)
    monkeypatch.setattr(rsm, "sources_for", lambda cfg, args, d: {"T": SRC})
    args = Namespace(draft=draft, out=tmp_path / "pilot", model="m", max_concurrent=1, max_tokens=50, temperature=0.9,
                     s=6, tasks="all", ungated=True, token_budget=12)
    cfg = SimpleNamespace(extensions=SimpleNamespace(seed=20261112))
    n_units = 2 * len(sc.drawn_site_ids(rec, 6))
    res = asyncio.run(rsm.run(args, cfg, SimpleNamespace(llm=None)))
    written = list((args.out / "units" / "m").rglob("*.json"))
    assert res["not_started_budget"] > 0 and len(written) == n_units - res["not_started_budget"]
    assert 12 <= res["tokens_spent_no_cache"] <= 12 + 4 * 5               # overshoot: at most one unit in flight
    assert sum(rsm.unit_tokens(json.loads(f.read_text(encoding="utf-8"))) for f in written) == res["tokens_spent_no_cache"]
    args.token_budget = None
    again = asyncio.run(rsm.run(args, cfg, SimpleNamespace(llm=None)))
    assert again["skipped"] == len(written) and "not_started_budget" not in again
    assert len(list((args.out / "units" / "m").rglob("*.json"))) == n_units


def test_unit_tokens_ignores_cache_hits():
    u = {"attempts": [{"meta": {"usage": {"prompt_tokens": 10, "completion_tokens": 5}}},
                      {"meta": {"usage": {"prompt_tokens": 10, "completion_tokens": 5}, "cache_hit": True}},
                      {"meta": {}}]}
    assert rsm.unit_tokens(u) == 15 and rsm.unit_tokens({"attempts": []}) == 0


def test_draft_with_other_prompts_is_refused(tmp_path):
    draft, _ = draft_for(tmp_path)
    d = json.loads(draft.read_text(encoding="utf-8"))
    d["prompt_hashes"]["S1"] = "0" * 64
    draft.write_text(json.dumps(d), encoding="utf-8")
    with pytest.raises(SystemExit):
        rsm.load_draft(draft)


def test_hand_check_sample_is_seeded_stratified_and_shows_no_outcome(tmp_path):
    import f1_hand_check as hc
    draft, rec = draft_for(tmp_path)
    by_id = sc.sites_by_id(rec)
    out = tmp_path / "pilot"
    w = while_site()
    codes = [lm.validate(SRC, w, f"s > {100 + i}")["code"] for i in range(1, 9)]
    prim = [by_id[i] for i in rec["draws"]["primary"][:4]]
    for model in ("a", "b"):
        for arm in ("S1", "S2"):
            for k, site in enumerate(prim):
                write_unit(out, model, site, arm, [None, codes[k]])          # first option fails, second is ok
    rows = hc.ok_options(out)
    assert len(rows) == 16 and all(r["id"].endswith("-o1") for r in rows)
    chosen = hc.sample(rows, n=6, seed=1)
    assert chosen == hc.sample(rows, n=6, seed=1) and len(chosen) == 6
    strata = {(r["model"], r["arm"]) for r in chosen}
    assert len(strata) == 4                                                  # 6 // 4 = 1 per stratum, then filled
    text = hc.sheet(chosen, json.loads(draft.read_text(encoding="utf-8")))
    assert text.count("## ") == 6 and "killed" not in text.lower() and "passed" not in text.lower()

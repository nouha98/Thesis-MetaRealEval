"""RQ5 analysis on fake graded data (decisions 10.17 §8, §11 step 5, §20): weights, bootstrap, reading, missing
grading, secondary conditioning, B − C pairing, self-repair filter, curves, single tier."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import analyze_rq5 as an  # noqa: E402
from meta_real_eval.analysis.statistics import paired_cluster_bootstrap  # noqa: E402

LOC = {"changed_lines": 1, "within_fault_functions": True}
GRADE = {
    "R": dict(v_pass=True, p_pass=True, restoration=True, full=True, missing=False, tampered=False, exact=True),
    "O": dict(v_pass=True, p_pass=False, restoration=False, full=False, missing=False, tampered=False, exact=False),
    "F": dict(v_pass=False, p_pass=False, restoration=False, full=False, missing=False, tampered=False, exact=False),
    "M": dict(v_pass=False, p_pass=False, restoration=False, full=False, missing=True, tampered=False, exact=False),
}


def inst(task, gid, tier="main", source="operator", models=(), g_tier="no-G", arm_c=False, **kw):
    return {"instance_id": f"{task}/{gid}", "task": task, "group_id": gid, "tier": tier, "source": source,
            "models": list(models), "g_tier": g_tier, "arm_c": arm_c, "stratum": kw.get("stratum", "csn"),
            "side": kw.get("side", "held_out"), "primary_d3": kw.get("d3", False), "visibility_v": 1.0,
            "p_strength": kw.get("p_strength", 0.5), "p_informative": {"flag": kw.get("p_inf", True)},
            "excluded_size": False}


def call(arm, j, v_pass, code="x = 1\n", tokens=100):
    return {"arm": arm, "call": j, "code": code, "v_pass": v_pass, "meta": {"usage": {"total_tokens": tokens}}}


def write(tmp_path, instances, units):
    """units: (instance, model, run, A grade, B grade, c1 passes V, A submission call, B submission call) or
    (instance, model, run, "C", C grade, C submission call)."""
    out = tmp_path / "out"
    graded = {}
    for u in units:
        i = u[0]
        t = graded.setdefault(i["task"], {"task": i["task"], "baselines": {}, "units": [], "grades": {}})
        t["baselines"][i["instance_id"]] = {"noop": f"{i['instance_id']}|F", "revert": f"{i['instance_id']}|R"}
        for code, g in GRADE.items():
            t["grades"][f"{i['instance_id']}|{code}"] = {**g, "gaming": [], "locality": LOC,
                                                         "d": {"detect": 0, "masked": 0}, "g": None}
        if u[3] == "C":
            _, model, run, _, gc, jc = u
            calls = [call("C", j, j == jc and gc != "F") for j in range(1, jc + 1)]
            unit = {"calls": calls, "overflow": {"C": None}, "submission": {"C": {"call": jc, "code": "x"}}}
            leaf, kind, subs, single = "C", "C", {"C": f"{i['instance_id']}|{gc}"}, None
        else:
            _, model, run, ga, gb, c1, ja, jb = u
            calls = [call("shared", 1, c1)]
            calls += [call("A", j, j == ja and ga != "F") for j in range(2, ja + 1)]
            calls += [call("B", j, j == jb and gb != "F") for j in range(2, jb + 1)]
            unit = {"calls": calls, "overflow": {"A": None, "B": None},
                    "submission": {"A": {"call": ja, "code": "a"}, "B": {"call": jb, "code": "b"}}}
            leaf, kind = i["group_id"], "AB"
            subs = {"A": f"{i['instance_id']}|{ga}", "B": f"{i['instance_id']}|{gb}"}
            single = f"{i['instance_id']}|{'R' if c1 else 'F'}"
        f = out / "runs" / model / i["task"] / leaf / f"run_{run}.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(unit), encoding="utf-8")
        t["units"].append({"kind": kind, "model": model, "run": run, "instance_id": i["instance_id"],
                           "submissions": subs, "single_shot": single, "overflow": unit["overflow"]})
    (out / "graded").mkdir(parents=True)
    for lab, t in graded.items():
        (out / "graded" / f"{lab}.json").write_text(json.dumps(t), encoding="utf-8")
    return out, {"instances": instances}


@pytest.fixture
def data(tmp_path):
    a1, b1 = inst("T1", "a", arm_c=True), inst("T1", "b", source="llm_whole", models=["m1"], p_inf=False)
    a2 = inst("T2", "a", g_tier="G-strong", arm_c=True, stratum="post_cut-off")
    s3 = inst("T3", "a", tier="single")
    units = [
        # T1, m1: instance a d = (1, 1) -> 1; instance b d = (0, 0) -> 0; model mean 0.5
        (a1, "m1", 0, "R", "F", False, 3, 5), (a1, "m1", 1, "R", "F", False, 2, 5),
        (b1, "m1", 0, "F", "F", False, 5, 5), (b1, "m1", 1, "R", "R", True, 1, 1),
        # T1, m2: instance a d = (1, 0) -> 0.5; instance b d = (0) -> 0; model mean 0.25  => T1 = 0.375
        (a1, "m2", 0, "R", "F", False, 4, 5), (a1, "m2", 1, "O", "O", False, 2, 3),
        (b1, "m2", 0, "F", "F", False, 5, 5),
        # T2: m1 d = 0 (both restore at call 1), m2 d = -1  => T2 = -0.5
        (a2, "m1", 0, "R", "R", True, 1, 1), (a2, "m2", 0, "F", "R", False, 5, 2),
        # single tier: never in the primary
        (s3, "m1", 0, "R", "F", False, 2, 5),
        # C units on the arm-C instances
        (a1, "m1", 0, "C", "F", 5), (a2, "m2", 0, "C", "R", 1),
    ]
    return write(tmp_path, [a1, b1, a2, s3], units)


def test_primary_weights_and_bootstrap(data):
    out, manifest = data
    res = an.analyse(out, manifest)
    p = res["endpoints"]["primary"]
    assert p["estimate"] == pytest.approx((0.375 + -0.5) / 2)          # equal task weights, equal model weights
    assert p["n_tasks"] == 2 and p["n_units"] == 9                      # the single-tier unit is not in the primary
    ref = paired_cluster_bootstrap({"T1": [0.375], "T2": [-0.5]}, n_boot=an.N_BOOT, alpha=0.05, seed=an.SEED)
    assert p["ci95"] == pytest.approx([ref["lo"], ref["hi"]])            # same draws as the shared helper
    ref90 = paired_cluster_bootstrap({"T1": [0.375], "T2": [-0.5]}, n_boot=an.N_BOOT, alpha=0.10, seed=an.SEED)
    assert p["ci90"] == pytest.approx([ref90["lo"], ref90["hi"]])
    assert p["reading"] == "inconclusive" and set(res["endpoints"]["secondary"]) == {
        "1_restoration_call1_fails", "2_v_pass", "3_overfitting", "4_full_on_g_strong", "5_b_minus_c"}
    assert all("p_adjusted" in v["holm"] for v in res["endpoints"]["secondary"].values())
    md = an.report_lines(res)
    assert any("reading (δ = 0.05): inconclusive" in line for line in md)


@pytest.mark.parametrize("est,ci95,ci90,want", [
    (0.10, [0.06, 0.14], [0.07, 0.13], "A better"),
    (-0.10, [-0.14, -0.06], [-0.13, -0.07], "B better"),
    (0.01, [-0.02, 0.04], [-0.015, 0.035], "practically equivalent"),
    (0.03, [0.01, 0.05], [0.015, 0.045], "practically equivalent"),     # listed order: equivalence before "small"
    (0.04, [0.01, 0.07], [0.015, 0.065], "different but small"),
    (0.02, [-0.05, 0.09], [-0.04, 0.08], "inconclusive"),
])
def test_reading_rule(est, ci95, ci90, want):
    assert an.reading(est, ci95, ci90) == want


def test_missing_grading_is_dropped_then_counted_as_failure(tmp_path):
    a1, a2 = inst("T1", "a"), inst("T2", "a")
    out, manifest = write(tmp_path, [a1, a2], [(a1, "m1", 0, "M", "F", False, 2, 5), (a1, "m1", 1, "R", "F", False, 2, 5),
                                               (a2, "m1", 0, "F", "F", False, 5, 5)])
    res = an.analyse(out, manifest)
    assert res["endpoints"]["primary"]["n_units"] == 2
    assert res["endpoints"]["primary"]["estimate"] == pytest.approx((1.0 + 0.0) / 2)
    assert res["sensitivities"]["missing_as_failure"]["estimate"] == pytest.approx((0.5 + 0.0) / 2)
    assert res["descriptive"]["arms"]["A"]["missing_grading"] == 1


def test_secondary_conditioning_pairing_and_filters(data):
    out, manifest = data
    res = an.analyse(out, manifest)
    s = res["endpoints"]["secondary"]
    assert s["1_restoration_call1_fails"]["n_units"] == 7               # the two call-1 V-passes are left out
    assert s["4_full_on_g_strong"]["n_tasks"] == 1                      # only T2 is G-strong
    # B − C: T1 (m1, run 0): B F, C F -> 0; T2 (m2, run 0): B R, C R -> 0
    assert s["5_b_minus_c"]["n_units"] == 2 and s["5_b_minus_c"]["estimate"] == 0.0
    sens = res["sensitivities"]
    assert sens["without_self_repair"]["n_units"] == 7                  # (T1/b, m1) are the model's own fault
    assert sens["p_informative_only"]["n_units"] == 6
    assert sens["post_cut_off_only"]["n_tasks"] == 1
    assert sens["model_m2"]["estimate"] == pytest.approx((0.25 + -1.0) / 2)


def test_descriptive_curves_and_single_tier(data):
    out, manifest = data
    d = an.analyse(out, manifest)["descriptive"]
    a = d["curves"]["A"]["by_calls"]
    assert [a[j] <= a[j + 1] for j in range(1, 5)] == [True] * 4
    assert a[5] == pytest.approx(d["arms"]["A"]["restoration"]["task_weighted"])
    assert d["curves"]["A"]["by_tokens"][320_000] == pytest.approx(a[5])
    assert d["arms"]["A"]["overfit_among_v_pass"] == {"k": 1, "n": 6}
    assert d["baselines"] == {"instances": 3, "noop_fails_v": 3, "noop_fails_p": 3, "revert_passes_all": 3}
    assert d["single_tier"]["A"]["plausible_v"]["n"] == 1 and "C" in d["arms"]
    assert d["process"]["A"]["format_errors"] == 0 and d["cost"]["m1"]["calls_shared"] == 6          # cost counts every unit run, single tier too


def test_single_tier_from_its_own_folder(tmp_path):
    a1, s3 = inst("T1", "a"), inst("T3", "a", tier="single")
    out, manifest = write(tmp_path / "m", [a1, s3], [(a1, "m1", 0, "R", "F", False, 2, 5)])
    sout, _ = write(tmp_path / "s", [a1, s3], [(s3, "m1", 0, "R", "F", False, 2, 5)])
    res = an.analyse(out, manifest, single_out=sout)
    assert res["endpoints"]["primary"]["n_units"] == 1                  # never pooled with the main tier
    assert res["descriptive"]["single_tier"]["A"]["plausible_v"]["n"] == 1
    assert res["descriptive"]["baselines"]["instances"] == 1
    assert any("Single-killer tier" in line for line in an.report_lines(res))
    with pytest.raises(SystemExit):
        an.analyse(out, manifest, single_out=out)                       # the single folder holds that tier only


def test_d_not_counted_where_the_reference_diverges(tmp_path):
    a1, s3 = inst("T1", "a"), inst("T3", "a", tier="single")
    out, manifest = write(tmp_path / "m", [a1, s3], [(a1, "m1", 0, "R", "F", False, 2, 5)])
    sout, _ = write(tmp_path / "s", [a1, s3], [(s3, "m1", 0, "R", "F", False, 2, 5)])
    f = sout / "graded" / "T3.json"
    t = json.loads(f.read_text(encoding="utf-8"))
    for g in t["grades"].values():
        g["d"] = {"detect": 4, "masked": 0}                             # unstable D pool: the reference diverges too
    f.write_text(json.dumps(t), encoding="utf-8")
    res = an.analyse(out, manifest, single_out=sout)
    d = res["descriptive"]
    assert d["d_reference_diverges"] == ["T3"]
    assert d["single_tier"]["A"]["d_divergence"] == {"k": 0, "n": 0}
    assert d["arms"]["A"]["d_divergence"] == {"k": 0, "n": 1}          # the main tier is unaffected
    assert any("diverges from itself on D: T3." in line for line in an.report_lines(res))


def test_rq2_stored_baseline():
    i1 = {**inst("T1", "a"), "v_tests": ["t1"], "p_tests": ["t2", "t3"]}
    i2 = {**inst("T2", "a"), "v_tests": ["t1"], "p_tests": ["t2"]}
    valid = {"T1": {"t1": "valid_behavioural", "t2": "valid_behavioural", "t3": "valid_exception_oracle"},
             "T2": {"t1": "valid_behavioural", "t2": "valid_behavioural"}}
    ok, exc = "ordinary_pass", "expected_exception"
    mem = lambda model, rel="original": {"relation": rel, "model": model, "index": 0}  # noqa: E731
    sols = {"T1": [{"p_outcomes": {"t1": ok, "t2": ok, "t3": exc}, "members": [mem("m1"), mem("m1"), mem("m1", "persona")]},
                   {"p_outcomes": {"t1": ok, "t2": ok, "t3": "failed"}, "members": [mem("m1"), mem("m2")]},
                   {"p_outcomes": None, "members": [mem("m2")]}],
            "T2": [{"p_outcomes": {"t1": "failed", "t2": ok}, "members": [mem("m1")]}]}
    r = an.rq2_baseline([i1, i2], sols, valid)
    # T1: m1 3 completions (V 3, V and P 2), m2 1 (V 1, P 0); T2: m1 1 (V 0)
    assert r["completions_by_model"] == {"m1": 4, "m2": 1} and r["completions_without_outcome"] == 1
    assert r["by_model"]["m1"]["restoration"] == {"task_weighted": pytest.approx((2 / 3 + 0) / 2), "k": 2, "n": 4}
    assert r["all"]["plausible_v"]["task_weighted"] == pytest.approx(((1 + 1) / 2 + 0) / 2)
    assert r["all"]["restoration"]["task_weighted"] == pytest.approx(((2 / 3 + 0) / 2 + 0) / 2)
    assert an.rq2_baseline([i1], {}, valid)["tasks_without_coupling_record"] == ["T1"]

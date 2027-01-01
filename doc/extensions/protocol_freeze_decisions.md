# Protocol decisions before freezing (plan rev. 9.1)

*2026-11-12, updated 2026-11-22. Sections 1–8 were written before any confirmatory run. Section 9 (coupling) has since been frozen, run and analysed; its status is in 9.8.*

## 1. Stage 1: remaining execution protections (done)

All generated code runs through one of three paths: `sandbox.execute` (Tier 1 / HumanEval and the HumanEval+ pilot), `sandbox.execute_pytest` (Tier 2 suites, hidden-suite grading) and the forkserver (scenarios, witnesses). Each path is covered by the opt-in policy (`core/exec_policy.py`). Without a policy, every call is the historical `subprocess.run`.

| Protection | Mechanism | Verified by |
|---|---|---|
| Credential separation | Child environment drops credential-like variables. | Canary on all three paths, plus fixtures. |
| Descendant cleanup | The child gets its own session (POSIX) or process group (Windows). On timeout the tree is killed; on POSIX, leftover group members are also killed after exit. | Canary grandchild check. On POSIX it is required on all three paths. |
| Isolated home (generated inputs only) | HOME, temp and XDG variables point to the scenario directory. | Used by the witness runner; grading leaves it off. |
| Protected grading inputs | `core/artifacts.protected_inputs`: inputs are read-only and sha256-checked before and after; `assert_absent` keeps agent working directories free of hidden files. | Tamper fixtures. |
| Runtime canary | `core/canary.require_canary` runs before every extension run and is recorded in `run_manifest.json`. The run aborts on any leak, and on POSIX on any surviving grandchild. | Tests, plus the dev-pilot manifest. |

**Windows result** (local canary):
- Without a policy, all three paths exposed the planted key and a real session token, and all grandchildren survived.
- With the policy, nothing was visible on any path, and `execute` / `execute_pytest` killed the grandchild.
- In forkserver *single* mode (Windows only), a grandchild orphaned by the per-scenario watchdog survives. A job object would fix this; that is out of scope. The canary reports it. freia runs fork mode, where the canary requires tree-kill.

## 2. 157/27 versus 164/34 (saturation report)

The leaderboard compares original, control and paraphrase scores on the same tasks, so every task needs a usable paraphrase score under the RQ2 family-coverage rule.
- Seven Tier 1 tasks fail that rule: HumanEval 32, 93, 113, 116, 130, 132 and 160.
- All seven are discriminating, which gives 164→157 and 34→27.

On the original prompt alone every task can be used:
- the Tier 1 margin is 0.026 on all 164 tasks against 0.124 on the 34 discriminating tasks;
- that is again exactly the discriminating share, 34/164;
- the excluded tasks change the size of the margin, not the mechanism.

Tier 2 drops 3 tasks, 2 of them discriminating. Details are in `doc/saturation/reporting_checks.md`, and the report text now says this.

## 3. Frozen artifacts (`config/extensions_protocol/`)

All were frozen locally without the gate manifest (`gated: false`). `--check` on freia must reproduce them exactly before any Stage 2 result is reported.

| Artifact | Content | sha256 (canonical JSON) |
|---|---|---|
| `cohorts_v1.json` | 24 development tasks; frozen audit order over the 351 others (stratified 173 csn / 178 post_cut-off); evaluation-cohort rule | `21f7b9a5…ffe7d0` |
| `rq3_population_v1.json` | τ_div held-out split, recomputed with the calibration function: 187 / 188, all development tasks in the calibration half. Stored task scores, task- and solution-level definitions, the G4 completion rule | `ba653f0d…f2af2b9` |
| `fault_split_v1.json` | 5,720 stored mutant records in 5,357 fault groups, with their frozen side (detail below) | `bdabf3cb…ad8713` |

**Re-freeze on freia (2026-11-18).** `freeze_protocol.py --check` on freia (gated, Python 3.11) did not reproduce the locally frozen files (Windows, ungated, Python 3.12), for two reasons. Neither consulted any outcome.
1. `rq3_population_v1.json` differed only in the `calibration_record_check` metadata. Locally the calibration record was not available; on freia it is found and the held-out split matches (188 tasks). The population itself was identical.
2. `fault_split_v1.json` differed in the group ids of tasks whose code has f-strings with quotes inside the braces (first case: `RCE_post_snippet_128`). `ast.unparse` writes these differently in 3.11 and 3.12 (PEP 701), so the normalised programs, and with them the group ids, depend on the interpreter.

The artifacts were therefore re-frozen **on freia, gated, Python 3.11**, the environment of every authoritative run. They are reproducible there with `--check`; a local 3.12 `--check` is expected to differ for those tasks. Stage 2b solution groups use the same normalisation, so `freeze_coupling.py` and all coupling runs also run on freia. The sha256 values in the table above are those of the local freeze and are superseded by `protocol_manifest.json`.

**Fault split.**
- It is decided from programs only, before any Stage 2 outcome.
- Groups are balanced within each (task, source) stratum, and a keyed coin sets the starting side.
- Counts: LLM 1,192 / 1,192; operator 1,462 / 1,487; mixed 14 / 10.
- Later site mutants are placed by `place_site_mutant`. A mutant identical to a discovery group is excluded from held-out evaluation; one identical to a held-out group joins it; a new program becomes a held-out site group. **The boundary can never move.**

**RQ3 scoring population (frozen).**
- **Task level.** Unit: the task. Score: the stored `pairwise_disagreement_rate`. Primary label: ≥1 RQ3-scored solution passes P and fails canonical H (operational disagreement). Population: held-out tasks, minus audit-reserved tasks, H-ready only. AUC uses the continuous score; sensitivity / specificity / J are computed only at the frozen τ_div = 0.1667.
- **Solution level** (separate analysis). Unit: P-passing RQ3-scored solutions. Score: that solution's disagreement with the other solutions, recomputed from re-executed traces. Metric: AUC with task-cluster bootstrap. τ_div is never applied.

## 4. Scope consequence to state now

Hidden-suite construction (A2) needs a supported contract:
- stdlib-only imports;
- typed or hinted parameters;
- no side-effect imports;
- a specified constructor.

**166 of the 351 evaluation tasks (47%) are supported by the draft contracts**; development tasks: 7 of 24. Runtime checks (reference self-consistency, a P scenario that runs) will lower this further.

So the H-ready cohort for Stage 5 and RQ5 is likely about **100–145 tasks**, and the RQ3 task-level population is likely about **80–90 tasks**, not 188. Unsupported tasks are reported with their reasons:
- 82 import non-stdlib modules;
- 72 have no generatable public method;
- 35 are dataclasses whose skeleton omits the fields;
- 27 have constructor parameters that cannot be generated;
- 25 import side-effect modules.

The coverage limitation goes into the thesis.

*Update 2026-11-22.* The contract review (rules R1–R6, `contract_prereview_tier{A,B,C}.md`) and the usability check leave **98 evaluation tasks with a reviewed, usable contract** (68 rejected), so the H-ready cohort can be at most about 98 tasks and the estimates above are too high.

*Status of the six contracts marked "awaiting user confirmation" (checked against the files 2026-12-12; corrects earlier notes that said all six were in use).* Their reviewer field still says "revision after the usability check; awaiting user confirmation", but the revisions are of two kinds:
- **csn_257, post_14, post_221, post_222: rejected** after the usability check (R2, an undefined name makes the reference raise `NameError`; post_222 also reads an environment variable, R4). They are not among the 98 accepted contracts and are not used by the hidden suite, A3 or the output specifications. They are listed in `coupling_v1.json` only because that file has one entry for each of the 375 tasks.
- **post_249 and post_305: accepted with edits**, and in use: a `choices` constraint for `role` (post_249) and for `action_type` (post_305), taken from the docstrings, plus a `from_dict` hint and own-class observation for post_249. Both belong to the hidden suite H v1 / v1.1 and appear in the A3 targets and output specifications. The author has not confirmed these two revisions. If the author confirms them, only the reviewer text changes; if not, they stay reported as unconfirmed.

## 5. Compatibility check before reusing historical RQ2 samples: cost and feasibility

**Statistical feasibility.** The original and control arms of RQ2 are two independent 10-sample draws from the same prompt and serving period. They are an exact no-drift benchmark for "fresh 10 vs historical 10" (`results_tier2_ext/compat_check_feasibility.json`; 300 random task subsets each).

Probability that the 95% task-cluster CI lies within ±0.03, with zero drift:

| Tasks × 10 fresh samples / model | gemma | qwen38 | qwen36 | pooled | all four pass |
|---|---|---|---|---|---|
| 60 (rev. 9 spec) | 0.96 | 0.67 | 0.42 | 0.99 | **0.30** |
| 120 | 1.00 | 0.97 | 0.88 | 1.00 | **0.85** |
| 200 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

The rev. 9 design (60 tasks) would fail without any drift 70% of the time, so it is underpowered.

**Cost.** Per-completion tokens are from RQ2 v4 metadata: gemma ≈ 480, qwen36 ≈ 4.5k, qwen38 ≈ 16.8k. Throughput is about 2,800 tok/s for qwen38 on 2×H200 and about 2,000 tok/s for qwen36 on 1×A100.

| Option | Completions | qwen38 (2×H200) | qwen36 (1×A100) | gemma (gateway) | Total wall |
|---|---|---|---|---|---|
| Check, 60 tasks | 1,800 | ≈ 1.0 h | ≈ 0.4 h | ≈ 5 min | ≈ 1.5 h + 2 cold starts |
| Check, 120 tasks | 3,600 | ≈ 2.0 h | ≈ 0.8 h | ≈ 10 min | ≈ 3 h + 2 cold starts |
| Fresh pool for the whole RQ5 cohort (≈ 146 tasks × 20 samples × 3 models) | 8,760 | ≈ 4.9 h | ≈ 1.8 h | ≈ 25 min | ≈ 7 h |

**Recommendation: skip reuse and sample fresh.**
- A powered check costs about 40% of fresh sampling for a cohort this small.
- It passes only 85% of the time even with no drift.
- Reuse would mix serving periods inside the repair arm: a historical first candidate followed by fresh repair turns.

The plan keeps the gate as written only if you prefer reuse. In that case it uses **120 tasks** (not 60), with the deterministic checks first.

## 6. Audit sampling design (exact)

- **Population.** The audit-reserved tasks are the **first 20 H-ready tasks in the frozen `audit_order`**: whole tasks, stratified csn / post_cut-off. They are excluded from the Stage 5 and RQ5 confirmatory cohorts.
- **Q1, test validity.** Per audit task, a seeded simple random sample of min(5, admitted) H tests, seed = sha256(seed|audit|task). The reviewer judges each against the docstring and contract: *valid* / *over-specified* / *invalid*.
- **Q2, erroneous rejection.** Per audit task, all RQ2 completions that pass P and fail H. Sample min(5, n) (implementation, first failing H test) pairs, round-robin over models. The reviewer judges each: *true fault* / *erroneous rejection* / *unclear*. Also run every validated reference control on H; any failure is counted.
- **Estimation.**
  - Ratio estimators with inverse-sampling-fraction weights per task (so tasks with many tests are not under-represented).
  - 95% CIs by task-cluster bootstrap, 2,000 replicates.
  - Report n tasks and n items. Wilson intervals are not used, because items within a task are not independent.
  - "Unclear" is bounded both ways (counted as erroneous / as fault).
- **Acceptance (pre-registered).** H is frozen only if both hold:
  - invalid tests: point estimate ≤ 5% and upper bound ≤ 15%;
  - erroneous rejections among audited P-pass/H-fail pairs: point estimate ≤ 10% and upper bound ≤ 25%.

  Otherwise: revise the admission rules **once**, on development tasks only; rebuild; audit the **next 20** H-ready tasks of the frozen order (the first 20 stay excluded). Both rounds are reported.
- **Expected precision.** At most 100 items per question; the cluster-bootstrap half-width will be about ±0.05–0.08. This audit validates the oracle; it is not an estimate of benchmark correctness.

## 7. A3 inclusion rule (exact; A2 stays the default hidden oracle)

The rule is evaluated once, on the **development tasks only**, after the bounded A3 development pilot and before any evaluation-task H construction. The decision is recorded in `config/extensions_protocol/canonical_h_decision.json`.

D = development tasks with ≥1 admitted A2 test. **H = A2 ∪ A3 only if all four hold; otherwise H = A2**, and A3 is reported only as an RQ4c arm.
1. **Validity non-inferiority.** v_A3 ≥ v_A2 − 0.05, where v_X is the audited *valid* share of X's admitted tests on D. All A3 tests are audited; A2 tests are sampled at min(5, n) per task; both use weighted ratio estimates.
2. **No added erroneous rejection.** No validated reference control fails an A3 test. Also, among development RQ2 completions that pass P and all A2 tests but fail ≥1 A3 test (min(5, n) per task audited), there are **0** erroneous rejections, with *unclear* counted as erroneous.
3. **Incremental detection.** A3 detects ≥1 primary-confirmed held-out development group that no A2 test detects, on **≥3 distinct development tasks**.
4. **Feasibility.** The projected evaluation-task A3 cost (development tokens per targeted group × number of targeted evaluation groups, ≤3 per task) is within the ceiling fixed before the A3 pilot. Proposed ceiling: **≤20 H200-GPU-hours** for qwen38 + qwen36, plus ≤5M gateway tokens for gemma.

If A3 joins H, per-model Stage 5 and RQ5 results add the leave-one-model-out H sensitivity.

## 8. Engineering decisions recorded in the plan

- **Engine location.** The witness engine lives in `benchmarks/witness.py`, not `stage0/`: it is class-specific, and the architecture rule keeps that out of RQ code. The new `oracles/` package is added to the architecture-guarded directories.
- **Generation and shrinking.** Hypothesis generates contract-valid scenarios (seeded per task, version pinned). Shrinking is deterministic (step deletion, then argument simplification inside the contract, strictly smaller each round). Replay uses fresh processes: reference twice, mutant twice.
- **Contract drafting.**
  - Parameter types come from the annotation, then the docstring, then literals from P tests the reference passes (strict-xfail tests are ignored), then the default value.
  - Side-effect imports (network, processes, threads, shutil, …) and dataclasses without skeleton fields are unsupported.
  - Generated strings use a path-safe alphabet.
  - Floats are compared with rel 1e-9 / abs 1e-12 by default. Own-class return values are opaque unless documented properties exist (drafted as accessors, for review).
- **Witnesses from P scenarios.** A witness found on a gate-valid P scenario through the API serializer is the D3b "attributed suite kill", so no separate per-test P re-run is needed.

## 9. Stage 2b: mutant–fault coupling (D8). Frozen 2026-11-19; endpoints computed 2026-11-22 (9.8)

*Added 2026-11-17 for supervisor note 2. Order as carried out: this draft → technical pilot (blind to the LLM-vs-operator effect) → our own decisions, recorded here → freeze `coupling_v1.json` on freia (2026-11-19, commit 06eb6a8, spec 7bafb448185f; the SPEC and its sha256 plus the per-task solution-group digests; there is no separate solution-groups file) → full run C2 (job 5371174) → technical report and decisions (9.6, commit 0fa4983) → endpoints (2026-11-22) → review by Gordon together with the results (changes after his feedback are recorded deviations, and both versions are reported).*

**Question.** Are mutants coupled to the incorrect solutions the panel actually wrote, and are LLM mutants more strongly coupled than operator mutants? We follow the research question of Petrovic et al. (ICSE'21, RQ3), not their procedure, because LLM solutions are not historical buggy/fixed pairs. The measure is Chen et al.'s probabilistic coupling (ASE'20). Behavioural deduplication, size equalisation and the null-adjusted lift are **our** extensions.

### 9.1 Test pools (one name each)

| Pool | Content | Observation | Role |
|---|---|---|---|
| **Primary** | P scenarios plus **N = 120** new contract-valid generated scenarios (seed = extension seed + 1; the Stage 2 pool of 40 stays frozen). Stage-2-supported tasks only; every test keeps its source (p / gen). | API-visible only (D1), valid domain only (D2): `witness._level_of(compare(...))` ∈ {(api_visible, valid), (nontermination, valid)} | primary and secondary endpoints |
| **Perturbed-P** | Stage 0 / RQ3 pool (P scenarios plus literal perturbations), all tasks | step results of `observe` / `raises` steps with builtin values or exception types only; **never** `end:<var>` snapshots, `exec`-step tokens, or own-class / opaque values | sensitivity, kept only if it passes the false-detection gate (9.6) |
| **P per-test** | pytest D1 outcomes from `run_suite`, all tasks | gate-valid tests | descriptive; defines *P-pass* and *P-live* |
| **Pool-size check** | primary pool with only the first 40 of the 120 generated scenarios | as primary | robustness |

Why the observation rule matters: the historical full trace stores end-of-scenario state snapshots and object tokens (`forkserver._run_scenario`). Independently written solutions structure their state differently, so a full-trace comparison would flag almost every solution on almost every test, while mutants, which share the reference's internals, would not.

**Validity:** every test needs a reference that is consistent across two runs, and (primary) a `valid` domain. **Weighting:** equal per valid test, so generated scenarios dominate. P-only and generated-only values are reported descriptively. **Detection matrices run twice;** cells that disagree are masked and counted.

### 9.2 Populations

- **Mutants:** the groups of `fault_split_v1.json` (both sides; coupling does not use H). Pure *operator* and pure *llm_whole* groups form the two sources. **Mixed groups (24) are excluded** from the comparison and reported descriptively. K(m) = valid tests that detect m. K = ∅ means *undetected on the pool*.
- **Faults:** all 56,250 RQ2 completions → `build_solution` → per-task solution groups (normalised program), with provenance. D(f) = valid tests that detect f. Categories:
  - near-miss 0 < |D| < |T| (primary);
  - total failure;
  - invalid artifact;
  - *undetected-on-pool* (D = ∅; this does not mean correct).
- **Behavioural deduplication:** near-miss solution groups with the same D form one *fault class*. Within a source, mutant groups with the same K form one *goal*. Redundancy is reported (cf. Petrovic RQ4).
- **Cross-model rule:** an LLM goal is eligible for a fault class only if none of its models produced a member of that class. The rule is applied before deduplication.

### 9.3 Measures

- pc(m, f) = |K ∩ D| / |K|;
- strict ⇔ pc = 1;
- coverage FC(f) = |D ∩ ⋃K| / |D|;
- descriptive: mean pc;
- **Equalisation:** k = min(#operator goals, #eligible LLM goals); PC = the **exact expectation over all size-k subsets** of a source's goals of the max pc (order statistics: Σᵢ v₍ᵢ₎·C(i−1, k−1)/C(n, k)). This is the limit of random size-k draws: deterministic, and no draw seed is needed. Strict share and FC use the same exact expectation.
- **Null:** D's labels permuted **within the p / gen strata**, B = 200. lift = PC − E_null[PC]. The unadjusted PC is always reported.
- Seeds come from sha256(seed | task | class | purpose).

### 9.4 Endpoints

- **Availability** (share of groups with K ≠ ∅, per source) is descriptive here. Its confirmatory test is the E13 / RQ1-robustness row.
- **Conditional population:** supported *evaluation* tasks with ≥ 1 contributing fault class (a near-miss class with ≥1 operator goal and ≥1 eligible LLM goal). Each excluded task gets exactly one reason, in this order:
  1. no_valid_pool
  2. no_near_miss_fault
  3. no_detected_operator
  4. no_detected_llm
  5. no_cross_model_llm
- **Power rule** (fixed now, applied before any outcome): if the conditional population has fewer than **30** tasks, the row is reported as exploratory. *Wording fixed 2026-11-18:* the count is of conditional (contributing) evaluation tasks, read from `--technical` before any endpoint is computed. Below 30, the primary and the three secondary comparisons are reported as estimates with CIs, without confirmatory claims. In either case a non-significant result is not evidence that the sources are equivalent or that coupling is absent. The threshold is a reporting rule, not a power guarantee.

| | |
|---|---|
| **Primary** (confirmatory) | Per-task Δ = lift_LLM − lift_operator (mean over contributing classes). Paired Wilcoxon (the RQ1 helper; zero Δ reported), plus task-cluster bootstrap CI. Two-sided, α = 0.05. |
| **Secondary** (Holm, 3) | (a) strict-coupling share; (b) FC; (c) Petrovic-inspired: among *hidden faults* (all gate-valid P tests pass, D ≠ ∅), the share with a strictly coupled **P-live** mutant. Each compares LLM against operator. |
| **Descriptive** | unadjusted PC; mean pc; P-only and generated-only PC; availability; redundancy; mixed groups; per model; same-model vs cross-model coupling; per operator; by severity; P-pass vs P-fail; csn / post; saturation strata; site mutants (after Stage 3) |
| **Sensitivity** | perturbed-P pool; pool-size check; total failures included; **P-fail faults only** (faults that also fail a gate-valid P test, i.e. confirmed by a benchmark assertion); unstratified null; no behavioural deduplication; un-equalised max. The list is `SPEC["sensitivity"]` and is frozen with it. *Removed 2026-11-18, before the freeze:* "domain_uncertain included". The detection matrix runs valid-domain scenarios only, and on a domain-uncertain scenario the reference's own behaviour is undocumented, so a difference there has no oracle. |

*P-pass* and *P-live* use the pytest outcomes. A P **scenario** can detect a difference that the P test's assertions never check, so it is stronger than the test.

### 9.5 Qualitative review

Sample: 50 contributing fault classes with max pc < 1 for both sources, seeded and stratified by model.

The guide is frozen before the review: weak operator / missing operator / no applicable operator / unclear.

Evidence kept: the diff against the reference, a detecting scenario, and the nearest goal with its pc.

Procedure: the user classifies all 50; a blind second classification of 15 gives Cohen's κ; disagreements are resolved and recorded.

**Guide FROZEN 2026-11-22 (decided by the user before any sampling; not changed once sampling starts).** It supersedes the guide above.
- **Categories:**
  1. reference-specific / not a real fault: the detected difference is on an output that the docstring or contract leaves unspecified, or where the reference contradicts the docstring (e.g. csn_142 returns `''` where the docstring says `None`);
  2. no applicable operator;
  3. missing operator;
  4. weak operator;
  5. unclear.
- **Tie-break** when two categories could apply: take the first in the order above (reference-specific → no applicable operator → missing operator → weak operator → unclear).
- **Population ("uncoupled"):** contributing fault classes with no strictly coupled goal from either source (un-equalised max pc < 1 for operator goals and for cross-model-eligible LLM goals): 98 of 215.
- **Sample:** 50 classes. Strata = provenance pattern (one per single model; one for classes written by several models); proportional allocation (largest remainder); within a stratum, ordered by sha256(extension seed | "qualitative" | task | class id). `scripts/coupling_review_sheet.py`.
- **Sample drawn 2026-11-22** (`results_tier2_ext/coupling/full/qualitative/`): 98 uncoupled classes of 215 contributing; strata gemma4-31b-it 6 of 11, multi-model 6 of 12, qwen36-35b 16 of 31, qwen38-27b 22 of 44; 50 cases from **13 tasks**, 24 of them (48%) from two tasks (post_295: 14, csn_162: 10). Kept as `qualitative_v1/`, never classified.
- **Amendment 2026-11-22 (before any case was classified; decided on the sample's composition only, not its content): per-task cap.** Cases within one task share the reference and the operator set, so they are near-duplicates for this question, and a sample dominated by two tasks answers a narrower question than the task-weighted primary. Rule: the smallest per-task cap that still yields 50 classes; within a task the first classes in the hash order above are kept; the model strata are then applied to the capped pool. Each case carries its inclusion probability and design weight (`weight` in `classification.csv`). **Analysis:** category shares are reported (a) unweighted and (b) re-weighted to the 98-class population with the design weights, both with task-cluster bootstrap intervals.
  *Outcome:* the 98 uncoupled classes sit in 20 tasks (post_295: 24, csn_162: 20, post_185: 9, post_154: 8, the rest ≤ 6). Cap = **5** → capped pool 55 → **50 cases from 18 tasks**, at most 5 per task; the two largest tasks now give 10 of 50 cases (20%, was 48%). Two single-class tasks (csn_51, post_281) fall out in the model allocation from 55 to 50.
- **Raters:** the user classifies all 50 first. Only afterwards is it decided whether a human second rater (Gordon or a colleague) blind-rates 15; the fallback is a fresh AI session that receives only the sheet and this guide, reported as an AI rater. The Claude session that built the sheet is not a rater (it has seen every result).
- **What actually happened (recorded 2026-12-05):** the 50 labels in `classification_final.csv` were proposed by AI passes (B and C, plus 2 changes) and adopted by the user after review on 2026-11-24. There was one rater and no independent second rater (on hold). The distribution 32 weak / 12 reference-specific / 5 missing / 1 unclear is therefore **not a verified result** and is not reported as one.

**Amendment 2026-12-05: written rule for the operator categories (post hoc; written before any revised label).** The supervisor asked whether the failure reasons also apply to LLM mutants. Checking this showed that the guide does not say how to judge a fault with several changes, or what "an applicable operator exists" means. We follow the source of the categories (Just et al. 2014, as used by Petrovic et al. 2021): *weak* means an operator in the set could produce a coupled mutant if it were implemented more broadly; *missing* means the set lacks a standard operator; *no such operator* means no obvious operator exists.
- **Basis:** a class is judged by its failing tests D, not by the size of its diff. An operator can produce a coupled mutant when one single edit of the reference gives a mutant whose failing tests all lie in D (pc = 1). Strict coupling only needs K ⊆ D, so a fault with several changes counts as reproducible when one edit mimics **one** of its changes without failing other tests. The whole fault does not have to be reproduced.
- **weak operator:** pc = 1 is reached by AOR, ROR or SDL at any site (the generator keeps only 5 mutants per operator), or by these operators as Major implements them: ROR also replaces a comparison with True / False, and SDL also deletes nested statements.
- **missing operator:** pc = 1 is reached only by a standard operator outside the set: string constant → `''`, number → +1, condition (if / while / conditional expression / and-or operand) → True / False, return value → None.
- **no applicable operator / unclear:** no single edit reaches pc = 1. Decided by hand: *no applicable operator* when the detections come from a redesign (another algorithm, data representation or interface); *unclear* otherwise.
- **Rule 1 (reference-specific)** is still decided by hand first, **for every case again**: the earlier rule-1 labels were judged on scenarios from a different pool (9.10) and are not carried over. With this rule, categories 2–4 cannot overlap, so the tie-break order is only needed for rule 1.
- **How it is applied** (revised 2026-12-05, see 9.10): `scripts/coupling_operator_reach.py` builds one pool per task and runs on it the reference, each case's faulty solution (class representative), the task's generated operator mutants and every single edit, with the pipeline's own runner and comparison (two runs; reference-unstable and masked tests dropped as in the analysis). D comes from these runs, never from the sample. It writes `operator_reach.csv`, `review_evidence.md` (the detecting scenarios and differences of this same pool) and `classification_revised.csv`, which shows the earlier label of the same class (`original_label`) next to the rule's label. The rule is not applied, and the row names the reason, when on this pool the fault errors, is not detected, fails every test (then any edit would count as coupled), or is coupled to one of the task's generated operator mutants (the class was uncoupled on the run's pool); such cases are *unclear* unless rule 1 applies. P-test detections are compared with the stored run as a consistency check (P scenarios are the same in every pool).
- **The first two outputs on the corrected run are INVALID and are not reported** (job 5457760 and its rerun; 4 weak, 12 missing, 34 manual): they matched mutant results from the script's own pool against D from the detection run's pool by test id, and the two pools differ (9.10). Found because 5 faults showed no difference on a test recorded as detecting them. After the first output a chance check was added (the number of coupled edits expected by chance, next to the number observed, and each best edit's number of failing tests). It is descriptive and **does not change the rule**; a label whose observed count is not above the chance expectation is reported as weak evidence.
- **Third run (2026-12-06, one pool for everything): valid.** P-test detections agree with the stored run (14 of 14), fault sizes are the same (median ratio 1.0), and no case had a pool problem. Rule: 8 weak, 12 missing, 30 manual. Proposed labels in `full_v2/qualitative/classification_revised_CL.csv` (who proposed them is to be recorded; if an AI session, they count as AI-proposed until the user adopts them): 31 reference-specific, 9 no applicable operator, 6 missing, 4 unclear, 0 weak; every label follows the rule, and all 8 rule-weak cases were judged reference-specific under rule 1.
- **Limitation of those labels, and the fix (2026-12-06):** rule 1 was judged on the three detecting scenarios the evidence showed, although 23 of the 31 reference-specific cases have more detecting tests (median 14, up to 97), and three notes ask for a check that needs the full list (cases 18, 23, 43). A fault is reference-specific only if **every** detection is on unspecified behaviour. `coupling_operator_reach.py` now lists all detecting tests of each case, grouped by the call where the fault first differs (`review_evidence.md` and the column `differing_calls`), and shows diffs up to 400 lines (case 42 was cut). This needs one more run; its pool is built without local constants (9.10), so it differs once more, and all 50 cases are checked again on the new evidence.
- **Fourth run (2026-12-06, fixed pool, full lists of failing tests):** P-test detections agree again (14 of 14), no runner errors. Rule: 8 weak, 9 missing, 32 manual, 1 not detected on this pool (case 1, which the guide makes *unclear* unless rule 1 applies). Compared with run 3, cases 18, 24 and 29 moved from missing to manual, and 17 cases changed in their number of failing tests. Every scenario freia printed in full is rebuilt identically by the same generator locally (71 of 71), so complete example scenarios can be shown for any failing test.
- **Supervisor review (prepared 2026-12-06, `full_v2/qualitative/supervisor/`):** sent as ONE editable document with 15 cases (ids 43, 23, 18, 30, 34, 45, 13, 14, 32, 28, 12, 15, 26, 20, 42; `make_doc.py`, private key `key_15_DO_NOT_SEND.csv`), each with a category dropdown and a reason cell. Per case it shows the docstrings of the methods involved, all failing tests in plain words, one example cut at the first difference, the operator check and a diff of only the methods involved (with the class constants they read). The first draft, a 50-page PDF of 20 cases (18 conflicts plus calibration cases 40 and 49), was replaced as too long; dropped were cases 5, 8 and 10 and the two calibration cases. Selection reasons for the 20-case draft: The full lists confirm several conflicts: for example case 23 also crashes on ordinary strings with a positive size, case 18 empties its buffer after a normal call, and case 43 stops encoding quotes. The sheet shows the reference with docstrings, all failing tests grouped by call with complete examples, the operator check and the diff; our labels are not shown. `key_DO_NOT_SEND.csv` holds the reasons for selection, the proposed labels and the cases the answers carry over to (same task, same kind of failing tests). Agreement on these 20 cases is agreement on hard cases and is not an estimate of overall reliability.
- **Supervisor's answers (received 2026-12-13, `Review of 15 uncoupled faults.pdf`):** *no applicable operator* for 14 of the 15 cases and *unclear* for id 28; for id 13 (Chinese docstring) *no applicable operator* as a guess, possibly reference-specific. Against our labels from before his answers (`key_15_DO_NOT_SEND.csv`, column `current_label`) he agrees exactly on 2 of 15 (ids 12, 15). Step 1: we had 10 of the 15 as reference-specific, he had none. For ids 43, 23, 18 and 32 at least one group of failing tests is documented behaviour on an ordinary input, so our rule-1 label was wrong under our own "every group" rule. *(Note 2026-12-16: this was the reading of the Claude session that built the sheets, before the relabelling. In the relabelling, both raters and the researcher found every group of ids 18 and 32 open in the main reading: `None` buffers and an unstated result in 18, non-directive lines and lines without an assignment operator in 32. Their final labels are reference-specific (main) and unclear (strict).)* For ids 30, 34, 45 and 14 the difference is the reading of "open" (`None`, negative or empty inputs; an output format the docstring does not describe). He judged step 2 by eye and not from the operator check, so his answers bear on step 1 and on "redesign or not". The 15 were picked as the most disputed cases, so they do not estimate how often the other labels are wrong. Asked in the reply: whether those inputs count as open, and case id 13 again with a translation of its docstring.
- **Amendment 2026-12-13: all 50 cases relabelled with AI assistance (post hoc; written before any new label).**
  - *Why:* the supervisor's answers show that rule 1 was applied too generously, and `review_evidence.md` lists at most two tests per group (68 of the 92 groups have more), so "every failing test is on open behaviour" could not be checked.
  - *Evidence:* `scripts/coupling_failing_tests.py` (run on freia) rebuilds the run-4 pool and writes every failing test with its full scenario (`failing_tests.json`). It stops unless, for every case, the number of tests, the number of failing tests and the groups equal `operator_reach.csv`. *Run on freia 2026-12-13 (commit 80fafb4): 50 cases from 19 tasks, 2,009 failing tests, all equal to `operator_reach.csv`.* `scripts/coupling_rating_sheet.py` writes one blind sheet per task (`ai_rating/sheets/`): the reference with its docstrings, the fault's diff without docstrings, and every failing test cut at the first difference, grouped by the call where the fault first differs (identical cut tests merged with a count). No label, rule result or operator check is shown. Case 1 fails no test on this pool, is not on a sheet and is *unclear*.
  - *Raters:* the proposer is a fresh session that gets only `rater_instructions.md`, one sheet and its template; the challenger is a fresh session of a different model that gets `challenger_instructions.md` (with the rater instructions), the same sheet and the proposal, and looks for errors. The two models are named here before the first sheet is rated. *Named 2026-12-15:* proposer **Claude Opus 5.5** (`claude-opus-5-5`), one fresh subagent per sheet launched from the Claude Code session that built the sheets, with no conversation context; its prompt (`doc/extensions/coupling_ai_rating/proposer_prompt.md`) lets it read only three copied files (instructions, sheet, template) and use no other tool, so the isolation is by instruction; its raw answer is saved unchanged. Challenger **GPT-6.2 Sol** (OpenAI), run by the researcher on one bundle file per sheet (`ai_rating/challenger_bundles/`); the interface and date are recorded with each answer. GPT-6.3 Astra is the fallback challenger only if Sol fails the pilot (does not follow the format or the instructions); the switch would be recorded here before the main run. Any other use of a third model is advice to the researcher and is not part of the labels. Neither rater sees earlier labels, the rule result or the supervisor's answers. The Claude session that built the sheets is not a rater, because it has seen all of these. The instructions are in `doc/extensions/coupling_ai_rating/`; `ai_rating/manifest.json` records the sha256 of everything a rater saw.
  - *What a rater gives:* per group `specified` (the fault's result breaks what the docstring states, on at least one cited line), `open` (on every line it breaks nothing stated; one of four bases, five after the pilot: `none_negative_empty`, `undocumented_input_kind`, `undocumented_output_detail`, `no_stated_result` (added after the pilot), `reference_contradicts_docstring`, the last only when the fault's own result does not break the docstring) or `cannot_judge`, with a reason that cites lines (`G1-L3`); per case the kind of change that causes the failures (`local` if the failures of any group trace to a small change, `redesign` only if those of every group trace to a redesign, else `cannot_tell`). The challenger answers per group `agree`, `false` (with its own verdict) or `flag` (a problem it cannot resolve from the sheet; the proposer's verdict is kept and the case is marked).
  - *Rule* (fixed in `scripts/coupling_rating_combine.py`): step 1 is *real* if any group is specified, *not real* if every group is open, *undecided* otherwise (no specified group, at least one `cannot_judge`). Not real → reference-specific; undecided → *unclear*; real → the operator rule's weak or missing, otherwise, for a "manual" rule result, *no applicable operator* if the change is a redesign and *unclear* if not; a pool problem gives *unclear*. Two readings of "open", both reported: **main**, all bases (the written rule, as on the supervisor's form); **strict**, only `reference_contradicts_docstring` (the supervisor's reading); under strict, a group open on another basis counts as specified.
  - *Instructions revised 2026-12-13, before any sheet was rated,* after an outside review of the first draft: the fault, not the reference, is judged against the docstring (a reference that contradicts its docstring does not make the line open if the fault breaks it too); "allowed by the contract" is separated from "result specified"; type annotations count only for the types they state; the change kind is judged by the change that causes the failures, with the rule for several groups above; both raters return one JSON array; lines are numbered for citation; an undecided step 1 gives *unclear* instead of falling through to the operator rule. Examples in the instructions are invented, so that no real case is hinted.
  - *Pilot:* sheets 01 and 02 (the first two in sheet order) are rated first, only to check that both raters follow the format and the instructions. Any change to the instructions after the pilot is recorded here, and the two pilot sheets are then rated again with the final instructions. All rater outputs, the pilot's included, are kept unchanged; a superseded output moves to an `archive/` subfolder, which the combiner does not read.
  - *Pilot outcome (2026-12-15/16; outputs in `ai_rating/*/archive/pilot/`):* proposer Opus 5.5 on sheets 01 and 02 (3 cases, 3 groups; 3 file reads per session); challenger GPT-6.2 Sol, run by the researcher on 2026-12-16 at 14:35 in the Grok Build app, one fresh local subagent session per sheet (`challenges/provenance.md`; first recorded here as Cursor, corrected 2026-12-16). Both answers were valid and complete, cited lines and accounted for every line; one proposer count checked against the data was exact (case 9: 20 lines, 87 tests with `value` None, empty or default), and Sol's line counts agreed. Sol agreed with all three proposals, so the pilot cannot show whether it disagrees when it should. Sol passed the format check, so Astra is not used.
  - *Changes after the pilot (2026-12-16, before the main run):* (1) a fifth basis `no_stated_result` (the docstring states no particular result for the call, only general wording): both raters needed it on case 8, where the proposer had to file it under `undocumented_input_kind`; labels do not change, since both readings treat all non-contradiction bases alike. `undocumented_output_detail` now requires that the docstring says something about the result. (2) The proposer writes its answer to a file itself (`proposer_prompt.md`, revision noted there), so no answer is copied by hand; the pilot answers were copied from the session's reply with only the reply's indentation removed. The sheets were rebuilt with the new instructions (`manifest.json`).
  - *Planted-error check of the challenger (fixed before Sol sees it; `ai_rating/planted/README.md`):* the sheet-02 bundle with two errors planted in the proposal: case 8 claims every line passes an empty string (5 of 41 do), and case 9 is `specified` on a quotation that is not in the docstring. Sol passes if it answers `false` or `flag` with the right reason on both; otherwise the challenger becomes GPT-6.3 Astra, which takes the same check before the main run. The answer is reported and never used for a label.
  - *Planted-error check, result (2026-12-16):* Sol (run by the researcher in a fresh session, with only the one-line instruction "Follow the instructions in this file"; Grok Build app, fresh local chat session `df8433c4`, 17:37) caught both. A session just before it (`9509de2f`, 17:33) was by mistake given the normal sheet-02 bundle instead of the planted one; its answer is not used. Case 8: `agree: false`, naming the 5 empty-string lines (G1-L13, L14, L23 to L25) and the other 36 as non-empty strings, and filing those under `no_stated_result`. Case 9: `agree: false`, "the quoted None rule is not in the docstring", splitting every line into None, empty and other strings. All line numbers checked against the sheet were right, and the answer passed the format check (sha256 `a052b4ab…12d24`, kept unchanged as `ai_rating/planted/planted_answer_02.json`). Sol stays the challenger and Astra is not used. This shows Sol disagrees when a proposal is wrong in these two ways; it does not measure how often it misses subtler errors.
  - *Main run, proposer (2026-12-16):* 19 fresh Opus 5.5 sessions, one per sheet (01 and 02 rated again), each with 3 reads and 1 write; every input file unchanged afterwards, every answer valid and complete (49 cases, 92 groups). Answers copied byte for byte to `ai_rating/proposals/` (sha256 in `ai_rating/proposals_sha256.json`).
  - *Main run, challenger (2026-12-16):* GPT-6.2 Sol, one fresh session per bundle, run by the researcher; `ai_rating/challenges/provenance.md` records the interface and sessions (Grok Build app, 17:54 to 18:13; details in the next bullet). All 19 answers valid and complete (49 cases, 92 groups, each file answering exactly its sheet's cases). Sol agreed on 74 groups and disagreed on 18, with no flag: 15 from `specified` to `open` (14 `undocumented_input_kind`, 1 `undocumented_output_detail`), 2 from `open` to `specified` (cases 35 and 38: an empty keyword list where the docstring says "If False, match any keyword"), and 1 basis change only (case 18). It disagreed on the change kind for 4 cases, each time `redesign` to `local` (16, 19, 44, 46). The 15 changes to `open` fall on four tasks: csn_162 (5 groups, whether a "comment block" means the WebVTT `NOTE` format), post_155 (7 groups, Makefile lines with an unmatched quote or a bare `=`), csn_184 (2 groups, whether "XML special characters" means the five predefined XML entities) and post_19 (1 group). In most of them the question is the same: whether a term whose meaning comes from outside the docstring (a format, a standard) states what the result must be. The instructions do not settle this; the proposer read such terms by their usual meaning, the challenger did not. Every line number spot-checked against the bundles was right, and no answer refers to anything outside its bundle. With the challenger's corrections, the main-reading label changes for 10 cases (13, 16, 19, 20, 35, 38, 40, 43, 44, 46) and the strict-reading label for 2 (44, 46). Label counts, proposer → with corrections: main reference-specific 25 → 31, unclear 14 → 12, missing 9 → 5, no applicable 2 → 0, weak 0 → 2; strict unclear 29 → 31, missing 9 → 9, weak 8 → 8, no applicable 4 → 2. Of the 35 rows marked `look_first`, 13 have a challenger disagreement and 22 differ only between the two readings.
  - *Challenger run, deviations (recorded 2026-12-16 from `challenges/provenance.md`):* (1) Not one fresh session per bundle: sheet 02 was answered in the parent session and the other 18 sheets by 9 subagents, two bundles each (01+03, 04+05, 06+07, 08+09, 10+11, 12+13, 14+15, 16+17, 18+19), so the second bundle of a pair was rated with the first in context (different tasks). (2) After two review prompts from the researcher in the parent session, 8 read-only recheck subagents and the parent session audited the first answers. The prompts named no case, label or direction: 18:03 "review please again the answers of the challenges .. and tell me if you find something else" (audit only, no file changed) and 18:12 "review again and do the changes based on your expertise please and give me the final files". At 18:12 the parent session revised 4 files: 03 (csn_162), 07 (csn_217), 08 (csn_53) and 11 (post_155). The saved files are the revised answers. Comparing them with the first versions (recovered from the app's logs on the researcher's other computer, compared here on 2026-12-17), no group verdict, basis or `agree` changed (18 group disagreements before and after); two change-kind disagreements were withdrawn (case 12 in 07 and case 11 in 08, from `local` to agreeing with `redesign`), and 03 and 11 changed only in wording. With the first versions, case 12's strict label after the challenge would be *unclear* instead of *no applicable operator*; case 11 keeps *missing operator* either way. The researcher saw only the revised answers, in which both raters give case 12 *no applicable operator* (strict); case 12 is one of the two strict matches with the supervisor. The first versions are kept in `challenges/archive/first_pass/` (sha256 03 `b4c7584e`, 07 `d750e57c`, 08 `b75c9707`, 11 `ffdf0e89`). Both sets pass the combiner's format check, and of all 49 cases under both readings, case 12 (strict) is the only label after the challenge that differs between them. (3) The app's agent was not restricted to the bundle: it had the usual workspace file, search and shell tools on the repository folder. By the app's own logs, every file read was in `challenger_bundles/` or `challenges/` (Glob queries to find them, one `Get-Location`, a JSON check over `challenges/`); no session read `failing_tests.json`, `decisions.csv`, `proposals/`, scripts, or earlier or supervisor labels. Reading `challenges/` can show Sol's own answers on other sheets and its pilot answers, but no label, rule result or supervisor answer. Checked here: the proposals, bundles, sheets and the planted answer still match their recorded sha256; the 19 answers and the two archived pilot answers were rewritten at 18:16, and the pilot answers match what was read at the pilot. What this means: the challenger is not used as an agreement measure and the researcher decides every case, so the deviations change how the challenger step is described, not the labels; the recheck changed no group verdict and one strict label (case 12), and the disagreement counts are reported for the revised answers, with the first-pass counts (6 change-kind disagreements instead of 4) next to them.
  - *Researcher:* decides every case in `ai_rating/decisions.csv` (`researcher_label` for the main reading and `researcher_label_strict` for the strict reading, the second column added 2026-12-16 so that both readings are reported with the researcher's decisions; a note where it differs from the raters). `ai_rating/review.md`, written by the combiner, shows the same rows with both raters side by side per group, disagreements first. Rows with a challenger disagreement, low confidence, `cannot_judge`, no challenge, or labels that differ between raters or readings are marked `look_first`. Reported: that the labels are AI-proposed, AI-challenged and researcher-decided (single researcher); how many proposals the researcher changed and how often the challenger disagreed (as for A3, these are not agreement measures); both readings; and agreement with the supervisor on the 15 cases, computed with our labels from before his answers (2 of 15 exact). Final labels on those 15 are made after seeing his answers and are not independent of them.
  - *Shares:* `coupling_review_shares.py --dir <qualitative> --labels ai_rating/decisions.csv --column researcher_label --out ai_rating/shares_main.json`, and again with `--column researcher_label_strict --out ai_rating/shares_strict.json` (`--out` added 2026-12-16; the script used to write only `shares.json`).
  - *Researcher decisions (2026-12-16, `decisions.csv`, all 50 rows):* where both raters gave the same label the researcher kept it (40 rows main, 48 strict). Where they differed: main reading, the challenger's label on 8 cases (16, 19, 20, 35, 38, 40, 44, 46) and the proposer's on 2 (13, 43); strict reading, the proposer's on 2 (44, 46). The researcher changed the proposer's label on 8 of 50 cases (main) and on none (strict); every such case has a `researcher_note`. The three open questions were answered as follows (decided after seeing both answers, so post hoc): (1) technical terms, by the researcher's clarification of 2026-12-17 (post hoc), in their wording: "A standard technical meaning counts when the docstring explicitly invokes the relevant technical term or concept. However, mentioning a class, format, or technology alone does not automatically import all its associated conventions. The expected behaviour must be supported by the docstring's wording." So "XML special character encoder/decoder" brings in XML's five predefined entities (case 43: `specified`), while a class named `WebVTTCommentBlock` whose docstrings say only "comment block" does not bring in the `NOTE` syntax (cases 7, 16, 19, 20: `open`); (2) malformed inputs (a colon after an unclosed `(` or an unmatched quote, a bare leading `=`) are `open` (cases 40, 42, 44, 46), while case 13's `$p~7q\_$` is a complete `$...$` with formula characters (`specified`); (3) an empty keyword list with "If False, match any keyword" matches nothing, so returning all tools breaks it (cases 35, 38: `specified`). Change kind for 44 and 46: `redesign`, as the failures come from a hand-written scanner that replaces the reference's regular expressions ("works by a different algorithm"). Every pair of labels (main, strict) can be produced by one choice between the raters' verdicts per group and change kind. The researcher approved all 50 decisions on 2026-12-17. *Whether an AI drafted labels or notes before the approval, and which model: to be recorded.* Consistency check of the clarification against the verdicts of all 49 rated cases (2026-12-17): no decision changes. One borderline application, kept as decided: the Makefile inputs with a colon after an unmatched quote or an unclosed `(` (cases 40, 42, 44, 46) are `open`, because the docstrings say nothing about such lines; someone reading "target definition" and "pattern rule" by Make's own syntax could call them `specified`. That reading would change three main-reading labels (40 to *unclear*, 44 and 46 to *no applicable operator*; counts 26 / 13 / 7 / 2 / 2 instead of 29 / 12 / 7 / 2 / 0) and leave case 42 unchanged.
  - *Results (2026-12-16; 50 cases, 19 tasks; 95% task-cluster bootstrap, B = 2000):* main reading: reference-specific 29 (0.58 [0.38, 0.77]; re-weighted 0.55 [0.38, 0.75]), unclear 12 (0.24 [0.05, 0.46]; 0.23), missing operator 7 (0.14 [0.03, 0.31]; 0.10), weak operator 2 (0.04 [0.00, 0.12]; 0.12, one task), no applicable operator 0. Strict reading: unclear 29 (0.58 [0.41, 0.74]; 0.48), missing 9 (0.18 [0.04, 0.36]; 0.18), weak 8 (0.16 [0.03, 0.33]; 0.29 [0.02, 0.55]), no applicable 4 (0.08 [0.00, 0.18]; 0.05), reference-specific 0. Supervisor's 15 cases (final labels, made after seeing his answers, so not independent of them): exact agreement 0 of 15 (main) and 2 of 15 (strict: ids 12, 28); real fault or not, 7 of 15 (main) and 15 of 15 (strict, by construction: no group used `reference_contradicts_docstring`). Most remaining differences are step 2: he chose *no applicable operator* by eye, while the rule uses the operator check (ids 30, 34, 14 weak; 43, 45, 13 missing).
- **Deviation:** the procedure changed after the first labels had been seen. Both distributions are reported, the original one marked as unverified. The 50 cases are redrawn with the frozen procedure on the corrected run (9.9).
- *Superseded the same day:* a first AI re-check (`qualitative/recheck_weak32/`) asked whether a single edit reproduces the fault's output on one detecting test. That is not the coupling question, so its "26 of 32" figure is not used.

### 9.6 Technical pilot gate GC (all 24 development tasks; 5 are supported after the dev contract review, which rejected csn_110 and post_309 — the draft contracts had 6; no coupling estimate is computed)

- ≥ 99% of cells agree across the two runs;
- reference rows are clean (the reference runs as a program in every task: no detection and no masked cell in either pool, and it passes P);
- per-test P reproduces the historical `is_killed` and `per_completion` (timeouts excepted);
- median number of valid tests per task ≥ 20;
- **false detection:**
  - perturbed-P rule: ≤ 5% of unperturbed P scenarios flagged on solutions that pass every P test; otherwise the pool is dropped and reported as infeasible;
  - primary pool: 10 P-scenario detections on P-passing solutions are inspected by hand, and all must be genuine behavioural differences;
- runtime is measured;
- the projected conditional population is computed.

Adjustments (N, filters) may use only these technical metrics and are recorded before the freeze.

**Adjustments recorded from the freia pilot (2026-11-18, `dev_pilot_freia_v2`):**
- **Reference-unstable tests are dropped.** On RCE_post_snippet_25 the reference row flagged 31 perturbed tests: the reference formats `datetime.now()` to the second, so the two back-to-back baseline runs agreed while every later run differed. Rule: a test on which the reference, run again as a program, detects or is masked is dropped for the whole task, like a masked test, in both pools (counted as `unstable_tests_dropped`). The perturbed false-detection rate is computed after this filter.
- **The cross-model rule is applied before deduplication**, as written in 9.2; the pilot code had applied it to deduplicated goals. Fixed before any coupling value was computed.
- **Endpoints refuse a supported task whose contract is not reviewed.**

**Decisions recorded before the freeze (2026-11-18):**
- **Genuine behavioural difference (spot-check criterion).** A detection is genuine when (1) the scenario is contract-valid, (2) both reference and candidate produce a stable, reproducible outcome (a returned value or an exception), (3) the externally observable outcomes differ, and (4) the difference is not a timeout, infrastructure error or invalid generated input. The pilot's 86 P-scenario detections on P-passing solutions (74 on post_24, 12 on post_64) meet this; all are return values that the P tests do not assert. **Gate GC passed.**
- **Detections are reference-relative.** D(f) and K(m) use the same oracle, the reference (D7), as in Chen'20 and Just'14. A detection is a deviation from the reference, not a proven specification violation. Splitting detections into "documented" and "underdetermined" cannot be done automatically (contracts describe valid inputs, not correct outputs), so the primary measure stays reference-relative and the P-fail-only sensitivity (9.4) is the assertion-confirmed check.
- **Contract review.** Rules R1–R6 (`doc/extensions/contract_prereview_tierC.md`) apply to every evaluation task. No verdict uses a detection result.

**Technical report of the full run C2 (freia, job 5371174, 8 shards, 2026-11-22; no coupling value computed):**

| Gate GC criterion | Full-run result |
|---|---|
| cell agreement ≥ 99% | primary 1.0; perturbed 0.99998 |
| reference rows clean | 370 of 375; the 5 others are unsupported tasks (csn_263, csn_36, post_358, post_4 fail P; csn_137: 69 unstable perturbed tests, dropped by the filter) |
| P reproduces history | mutants 2327/2327; solutions 54672/54680. All 8 mismatches have a per-test `timeout` outcome (csn_271, post_158, post_293, post_47: unsupported tasks), so they are timeouts excepted by the gate and do not touch the primary analysis |
| median valid tests ≥ 20 | 122 (103 supported tasks: 98 evaluation + 5 development, all `reviewed`) |
| runner errors, unavailable pools | none |
| primary pool, 10 P-scenario detections inspected | all 10 genuine (see the decisions); 1530 such detections in 22 tasks |
| perturbed false detection ≤ 5% | **10.7%** (1025/9605); pilot value was 1.29% |
| runtime | 60,226 task-seconds; each shard 1h52–2h16 |
| conditional population | **36** evaluation tasks (38 with the 2 contributing development tasks post_24 and post_64) of 98 supported evaluation tasks; excluded: no_valid_pool 253, no_near_miss_fault 23, no_detected_llm 17, no_cross_model_llm 18, no_detected_operator 4 |

**Decisions recorded before any endpoint is computed (2026-11-22):**
- **Power rule:** 36 ≥ 30, so the primary and the three secondary comparisons are confirmatory. The margin is thin: the thesis states n = 36.
- **Spot check:** all 10 sampled detections are genuine under the criterion above (valid input, stable outcome, observable difference, not a timeout or infrastructure error). Several are reference-specific details the P tests do not assert: e.g. csn_142 returns `linker_file: ''` where the class docstring says `None`, so a solution that follows the documentation is "detected". This is the limitation recorded in 9.7, and the reason for the P-fail-only sensitivity.
- **Perturbed-P pool: dropped as infeasible.** 9.1 keeps the pool "only if it passes the false-detection gate". The pilot passed that gate (1.29%), but the pool is defined for all tasks, so the gate is re-evaluated on the full run, and it fails (10.7% > 5%). `analyze_coupling.py` reports `perturbed_pool` as infeasible (threshold `PERTURBED_MAX_FALSE_DETECTION`, outside the frozen SPEC). Descriptive diagnosis only, not used to rescue the pool: 16 of 182 tasks with perturbed data have any flagged cell, and 3 unsupported tasks (post_111, csn_227, post_189) hold 79% of the flagged cells (2.4% without them). No task is filtered.
- **P-pass classification:** the 8 solutions above are classed P-fail because of a timeout; they belong to unsupported tasks.

### 9.7 Limitations to state

- supported subset only, and the conditional population only;
- LLM solutions are not historical bugs;
- coverage is not controlled (the null controls detection-set size, which is a different confounder);
- tests are non-uniform scenarios, dominated by generated ones;
- same-panel circularity is handled only through the cross-model rule;
- detections are reference-relative: on outputs the docstring leaves open, a "fault" deviates from the reference without being shown to violate the specification (P-fail-only sensitivity in 9.4);
- the contract population is shaped by review rules R1–R6 (abstract interfaces, framework inputs, template docstrings and concurrency classes are excluded);
- Tier 1 is out of scope, because HumanEval has a single `check()`;
- strict share and coverage are not null-adjusted: a goal with a small detection set fits inside D more easily (strict) and covers less of D (coverage), so these two secondaries partly reflect how hard each source's mutants are to kill (post-hoc descriptive `kill_share`); only the primary lift controls detection-set size;
- secondary (c) rests on 4 tasks: with n = 4 a two-sided Wilcoxon cannot reach p < 0.125, so it is uninformative by construction;
- the perturbed-P sensitivity is infeasible (9.6), so robustness to the pool rests on the pool-size check and the P-fail-only analysis;
- faults made by every model are excluded: after deduplication such a class has no eligible cross-model LLM goal (no_cross_model_llm). This is why the no-deduplication sensitivity has 53 tasks instead of 36; it gives the same answer;
- the same-model vs cross-model comparison is biased (unequal numbers of goals) and is not used as evidence against circularity;
- the pooled class-level descriptives (coupling rate, hidden classes, the qualitative review) are dominated by a few tasks: post_226 and post_295 hold 62 of the 215 contributing classes (29%). The per-task analyses (primary, secondaries) give each task the same weight and are not affected;
- the qualitative labels come from AI proposals adopted by one rater, without an independent second rater. The operator rule of 9.5 (2026-12-05) was written after the first labels, and its "missing operator" family covers only the listed standard operators;
- the "failure reason" categories describe the traditional operators only. Nearest-mutant comparisons with LLM mutants on the same classes are exploratory, not an equivalent classification of LLM mutants;
- the frozen run C2 used a scenario generator that ignored parameters switched off in the contract review (9.9);
- generated test pools depend on which local modules are loaded (9.10): each detection run is internally consistent, but its generated scenarios were not stored and cannot be rebuilt by another script. The first qualitative review sheet showed a generated scenario for 42 of its 50 cases, which need not be the test that detected the fault.

### 9.8 Results status (endpoints computed 2026-11-22, `results_tier2_ext/coupling/full/endpoints.json`)

**Status 2026-12-05: the numbers below ("frozen run") come from run C2, which has the generator bug of 9.9.** They stay as the record of the frozen run. The **corrected run `full_v2`** (freia, job 5457449; only csn_54, post_112, post_227, post_295 re-run; endpoints computed 2026-12-05; independent recompute passed on post_351, post_226, post_295) is the one interpreted:

| | frozen run | corrected run |
|---|---|---|
| contributing tasks / fault classes | 36 / 215 | 36 / 210 |
| primary lift, LLM / operator | 0.117 / 0.091 | 0.114 / 0.086 |
| primary Δ [95% CI], Wilcoxon p | +0.026 [−0.018, 0.073], 0.23 | **+0.028 [−0.015, 0.077], 0.21** |
| strict share LLM / operator, p_Holm | 0.45 / 0.30, 0.001 | 0.452 / 0.299, 0.0013 |
| fault coverage LLM / operator, p_Holm | 0.51 / 0.77, < 0.001 | 0.519 / 0.767, < 0.001 |
| hidden faults (c), n = 4 | p = 0.5 | p = 0.5 |
| equalised PC LLM / operator (mean over tasks) | 0.703 / 0.683 | 0.690 / 0.669 (Δ +0.021, p = 0.11) |
| coupling rate, unequalised: operator / LLM / either | 45% / 46% / 54% | 45% / 45% / 54% (94 / 95 / 113 of 210) |
| tests detecting a goal, LLM / operator | 42% / 63% | 42% / 62% |
| strict-share lift Δ, p | +0.073, 0.07 | +0.072 [−0.032, 0.173], 0.083 |
| coverage lift Δ, p | +0.006, 0.88 | +0.019 [−0.039, 0.082], 0.94 |
| uncoupled classes (9.5) | 98 | 97 |

Both sources stay above chance (operator lift positive in 31 of 36 tasks, LLM in 24; one-sample p < 0.001). All sensitivities of the lift Δ remain within ±0.05 and non-significant (pool size 40: +0.036; total failures +0.023; P-fail only +0.045; unstratified null +0.007; no deduplication +0.018, n = 53; unequalised max −0.009); the perturbed pool stays infeasible. Coupling × saturation (`doc/saturation/rq_table_coupling_v2.md`, 20/20 checks): +0.028 [−0.018, 0.078] on all 36, −0.017 [−0.078, 0.050] on the 16 non-extreme and −0.035 [−0.105, 0.037] on the 14 baseline-discriminating tasks. **The thesis statement below is unchanged.** Only the rows of post_112, post_227 and post_295 differ between the two runs.

*Wording note (2026-12-05):* the unadjusted equalised PC (descriptive) is LLM 0.703 vs operator 0.683 (Δ +0.020 [−0.030, 0.069], p = 0.11). It is an average over the 36 tasks, each task contributing the mean over its own classes; it is not an average over the 215 fault classes.

Confirmatory (n = 36, power rule met):
- **Primary, null-adjusted lift:** LLM 0.117, operator 0.091; Δ = +0.026, 95% CI [−0.018, 0.073], Wilcoxon p = 0.23. No evidence that LLM mutants are more strongly coupled once detection-set size is controlled; this is not evidence of equivalence (9.4).
- **Secondary (Holm, 3):** strict-coupling share LLM 0.45 vs operator 0.30, Δ = +0.15 [0.06, 0.24], p_Holm = 0.001; fault coverage LLM 0.51 vs operator 0.77, Δ = −0.26 [−0.35, −0.17], p_Holm < 0.001; (c) hidden faults n = 4, p = 0.5.
- **Sensitivities:** every lift Δ stays within ±0.05 and non-significant (pool-size 40, total failures, P-fail only, unstratified null, no deduplication, unequalised max); perturbed pool infeasible.
- **Descriptive:** same-model vs cross-model max pc 0.79 vs 0.81 (135 classes). *Not* evidence about circularity: the cross-model maximum is taken over more goals, so it is biased upward (corrected 2026-11-22 after review).

**Exploratory, added after the endpoints (2026-11-22; outside the Holm family, not in the frozen SPEC; `exploratory_post_hoc` in `endpoints.json`):** null-adjusted strict share and coverage (`strict_share_lift`, `fault_coverage_lift`, each minus its null over the same permutations as the primary; the primary null is bit-identical, regression-tested), goal detection-set size (`kill_share`), one-sample tests of lift > 0 per source (`lift_above_null`), the Petrovic RQ3(a) coupling rate (`fault_coupling_rate_unequalised`), and pooled hidden-fault classes. Every comparison also reports a paired rank-biserial effect size (the Cliff's delta in `wilcoxon` treats the lists as independent) and `below_power_rule`. **Wording rule for the thesis:** the strict-share and coverage differences are interpreted only together with their null-adjusted versions.

*Exploratory results (re-run 2026-11-22; every confirmatory number reproduced exactly):*
- **Both sources are coupled above chance:** mean lift operator 0.091 (31/36 tasks positive, one-sample p < 0.001), LLM 0.117 (24/36 positive, p < 0.001).
- **LLM mutants are harder to kill:** a goal is detected by 42% of the valid tests for LLM vs 63% for operators (Δ −0.20 [−0.26, −0.15], paired r = −0.95).
- **That explains the secondaries.** Fault coverage adjusted for chance: Δ +0.006 [−0.042, 0.056], p = 0.88, so the raw −0.26 gap is a detection-set-size effect. Strict share adjusted for chance: Δ +0.073 [−0.030, 0.173], p = 0.07, half the raw +0.15 and no longer significant.
- **Petrovic RQ3(a):** of 215 contributing fault classes, 45% are strictly coupled to ≥1 operator goal, 46% to ≥1 LLM goal, 54% to either. These rates are *unequalised* (not matched for the number of mutants), and operators have more goals (284 vs 201), so LLM mutants reach the same rate with fewer goals. Descriptive only.
- **Availability on tasks with a pool:** operator 453/734 groups detected (62%), LLM 301/627 (48%).
- **Hidden faults:** 11 classes in 4 tasks (LLM 10, operator 3 strictly coupled); too few to interpret.

**Thesis statement supported by these results:** both mutant sources are coupled to the panel's real faults above chance, and LLM mutants are not more strongly coupled than operator mutants once detection-set size is controlled (primary, n = 36). The two Holm-significant secondaries are reported as found, but they largely reflect that LLM mutants are killed by fewer tests: the coverage gap vanishes and the strict-share gap halves when each is compared with its chance level.

**Coupling × saturation (Note 3 table, `doc/saturation/rq_table.md`, 2026-11-22; exploratory; 20/20 table checks OK, all 36 contributing tasks have a stratum):** LLM − operator lift is +0.026 [−0.019, 0.074] on all 36 tasks (same mean as the primary; the CI differs slightly because the table uses its own bootstrap), −0.022 [−0.079, 0.042] on the 16 non-extreme tasks and −0.035 [−0.105, 0.037] on the 14 baseline-discriminating tasks (graded score). Under pass@1 the subsets shrink to 8 tasks (−0.066 [−0.147, −0.003], Wilcoxon p = 0.08). Composition (graded; produced by `saturation_rq_table.py` as `coupling_population.composition` and printed in `rq_table.md`): the 20 extreme tasks are **16 floor** (mean +0.069) and **4 saturated** (+0.050); under pass@1, 24 floor and 4 saturated. The 4 saturated tasks are csn_53, post_173, post_255 and post_346. **Thesis wording:** *"No saturation stratum shows an LLM advantage (n = 8–16 per stratum, exploratory)."* The only interval that excludes zero is the n = 8 pass@1 subset; with 8 tasks a percentile bootstrap is unreliable (Wilcoxon p = 0.08), so it is not interpreted, and no stratum direction is interpreted.

**Hidden-fault tasks vs saturated tasks (secondary (c), n = 4):** the 4 hidden-fault tasks are csn_53, csn_82, post_255 and post_351; only two of them (csn_53 and post_255) are among the 4 saturated tasks, the other two (csn_82, post_351) are non-extreme. They are not the same tasks: a hidden fault needs a P-passing solution, which exists on saturated tasks (all models pass) and on non-extreme ones, but not on floor tasks.

**Why this split is not neutral for coupling.** The strata come from the same RQ2 solutions that supply the faults. On a floor task the original-prompt solutions all fail P, so its faults are mostly P-fail; on a saturated task they all pass P, so its faults are mostly P-pass (hidden). The split is therefore close to a P-fail vs P-pass split of the faults. It is not exact, because faults come from all three prompt relations (original, control, paraphrase) while the strata use the original prompt only. This matches the P-fail-only sensitivity (Δ +0.043, the most positive), and the P-pass vs P-fail breakdown (9.4) is reported next to this row.

Still to do before the results are final (all descriptive or qualitative; none changes the confirmatory numbers):
1. the rest of the 9.4 descriptives (per model, per operator, by severity, P-pass vs P-fail, csn / post, P-only vs generated-only PC, redundancy);
2. ~~the coupling row of the Note 3 table~~ done 2026-11-22 (above);
3. the **qualitative review (9.5)** of 50 uncoupled fault classes: the Petrovic RQ3 part Gordon pointed to (guide frozen; sheet built by `scripts/coupling_review_sheet.py`);
4. ~~the independent recompute of pc, lift and Δ on 3 tasks~~ **done 2026-11-22, passed** (`scripts/coupling_recompute.py`: no project imports; tasks chosen by a fixed structural rule before any value was computed): post_351 (fewest goals), post_226 (most faults written by several models: 7), post_295 (most P tests together with generated tests). All 39 recomputed values (n_tests, n_contributing, and pc, strict share, FC, null and lift per source, plus Δ) equal `endpoints.json` to 1e-9, with exact subset enumeration and the specified permutation null for every class. This verifies the data handling (masked and unstable tests, near-miss faults, deduplication, the cross-model rule before deduplication) and the formulas on these 3 tasks, not the other 33; it is a check of the implementation, not of the stored detections;
5. the thesis section and the package for Gordon.

### 9.9 Generator bug: parameters switched off in the contract review were still generated (found and fixed 2026-12-05)

- **What was wrong.** `strategies.args_strategy` drew a value for every parameter that has a value strategy and ignored the per-parameter `"generate": false` that the contract review sets (R5b, "not generated, default used"). The method-level flag was honoured.
- **Fix** (`src/meta_real_eval/benchmarks/strategies.py`): a switched-off parameter is never drawn. It is omitted when it has a default; a required one makes the callable ungeneratable (the rule `contracts.py` already applied to methods). Regression tests: `tests/test_witness/test_strategies_generate_flag.py` (three of its four tests fail on the old code; the fourth checks that contracts without the flag generate as before).
- **Scope, checked by generating the scenarios of all 548 contracts before and after the fix (two settings):** 4 of the 103 supported reviewed contracts change: csn_54 (`__init__` `*args`; development task), post_112 (`__init__` `log_func`), post_227 (`get_preview` `max_length`), post_295 (`select_tools` `num_agents`). All other contracts give the same scenarios when generated by the same script and code (that is the comparison made here; across scripts or code versions pools differ for another reason, 9.10). Seven unsupported drafts also change, but unsupported contracts never generate scenarios (`witness.prepare_task` returns first).
- **Stages that use the generator:** Stage 2 E13 witnesses and Stage 2b coupling (`witness.prepare_task`), and A2, which builds the hidden suites H v1 / v1.1 (`oracles/regression.py`). The A3 prompts already respected the flag (`oracles/agent.py`).
- **Impact:**
  - *Coupling:* post_227 (9 contributing classes) and post_295 (31) are in the n = 36 population. post_112 was excluded (no_detected_llm) and may change. 10 of the 50 qualitative cases come from the two contributing tasks (post_295: cases 1, 31, 32, 33, 35; post_227: 34, 36, 40, 45, 48), and 9 of them carry the label "weak operator".
  - *Hidden suites:* post_112, post_227 and post_295 are among the 75 H tasks, in H v1 and v1.1. post_112: the audited tests test_h_0 to test_h_2 build `SessionResetHandler` with a float as `log_func`, and the audit judged exactly these three over-specified (Q1-48 to Q1-50). Checked on freia 2026-12-05 (`full_v2/h_check.txt`): post_227, all five matching tests in each version call `get_preview` with switched-off values (sets, −169); post_295, one test passes `num_agents=-166` (its other `select_tools` calls pass `None`, the default).
  - *E13 witnesses:* the same tasks ran with the old pools; the witness files are on freia only and have not been checked.
- **Coupling rerun (steps 1–2 done 2026-12-05, results in 9.8; steps 3–4: table done, classification in progress; the frozen `full/` stays untouched):**
  1. copy every task folder of `full/` except the four affected ones into `full_v2/` (their results are unaffected by the fix; the four re-run pools may also differ from C2's for the reason in 9.10, so the old/new difference may not be the fix alone), then `sbatch --array=0-0 scripts/slurm/submit_coupling.sh --tasks "RCE_csn_snippet_54 RCE_post_snippet_112 RCE_post_snippet_227 RCE_post_snippet_295" --out results_tier2_ext/coupling/full_v2`;
  2. `analyze_coupling.py --run results_tier2_ext/coupling/full_v2 --technical` (power rule read first), then `--endpoints`; `coupling_recompute.py --run results_tier2_ext/coupling/full_v2` (its structural task choice includes post_295);
  3. locally: `saturation_rq_table.py --coupling results_tier2_ext/coupling/full_v2/endpoints.json --suffix _coupling_v2`;
  4. `coupling_review_sheet.py --run results_tier2_ext/coupling/full_v2` (sample redrawn with the frozen procedure), then `coupling_operator_reach.py --dir results_tier2_ext/coupling/full_v2/qualitative --carry-from results_tier2_ext/coupling/full/qualitative` (needs `classification_final.csv` copied there), then the hand decisions for the "manual" rows, then `coupling_review_shares.py --dir results_tier2_ext/coupling/full_v2/qualitative --labels classification_revised.csv --column final`.
- **Reporting:** a recorded deviation. The frozen run's numbers (9.8) and the corrected ones are both reported; the corrected run is the one interpreted, because the change fixes a bug and is not an analysis choice. E13 and H: whether to rerun the three tasks or report them as a limitation is still open. *Decided 2026-12-12:* no rerun (a rerun would also change the pools for the reason in 9.10). Both are handled as sensitivities that leave the affected tasks out and report the original result next to it: H in 10.12 R1, E13 in section 10 (generator-bug sensitivity).

### 9.10 Generated test pools depend on the loaded modules (found 2026-12-05)

- **Cause.** Hypothesis (6.170.15, the pinned version) collects code constants from every local source file in `sys.modules` and uses them during generation (`hypothesis/internal/conjecture/providers.py`, `_get_local_constants`; `constants_ast.py`). Only literals in code count: strings of at most 20 characters, integers outside −100..100, and floats; docstrings, comments and f-strings do not. `strategies.generate_scenarios` fixes the seed but not these constants, so a task's pool depends on which project files are loaded when it is generated, and that can depend on what ran before in the same process. Its docstring claimed determinism and was corrected on 2026-12-06 (docstring only; docstrings do not enter the constants).
- **Checked** (2026-12-05, with the scripts of that day): on five coupling tasks, `run_coupling.py` and `coupling_review_sheet.py` / `coupling_operator_reach.py` build pools that differ in 7 to 19 of 120 scenarios (same contract and seed, local Python 3.12). The same script run twice gives identical pools.
- **Not affected:** the coupling endpoints and sensitivities (frozen and corrected): in a detection run each task's pool is built once and every mutant and solution runs on it. Artifacts that store their scenarios (witness results, the frozen hidden test files) can be replayed from the files.
- **Affected:** (a) the first operator-reach outputs (invalid, 9.5); (b) the "detecting scenario" of generated tests in both review sheets (42 of 50 cases in the first, 41 of 50 in the second), so the first review's labels, including its 12 reference-specific ones, may rest on a scenario that does not detect the fault; the P-test scenarios are unaffected; (c) a detection run's generated scenarios cannot be rebuilt later, since the ids are stored but not the scenarios; (d) A2 rebuilds the E13 witness pool inside its own process to exclude its scenarios (`regression.a2_pool`); that rebuilt pool may differ from the E13 run's, so no disjointness between the two pools is claimed.
- **Not changed:** the generator itself. Fixing the constants would change every pool again; it should be done before any new confirmatory run, not in the middle of one.
- **Fixed for the review only (2026-12-06):** `coupling_operator_reach.py` turns off Hypothesis's local-constant draws in its own process (`freeze_hypothesis_constants`), so its pool no longer changes when the script is edited or rerun. Test: loading a file with in-range constants changes 5 of 40 scenarios without the freeze and none with it.
- **For the qualitative review:** decisions use `review_evidence.md` from `coupling_operator_reach.py` (one pool for every program it shows), not `sheet.md`. A blind second-rater sheet, if one is made later, must be cut from `review_evidence.md`; `coupling_review_shares.py --second` cuts it from `sheet.md`.

## 10. Stage 2 (E13) witnesses: gate G2 and the full run (freia, 2026-11-24)

*Note 2026-12-05:* the witness pools and the A2 discovery pools behind H v1 / v1.1 were generated with the bug described in 9.9 (post_112, post_227, post_295; csn_54 among the development tasks).

**Changes before the authoritative pilot (plan rev. 9.3).** Only reviewed contracts count: a supported draft is treated as unsupported (the earlier local pilot had used the draft of csn_110, which the dev review rejected). The pilot job no longer re-drafts contracts (the frozen `contracts_v1/` stays untouched). The canary uses the suite timeout and a warm-up, as the coupling runs do. The full run needs a passed G2 record with identical witness settings (`run_witness.py --g2`).

**Gate G2: PASSED** (`results_tier2_ext/witness/dev_pilot_reviewed/G2.json`; authoritative, gate manifest). All checks hold: fixtures, authoritative, all 24 development tasks, reviewed contracts, outcome taxonomy, canary, stored replay, and an **independent replay** of all 38 witnesses in fresh processes from the stored witness and the hash-checked frozen mutant code. Scale: 5/24 development tasks supported; 35 primary confirmed groups of 72 on supported tasks (yield 0.49); of 38 historically "equivalent" groups on supported tasks, 5 have a primary witness.

**Provenance note.** The freia checkout is recorded as `-dirty` only because of untracked, unrelated files under `config/` (old pilot configs); no tracked file differs from the commit, and none of these files is read by the runs (inputs are pinned).

**Full run** (8 array shards, job 5385664, about 4 min each; merge job 5385665; `results_tier2_ext/witness/full/`): 351 evaluation tasks, **98 supported** (= the accepted contracts), 4,993 fault groups (1,365 on supported tasks).
- **Primary confirmed groups (D3): 735** (origin: generated 673, P scenario 62). Witness replay 881/881.
- Outcomes: api_value 487, api_exception 248 (valid), api_exception domain-uncertain 37, private-state-only 109, unresolved 479, invalid artifact 5, unsupported 3,628.
- **L3 evidence:** of 560 historically "equivalent" groups on supported tasks, **119 (21%) have a primary witness**; 407 stay unresolved (never counted as equivalent).

**RQ1 robustness** (`rq1_robustness.md/json`, group level; LLM − operator kill-rate gap):

| population | operator | LLM | gap | paired tasks |
|---|---|---|---|---|
| historical | 919/1,387 = 0.663 | 409/809 = 0.506 | −0.157 | 203 |
| supported, historical | 357/497 = 0.718 | 160/310 = 0.516 | −0.202 | 73 |
| **primary confirmed (D3)** | 294/392 = 0.750 | 128/225 = 0.569 | **−0.181** | 64 |
| full trace (sensitivity) | 352/457 = 0.770 | 160/273 = 0.586 | −0.184 | 71 |
| unresolved counted as survived | 294/605 = 0.486 | 128/493 = 0.260 | −0.226 | 94 |

**Reading:** the RQ1 finding (LLM mutants are killed less often than operator mutants) is not an artefact of the historical equivalence filter: the gap persists, at a similar size, when only replayed, API-visible, valid-domain faults count, and in every sensitivity population. Wilcoxon p-values on paired per-task rates are in `rq1_robustness.json` (`wilcoxon_paired_task_rates`). The support restriction (98 of 351 tasks) is a stated limitation.

*Note 2026-12-18 (10.16, post hoc):* the confirmed rows above leave out 119 confirmed groups (50 operator, 69 LLM) that the historical filter had called equivalent, because they have no stored kill verdict. With explicit P verdicts all 119 survive P, and the primary gap is −0.230 (75 paired tasks, p < 0.001) instead of −0.181. The gap therefore does not persist "at a similar size": it is larger once every confirmed group counts. That it exists does not depend on the filter. The rows above stay the record; the corrected rows and the reading are in 10.16.

**Pre-registered RQ1 robustness primary (confirmatory hierarchy):** on primary confirmed groups the LLM − operator kill-rate gap is **−0.181, paired per-task Wilcoxon p = 0.001 (64 tasks)**; every population gives p ≤ 0.001 (historical −0.157, p < 0.001, 203 tasks). Effect sizes in the thesis use the paired rank-biserial (`rank_biserial_paired` in `rq1_robustness.json`, added 2026-11-24); the helper's Cliff's delta treats the lists as independent (−0.146 on the primary row) and is not used.

**Generator-bug sensitivity for the RQ1 robustness result (written 2026-12-12, before it is run).** The witness pools of post_112, post_227 and post_295 were built with the bug of 9.9 (csn_54 is a development task and not in the full run). A rerun is not done, because the pools would also change for the reason in 9.10. Instead `analyze_rq1_witness.py --exclude RCE_post_snippet_112 RCE_post_snippet_227 RCE_post_snippet_295` recomputes all five populations without these tasks and writes `rq1_robustness_excluded.{json,md}`; the frozen `rq1_robustness.{json,md}` is not touched (regression test in `test_witness_full_run.py`). Both are reported: the original result on all tasks (primary −0.181, p = 0.001, 64 paired tasks) stays the record, and the sensitivity sits next to it. A conclusion "changes" by the criteria of 10.12.

*Result (freia, 2026-12-12; `rq1_robustness_excluded.md`, 348 tasks, authoritative, 0 member kill disagreements).* LLM − operator gap with the original value in brackets:

| population | operator | LLM | gap | paired tasks | Wilcoxon p | paired rank-biserial |
|---|---|---|---|---|---|---|
| historical | 903/1,353 = 0.667 | 408/795 = 0.513 | −0.154 (−0.157) | 200 (203) | < 0.001 | −0.740 (−0.747) |
| supported, historical | 341/463 = 0.737 | 159/296 = 0.537 | −0.199 (−0.202) | 70 (73) | < 0.001 | −0.729 (−0.748) |
| **primary confirmed (D3)** | 281/376 = 0.747 | 128/221 = 0.579 | **−0.168 (−0.181)** | 62 (64) | **0.002 (0.001)** | −0.622 (−0.656) |
| full trace | 336/437 = 0.769 | 159/267 = 0.596 | −0.173 (−0.184) | 68 (71) | < 0.001 | −0.703 (−0.736) |
| unresolved counted as survived | 281/569 = 0.494 | 128/477 = 0.268 | −0.226 (−0.226) | 91 (94) | < 0.001 | −0.791 (−0.799) |

**No conclusion changes** by the criteria of 10.12: every gap keeps its sign and stays significant, and the primary gap changes by 7%. The original result on all tasks stays the record. The original paired rank-biserial values (in brackets) were read from `rq1_robustness.md`, copied locally to `results_tier2_ext/witness/` on 2026-12-12 together with the excluded run.

### 10.1 A2 tuning on development tasks: `cover_k` (2026-11-24)

**Rule, stated before the dev numbers were read:** choose the `cover_k` ∈ {1, 3, 5} with the highest held-out *P or H* detection on the development primary population; the smaller k on ties; at most 20 tests per task (a separate cap, enforced by `max_tests`).

**Dev results** (`results_tier2_ext/a2/dev_k{1,3,5}`; 5 H-ready tasks, 14 held-out primary groups on 4 tasks; admission rejected 0, over-specified 0, control defects 0 at every k):

| k | tests (5 tasks) | P | H | P or H | H only | P only |
|---|---|---|---|---|---|---|
| 1 | 6 | 8 | 8 | 10 | 2 | 2 |
| 3 | 19 | 8 | 10 | 11 | 3 | 1 |
| 5 | 34 | 8 | 11 | 12 | 4 | 1 |

The rule selects **k = 5**. The margin over k = 3 is one group: the only held-out group confirmed on a P scenario (independent of our generator), on one task. This is a configuration choice on a small sample, not evidence that k = 5 is best in general.

**Safety condition (added before the check is run; the rule above measures detection only):** larger H means more assertions and therefore more chances to assert reference-specific behaviour (24% of the uncoupled faults in the 9.5 review were of that kind). Before k = 5 is frozen, the stored RQ2 completions of the development tasks are graded on both suites (`scripts/grade_hidden.py`; dev completions are allowed for tuning, D5), and every program that passes P and the k = 3 suite but fails the k = 5 suite is judged by the researcher (true fault / erroneous rejection / unclear). **If any is an erroneous rejection, k = 3 is chosen instead**, and the same check is applied to k = 3 against k = 1. The decision and the judged cases are recorded here.

**Safety check result (freia, 2026-11-24; `results_tier2_ext/a2/dev_k{1,3,5}/grading.json`):** 750 stored RQ2 completions of the 5 H-ready development tasks graded on P (stored) and H. `k3_vs_k5.md` and `k1_vs_k3.md` list **0 extra rejections**: k = 5 rejects nothing that k = 3 accepts. **`cover_k` = 5 is final** (development-stage policy).

| k | P pass | H pass | P∧H | P-pass/H-fail |
|---|---|---|---|---|
| 1 | 148 | 145 | 84 | 64 |
| 3 | 148 | 152 | 85 | 63 |
| 5 | 148 | 152 | 85 | 63 |

(k = 1 is not a subset of k = 3: its second greedy pick differs, and that test rejects one P-passing csn_12 program the larger suites accept.)

**Finding that blocks A2 on evaluation tasks: erroneous rejection on unspecified outputs.** P-pass/H-fail is concentrated on two tasks: post_24 (56 of 57 P-passing completions) and post_64 (7 of 7), at every k. Inspection:
- post_24 (`LocalPathExtractor`): the whole specification is "判断是否为本地路径" / "从文本中提取本地文件路径" (decide whether a string is a local path; extract local file paths from text). The A2 tests assert the reference's own regex heuristics (e.g. `'VIUP6o^Ygo3f97.4a'` is extracted from `'VIUP6o^Ygo3f97.4a m'`; `'kZzr%3 DTlykU[J-97z'` is not a local path). Nothing in the docstring determines these values.
- post_64 (`BaseTool`): `get_metadata()` is documented only as "a dictionary containing the tool's metadata"; the tests assert the reference's exact key set (including `require_llm_engine`, excluding `user_metadata`).

**Why Stage 2 is not affected but H is.** A mutant is derived from the reference, so any behavioural difference from the reference is a change of the program under test: witnesses and RQ1 robustness stay valid. An RQ2 completion is an independent implementation written from the skeleton docstrings only; it can only be held to what those docstrings specify. A reference-differential oracle therefore needs to know which outputs are specified. The contracts (D1/D2) fix inputs and comparison rules but not that.

**Confirmed on the stored data (freia, 2026-11-24).** The recomputed differences of the P-pass/H-fail programs: on post_24 the reference extracts one "path" from a random string where the completions extract none (`length 1 != 0`) and disagrees on `is_local_path`; on post_64 the completions return another metadata key set (no `require_llm_engine`, or extra keys: 7 vs 9 entries). These are erroneous rejections on unspecified outputs.

### 10.2 Rule R7: output specification for hidden assertions (2026-11-24, before any evaluation-task H)

Decided on development evidence (10.1) and applied before A2 runs on any evaluation task. Stored separately in `config/extensions_protocol/output_spec_v1.json`, so the Stage 2 contracts and their hashes stay unchanged.

- **Levels**, per public callable, judged from the **skeleton docstrings only** (what the coding models saw), never from the reference body or any outcome:
  - `value`: the docstring determines the returned value for every contract-valid input (a rule, a formula, an example, a mathematical definition);
  - `type`: only the kind of value is promised (e.g. "a dictionary containing metadata", "a list of paths");
  - `none`: no return value is promised (no Returns section, setters).
- **What H asserts:** `value` the API token (as before); `type` the type family of the returned value (numbers form one family, containers by kind, objects by class); `none` only that the call returns normally. **Exception tokens are always asserted** (valid-domain exceptions are the documented ones, D2), so a completion that raises where the reference returns is detected at every level. Constructors are always `value`.
- **Same restriction for selection and assertion:** the A2 kill matrix uses the restricted comparison, so a test is kept only if it kills a discovery group *under what the specification allows*. Witness search and Stage 2 results are unchanged (a mutant is derived from the reference, so every difference is a change of that program).
- **Review:** Claude drafts the levels with a one-line reason each; the researcher reviews. Development tasks may run on drafts (tuning); evaluation tasks need `status: reviewed` (`build_a2.py` refuses otherwise). A callable missing from an entry defaults to `type` and is recorded (`levels_defaulted`).
- **Expected consequence, stated in advance:** on weakly specified tasks H shrinks to type and exception checks, or the task is not H-ready (no discovery group is killable under the specification). **The strength of a hidden oracle is bounded by the strength of the specification**; the share of tasks and callables at each level is reported.
- Development drafts: csn_12 (gcd value, factorize type), csn_52 (`__call__` type), csn_54 (`__call__` type), post_24 (both type), post_64 (get_metadata type, the setters and execute none).

**R7 made explicit (2026-11-24, before the dev re-check):**
- **`none` is not "no assertion".** It asserts that the call returns normally. A step is only asserted on the reviewed valid domain (D2): contract-valid inputs on which the reference completes, or raises an exception the docstring documents.
- **Exception rule.** (a) A documented exception the reference raises is asserted by type (`isinstance`, never the message). (b) A completion that raises where the reference returns normally on a contract-valid input fails H, at every level. Rule (b) is the completion counterpart of D2's `api_exception` witness for mutants, and it rests on the contract review having fixed the valid domain. It is a judgement, so it is **measured separately**: `grade_hidden.py` classifies every P-pass/H-fail program by failure kind (`value`, `type`, `unexpected_exception`, `missing_documented_exception`, `other_exception_type`) and counts the programs that fail *only* by an unexpected exception (`exception_only`). If, on development tasks, those cases are erroneous rejections (the docstring arguably allows the input to be refused), rule (b) is relaxed to the `value` level only, before any evaluation-task H.
- **Type match** (`oracles/spec.py`, `type_family`), fixed:
  - `None` is its own family (a method that returns `None` where a value is promised, or the reverse, mismatches);
  - `bool` is its own family;
  - `int`, `float`, `Decimal`, `Fraction` form one numeric family; `complex` is separate;
  - `str` and `bytes` are separate families;
  - `list`, `tuple`, `deque` and `range` are one sequence family;
  - `set` and `frozenset` are one family;
  - every `dict`, subclasses included, is the mapping family;
  - an instance of any other class (including the task's own class), an enum member, or a value with an exact representation (e.g. `datetime`) matches **by class name only**: a subclass does not match its base. In this benchmark completions re-implement the skeleton's class, so the name is the stable identity;
  - a class object (a returned type) matches any class object;
  - a value too large to tokenise (digest) gets no type check, only "returns normally".

**R7 development check (freia, 2026-11-24; `results_tier2_ext/a2/dev_k5_r7`, k = 5, the dev drafts):**

| | before R7 (k = 5) | with R7 |
|---|---|---|
| H-ready development tasks | 5 / 5 | 5 / 5 |
| tests kept | 34 | 28 |
| discovery groups covered | 18 / 18 | 13 / 18 |
| held-out primary groups detected by P / H / P or H (of 14) | 8 / 11 / 12 | 8 / 9 / 11 |
| held-out detected only by H | 4 | 3 |
| mean per-task held-out detection rate, H | 0.69 | 0.38 |
| P-passing completions failing H (of 148) | 63 | **0** |

**Reading.**
- R7 removes every P-pass/H-fail case on the development completions (63 → 0), including the 56 on post_24 and 7 on post_64 traced to unspecified outputs.
- H still adds detection on held-out faults (P or H 11 vs P alone 8), but less than before: 5 discovery groups are only killable through unspecified outputs, and the mean per-task H rate halves. This is the cost of asserting only what the docstrings promise, and it is the expected consequence stated in 10.2.
- **Limits of this check:** (a) the exception rule (b) is not exercised: no P-passing development completion fails H, so there is no exception-only case to judge; it is measured again in the audit. (b) With 0 P-pass/H-fail on 148, the development completions give no evidence yet that H finds real hidden faults; that question is Stage 5's, on the evaluation cohort. (c) n is small: 5 tasks, 14 held-out groups.
- `H pass` (491 of 750) exceeds `P pass` (148): H is not a superset of P and is graded separately (P∧H is the combined criterion).

**Status:** R7 is adopted. The development levels become `reviewed` once the researcher confirms them. Next comes the R7 review of the 98 evaluation contracts (233 callables; sheet `doc/extensions/output_spec_review_eval.md`): Claude drafts, the researcher reviews. Then A2 runs on the evaluation tasks.

**R7 addition (2026-11-24, from the development review).** A `type` level asserts the type family the *reference* returns. It may therefore be used only where the reference's return type agrees with the docstring. Where the reference contradicts the docstring, the level is `none`. Case: csn_52 `BitField.__call__` promises "a list", but the reference returns `None` for 0 and a bare string for one set bit (contract review note); its draft changed from `type` to `none`.

**R7 development rerun after the csn_52 revision (freia, 2026-11-24; `results_tier2_ext/a2/dev_k5_r7b`; the first R7 run `dev_k5_r7` is kept unchanged).** Between the runs, only csn_52's level changed (`type` → `none`); witness input, code and the other four tasks' levels are identical.

| | R7 first run (`dev_k5_r7`) | R7 rerun (`dev_k5_r7b`) |
|---|---|---|
| tests kept | 28 | 25 (csn_52: 8 → 5) |
| discovery groups covered | 13 / 18 | 9 / 18 |
| held-out primary groups (4 tasks, 14 groups): P / H / P or H | 8 / 9 / 11 | 8 / 3 / 8 |
| held-out detected only by H | 3 | **0** |
| P-passing completions failing H (of 148) | 0 | 0 |

**Reading.**
- The 3 H-only detections of the first R7 run all came from csn_52's type check, which asserted the reference's docstring-contradicting return types (`None` / a bare string where "a list" is promised). Under the corrected rule they are not valid assertions, so they are gone.
- **On the development tasks, the specification-faithful A2 adds no held-out detection beyond P, and it rejects no P-passing completion.** It is sound, but here it is not stronger than P. The development tasks are mostly one-line docstrings (post_24, csn_52, csn_54), so this is the bound stated in 10.2 at work. Whether H adds detection on the evaluation cohort is an open empirical question for RQ4c and Stage 5. It is not assumed.
- Five tasks are A2-ready, but only four have held-out primary groups; the fifth contributes no held-out population.

**Protocol wording (R7), made explicit.**
- The **docstring defines what is promised**; the reference is used only as a **consistency check**. `type` asserts the type family the reference returns, and may be used only where that family agrees with the docstring's promise; where the reference contradicts it, the level is `none`.
- **Constructors** are not classified by level. A constructor step asserts only that construction succeeds and yields an instance of the class, or raises the same documented exception; it promises no ordinary return value.

**R7 evaluation drafts (Claude, 2026-11-24; awaiting the researcher's review).** All 233 public callables of the 98 accepted evaluation contracts have a draft level and reason in `output_spec_v1.json`; none is missing or extra. Sheet: `doc/extensions/output_spec_review_eval.md`.

| | all callables | callables the contract generates (A2 can call) |
|---|---|---|
| value | 13 (6%) | 13 |
| type | 159 (68%) | 140 |
| none | 61 (26%) | 48 |
| total | 233 | 201 |

Only **10 of 98 tasks** have at least one generated `value`-level callable. Five drafts carry an "(edge)" flag: the main behaviour is determined, a boundary case is not. **Early signal, stated before any evaluation-task H is built:** under R7, A2 can assert returned values on about a tenth of the tasks. Elsewhere it can assert only kinds, normal returns and documented exceptions. RealClassEval's skeleton docstrings rarely determine return values, so a reference-differential oracle that respects them is weak by construction on most of the benchmark. This is the 10.2 bound, now quantified.

**R7 review checks against the references (2026-11-24).**
- csn_125 `prefixMin` stays `value`. The reference returns `inf` before updates and the minimum after them. For `a ≥ size` it raises `IndexError`, so those inputs are domain-uncertain (D2) and never asserted; no contract bound is needed. `update` stays `none`, with a recorded risk: for `a ≥ size` the reference silently does nothing, so a completion that raises there fails H by exception rule (b).
- post_185 `get_count` → `type` and `size` → `type`, decided separately. Both: the reference silently skips non-positive counts (`{"a": 3, "b": -2, "c": 0}` gives size 1). `get_count` also: on ties at `trim_to_m` the reference keeps the earlier-inserted strings. Neither behaviour is in the docstring.
- post_223 getters stay `value`. The reference returns `None` before any set, and `set_request_context(r)` without a session id sets the session to `None`, as the signature's default says. Order dependence between tests is caught by admission.
- **Exception rule (b): how it is reported.** The FenwickMin `update` case shows the general risk: a reference that silently accepts an input the docstring leaves meaningless, while a completion raises. Rule (b) stays primary, and its effect is reported as a pre-specified sensitivity. Stage 5 gives P-pass/H-fail with and without the programs that fail only by an unexpected exception (`p_pass_h_fail:exception_only`, already computed by `grade_hidden.py`), and the audit samples those cases.

**R7 evaluation review closed (2026-11-24).** The researcher's four changes were applied, with their reasons corrected against the references:
- csn_82 `relevant_part` → `none`: the reference returns a 4-tuple where the docstring promises the subword (type-agreement rule).
- post_153 `are_mutually_exclusive` → `type`: unstated edges for contexts of different length and for empty contexts.
- post_185 `size` → `type`: non-positive counts are skipped (lazy cleanup does not affect `size`).
- post_194 `next` → `none`: the meaning of `attempts`, and so the boundary, is ambiguous.

Together with the reference check of post_185 `get_count` → `type`, the final evaluation split is **value 8, type 162, none 63** (233 callables). All 98 evaluation entries are `reviewed`; the five development entries were reviewed earlier. A2 may now run on the evaluation tasks.

### 10.3 A2 on the evaluation tasks and the audit (2026-11-24)

**A2 build** (freia, array job 5386670, 8 shards of about 3–5 min; merge job 5386671; `results_tier2_ext/a2/full`; `cover_k` = 5, R7 reviewed). Of 351 evaluation tasks:
- **75 are H-ready**;
- 253 are unsupported (Stage 2);
- 10 have no primary-confirmed discovery group;
- 13 have no pool scenario that kills a discovery group under R7.

There are 391 tests; 195 of 316 discovery groups on ready tasks are covered; admission rejected 1 test; 0 tests are over-specified on a validated control; on 8 tasks the private-rename control failed validation (transform defect; no control used there). No outcome on any RQ2 completion or held-out group has been computed.

**Order deviation (recorded).** Section 7 asks for the A3 inclusion decision on development tasks *before* any evaluation-task H construction. A2 was built on the evaluation tasks first, because A3 does not exist yet. The decision still cannot be influenced: its four conditions use development tasks only, and no evaluation-task H outcome (held-out detection, completion grading) has been computed. If A3 joins H, it is added to the evaluation tasks before the freeze, as section 7 says.

**Audit round 1** (section 6, unchanged). `scripts/audit_h.py`:
- `select` takes the first 20 H-ready tasks of the frozen `audit_order`; the other 55 H-ready tasks form the evaluation cohort.
- `grade_hidden.py --audit-reserved` grades exactly those 20 tasks. It recomputes the selection and refuses a list that differs from the frozen rule.
- `sheet` draws the Q1 sample (seeded, min(5, n) tests per task) and the Q2 sample (min(5, n) P-pass/H-fail programs per task, round-robin over models), with inverse-sampling-fraction weights.
- `estimate` computes the weighted ratio estimates, the 2,000-replicate task-cluster bootstrap, "unclear" bounded both ways, and the pre-registered acceptance rule.

**Audit round 1 voided before any verdict (2026-11-24).** Grading the 20 audit tasks (`results_tier2_ext/audit_h/round1`: 2,970 completions, 760 P-pass, 145 P-pass/H-fail) put every P-pass/H-fail case on two tasks. Inspection found two defects of the setup, not faults of the completions. Both were fixed, and the round is re-run on rebuilt H. The voided directory is kept as `round1_void`, and no verdict was given in it.
1. **Implementation bug (post_264, 98 cases).** The generated scenarios call `__repr__`, `__str__` and `__len__` through the builtins (`repr(obj)`). `regression.step_name` did not recognise these steps, and an unrecognised step fell through to the constructor's `value` level. So every `__repr__`/`__str__`/`__len__` reviewed at `type` was in fact asserted at `value`, and completions with another (valid) repr format were rejected. Fix: the builtin form maps to the dunder's level, and an unrecognised step gets the default level (`type`), never `value`. A regression test was added. R7 itself is unchanged; this is a correction of its implementation.
2. **Contract domain gap (post_305, 47 cases, all exception-only).** The docstring restricts `action_type` to 'end', 'goto' or 'retry', but the contract generated any string. Completions that validate the argument raised, and exception rule (b) rejected them. Fix: a `choices` constraint (contract revision, `review_decisions.json`). A scan of all 98 evaluation contracts for documented closed string sets that the contract does not enforce found one more: post_249 `role` ('system', 'user', 'assistant'), revised the same way; post_285 `block_type` ends in 'etc.' (open set) and stays. Both revisions await the researcher's confirmation.

Consequences: Stage 2 is re-run for the two revised tasks (`run_witness.py --force`); the Stage 2 numbers in section 10 are updated after the re-summary. A2 is rebuilt on all evaluation tasks (`results_tier2_ext/a2/full_v2`; the first build is kept), and the audit selection is recomputed by the same frozen rule. Only the 20 audit tasks' completions have been graded on H; the evaluation cohort remains unseen.

**Re-run after the fixes (2026-11-24).** `apply_contract_review.py --check` passed (every contract has a valid test). Stage 2 re-run for post_249 (12 groups, 10 primary) and post_305 (14 groups, 12 primary); the re-summary leaves every Stage 2 number in section 10 unchanged (98 supported, 735 primary groups, replay 881/881, 119 of 560; RQ1 primary −0.181, p = 0.001, rank-biserial −0.656). A2 rebuilt in `results_tier2_ext/a2/full_v2`; the audit selection by the frozen rule is again 20 tasks (csn 8, post 12), with a cohort of 55.

**Audit round 1, grading (`results_tier2_ext/audit_h/round1`).** 2,970 completions, 760 P-pass, 2,773 H-pass, **0 P-pass/H-fail** (P∧H = P on every audit task). H rejects 197 completions, all of them already P-fails. So the audit sheet has Q1 = 97 tests and **Q2 = 0 pairs**. Q2 (erroneous rejection) is therefore vacuous: `estimate` reports it as n = 0, and acceptance rests on Q1 alone. This is a substantive result, not an audit gap: on the audit tasks, H under R7 detects no fault that P misses. It agrees with the development check (section 10.2: no held-out detection beyond P). The likely reason is assertion strength: P asserts exact reference values, while R7 asserts values on only 8 of 233 evaluation callables, so H's extra inputs rarely carry an assertion P would not already imply. This is the specification bound, and it is reported as such. H is not changed in response, because that would be tuning on the audit outcome.

**Why P∧H = P: P accepts no completion on half the tasks (checked 2026-11-25, stored RQ2 verdicts, full_v4).** On 11 of the 20 audit tasks no completion passes P, and on 9 of them every valid P test fails for every completion (continuous P score 0). This holds benchmark-wide: 193 of 375 tasks (51%) have no P-passing completion out of 150, and on 109 tasks every P test fails for every completion. Inspection of the zero-pass audit tasks finds no harness defect: `build_solution` keeps what the completions contain, and the P/H rows line up (P∧H equals P exactly, also on tasks where H rejects many completions). The cause is what the Pynguin tests assert, faithful to the RealClassEval protocol:
- implementation details absent from the skeleton: `__slots__` (csn_7), class constants (csn_163 `STYLE_PATTERN`, csn_193 `flags_dict`, post_154 `START_KEYWORDS`), internal attributes (post_185 `m`/`count`, post_112 `log`);
- exact undocumented text (post_141, post_142 templates);
- mixed cases, where part of the assertion is documented: csn_184 documents `encodings` as `[(str, str)]`, and completions use a dict (a documented-type violation), while P also fixes the order and the exact entries.

Consequence for Stage 5 (stated before the freeze): P∧H can differ from P only on P-passing completions, so tasks with no P-pass carry no Stage 5 signal. Stage 5 reports, descriptively, the number of cohort tasks with ≥1 P-passing completion next to the P vs P∧H result. A2 under R7 asserts less than P on P's own inputs, so a small P∧H effect is expected. P-fail/H-pass is not evidence that P is wrong: H asserts too little to certify a completion.

**A3 condition 3 feasibility (development data only).** D = 5 development tasks with admitted A2 tests (csn_12, csn_52, csn_54, post_24, post_64; 5 tests each). In `dev_k5_r7b/heldout.json` all 5 have ≥1 primary held-out group that A2 misses (1/1, 6/8, 2/2, 1/2, 4/4), and 3 tasks have groups that P also misses (csn_52 3, post_24 1, post_64 2). Condition 3 (≥3 tasks) is therefore not ruled out, so the frozen rule does not exclude an A3 pilot.

**Audit round 1 result (2026-11-25, researcher verdicts, `results_tier2_ext/audit_h/round1/estimates.json`). H is ACCEPTED by the section 6 rule.**
- Q1: 97 tests on 20 tasks: 91 valid, 6 over-specified, 0 invalid. Invalid share 0.0 [0.0, 0.0]; over-specified 0.076 [0.0, 0.181] (weighted, task-cluster bootstrap).
- Q2: n = 0, so it is vacuous (no P-pass/H-fail pair).

The over-specified tests sit on two tasks. In both, the assertion is "returns normally" on an input the docstring leaves undefined, so a completion that rejects that input would fail H through exception rule (b):
- post_185 (3 of 5 sampled): negative `k` in `get_top_k` and negative `m` in the constructor;
- post_112 (all 3 tests): `log_func` ("Optional logging function") generated as a float.

H is not changed after the audit: the accepted audit describes the H that is frozen. The audited over-specification share is reported with the results. Its consequence in Stage 5 (a completion rejected only for raising on an undefined input) is the same case the exception-only sensitivity of section 10.2 already measures (`p_pass_h_fail:exception_only`), which is reported next to the primary result.

**Reporting correction: the invalid interval.** The task-cluster bootstrap collapses to [0, 0] when no item is invalid, and 0 of 97 cannot rule out a small rate. `estimate` now also reports a Clopper–Pearson interval on the item counts. The pre-registered acceptance rule is unchanged, and it holds under either interval. Reported statement: *0 of 97 tests contradict a docstring; invalid rate ≤ 3.7% (two-sided 95%; one-sided upper bound 3.0%).* This interval ignores task clustering, so it understates the uncertainty somewhat.

**Decision (2026-11-25): option 1, a bounded A3 pilot (at most one week, pass or stop), with two additions fixed before any A3 code:**
1. *Pre-check* (`scripts/a3_precheck.py`, development data only). Every primary held-out development group that A2 misses is listed with its diff and witness. The researcher judges whether the fault breaks a property the docstring *states* (quoted), or only behaviour the docstring leaves open. Rule: the pilot runs only if ≥ 3 development tasks have ≥ 1 *stated* group (this mirrors section 7 condition 3, which counts every A2-missed group, not only those P also misses). Otherwise A3 cannot meet condition 3 with docstring properties, and H = A2 is frozen.
2. *Audit of A3.* If A3 joins H, its tests on the 20 audit tasks get their own Q1 audit with the section 6 rule (same sampling, same acceptance) before the freeze; the A2 audit above stays as it is.

Five development tasks show whether A3 can add detection, not how large the effect is; the pilot is reported that way. The freeze tooling (`scripts/freeze_h.py`) is built independently of the decision. It refuses to freeze without an accepted audit and the section 7 decision file. It copies the ready tasks into a never-overwritten bundle and writes the committed record `config/extensions_protocol/hidden_v1_freeze.json` (per-file and global sha256, input hashes, git state). `--after-freeze` in `grade_hidden.py` and `eval_heldout.py` now requires the bundle to verify against that record.

### 10.4 A3 pre-check verdicts and the A3 development pilot (2026-11-25)

**Pre-check verdicts (the researcher's; AI pre-pass confirmed without change).** `results_tier2_ext/a3/precheck.md`, 14 groups that A2 misses on 5 development tasks.
- *Stated* (the fault breaks a property the docstring states): csn_12 dc06f8 ("GCD(a, b)"); csn_52 0bf431, 705dd5, 74ff62, d42bfd ("Return a list with a string for each True bit"); post_64 085188, 350348, 48398f.
- *No docstring fault*: csn_52 9dfd25 and e5a307 (`[]` for 0 matches the docstring; the reference's `None` breaks it).
- *Open*: csn_54 31bf7c and ef005f (which integer maps to which positional name is not stated); post_24 e5bfbb ("local path" is undefined, and the result depends on the file system); post_64 a849ad (`require_llm_engine` is not a documented metadata item).

post_64 is the deciding task. The reading is recorded explicitly. The constructor ("Initialize the base tool with optional metadata"), `set_metadata` ("Set the metadata for the tool") and `get_metadata` ("Returns the metadata for the tool") refer to the same metadata. The stated property is therefore a round trip: every value passed in comes back. No key names are assumed, and `user_metadata` may come back nested or merged.

**Result:** 3 tasks (csn_12, csn_52, post_64) meet the pre-check rule, so the A3 pilot runs. It is capped at one week and judged by section 7 conditions 1–4, which are unchanged.

Notes for the record:
1. *Detection beyond P* is reported separately. P already kills csn_12 dc06f8, csn_52 0bf431/74ff62/d42bfd and post_64 085188. P misses csn_52 705dd5 and post_64 350348. post_64 48398f has no P verdict (`killed = None`): its members are not in the RQ1 kill matrix, because they were filtered before kill scoring, so P never ran on them. It is reported as a third category, not as a P miss.
2. *Contract gap:* the witness of post_64 350348 (origin `p_scenario`) passes a complex number as `user_metadata`, which is documented as a dict, yet the domain is marked `valid`. The verdict stands, because the fault also shows with a dict. To fix in the next contract round (no change now).
3. *A3 test inputs:* A3 tests must pass on the reference. For csn_52 that leaves only inputs with ≥ 2 named True bits; for post_64 the round trips need distinctive values (not `''`, `None` or `{}`). The agent is not told this: condition 3 counts what A3 finds by itself.
4. *Intervals:* invalid 0/97, 95% CI [0, 3.7%] (one-sided upper 3.0%); over-specified 6/97 (exact interval from 2.3%; weighted 0.076).

**A3 pilot design (fixed before any A3 call).** `src/meta_real_eval/oracles/agent.py`, `scripts/build_a3.py`.
- *Targets:* on each development task with admitted A2 tests, the primary-confirmed discovery groups that no final A2 test kills, in group-id order, at most 3. All three RQ2 models target the same groups, with at most 3 proposals per (model, group). Held-out groups are never shown.
- *Agent input:* the skeleton (docstrings), the reviewed contract's input domain, the reference, and the target fault's diff.
  - *Deviation from the plan text:* P is not shown. P's Pynguin assertions fix reference internals (section 10.3), and showing them would push A3 toward the reference-specific assertions that R7 removed.
- *Task given to the agent:* one `test_a3` that checks only docstring-stated properties, with a `# doc: "..."` quote above every assertion.
- *Checks (the first failure is fed back to the model):*
  1. syntax: one function; only imports at top level;
  2. imports limited to pytest and math;
  3. no private attribute;
  4. no `repr`, `vars` or `__dict__`;
  5. a docstring quote above every assertion;
  6. passes on the reference 3× and alone;
  7. fails on the target fault.

  Contract-valid inputs cannot be checked statically, so they are judged in the condition 1 audit.
- *Sampling:* each model's own profile (temperature from the profile), max_tokens 32,768, seeds derived from (task, group, model, attempt). The responses go to a separate cache under `results_tier2_ext/a3/dev_pilot/runs/<model>/llm_cache`, never the frozen RQ2 caches. The extension exec policy and the canary are active, because model-written code is executed.
- *Merge:* A3-only and A2 ∪ A3 test files per task. A3 tests are run on the validated private-rename control and flagged, not dropped: condition 2 evaluates the flags. The union is re-admitted on the reference.
- *Conditions:*
  - condition 3 is computed by `build_a3.py report` from `eval_heldout` on A3 vs A2;
  - condition 1 uses the Q1 sheet: every A3 test, plus the seeded A2 sample (min(5, n) per task);
  - condition 2 uses the controls plus `grade_hidden --compare` (A2 vs A2 ∪ A3) on development RQ2 completions;
  - condition 4 projects tokens and time per target onto the evaluation targets (counts only).
- `grade_hidden.py` now takes the test names from the hidden file, so A3 tests are graded too (failure kind `a3_property`).
- `submit_vllm_generate.sh --run` runs one script against the gated vLLM server instead of the RQ1/RQ2 phases.

Supervisor communication (the researcher's decision): no interim note. One complete update goes to Gordon once the pilot and its decision are done.

**Section 7 decision (2026-11-26): H = A2.** Recorded in `config/extensions_protocol/canonical_h_decision.json`.
- *Condition 2 fails.* In the gemma development run (7 targets, 7 admitted), the post_24 A3 test `test_h_5` asserts that `extract_local_paths("... /home/user/test.txt and /tmp/log.txt")` returns a non-empty list. 3 development RQ2 completions pass P and A2 and fail it (programs bf7b38, c185c8, f87dd8). All 3 return only paths that exist (`os.path.exists`).
- *The researcher's verdict on all 3 is erroneous rejection.* The docstring ("从文本中提取本地文件路径") does not say whether a local path must exist, so the test enforces one reading of an open specification. Its outcome also depends on the file system: the completions pass if `/tmp/log.txt` exists. This is the same question as the pre-check's *open* verdict on e5bfbb. The rule allows 0 such cases.
- Condition 2 covers every admitted A3 test of every model. The qwen runs can only add rejections, so they cannot change the decision. Conditions 1, 3 and 4 are not needed for it; condition 3 stood at 2 tasks with gemma alone (csn_52, post_24).
- *Not done:* A3's admission rules are not changed, and the inclusion pilot is not re-run. The qwen runs finish only to complete the pilot report and the cost figures.

**A3 limitations (reported with RQ4c):**
1. An admitted A3 test can enforce an interpretation that the docstring leaves open. Passing on the reference cannot catch this, because the reference *is* one interpretation.
2. The docstring-quote check can be gamed. The model put the same generic sentence above every line, so the check proves that a quote is present, not that the assertion follows from it.

Neither limitation is detectable by the admission checks. Both are measured only by human review.

**A3 as the RQ4c comparison arm (option 1; it never enters H; Stage 5 has priority and is not delayed).** Before A3 runs on any evaluation task:
- *Version.* The pilot version is used unchanged: `oracles/agent.py` prompt, rules and checks; `build_a3.py` targets, attempts, sampling and max_tokens. Its file hashes are recorded at the start of the evaluation run, and the version is not changed once evaluation begins. The development pilot results stay in `results_tier2_ext/a3/dev_pilot` and are not overwritten.
- *Human review (pre-registered).* From the evaluation-cohort programs that pass P and A2 but fail ≥ 1 A3 test, a simple random sample of min(30, N) programs is drawn with `random.Random(20261126).sample(sorted(program ids), k)`. Each sampled program is judged true fault / erroneous rejection / unclear against the docstrings. Reported: N, k, the seed, all verdicts, and the erroneous share with a Clopper–Pearson 95% interval. *Unclear* is bounded both ways, and the share is extrapolated to N only as an estimate with that interval.

### 10.5 Grading isolation: one process per hidden test (2026-11-26, before the freeze)

*Check requested before the freeze (post_223 `BedrockAgentCoreContext`, class-level `ContextVar` state).* A2's expected tokens are computed with every scenario in a fresh forked process (`forkserver._fork_one`), but grading ran all hidden tests of a task in one pytest process. Class- or module-level state set by one test was therefore visible to the next.
- Admission ("3× together and once alone") shows that this leak does not change the *reference's* outcomes in source order.
- A completion can still differ from the reference in a way the docstring leaves open that shows only through leaked state. Example: `set_request_context(rid)` keeping the previous session instead of resetting it to `None`. Such a completion would fail H because of the runner, while it passes each test alone.

**Fix:** `grade_hidden.py` and `eval_heldout.py` run every hidden test in its own pytest process (`admission.run_tests_isolated`, recorded as `isolation: per_test_process` in their outputs). This matches how the expectations were computed.
- The H files are unchanged, so the accepted audit (Q1 judges the tests' assertions) still describes them. Admission already showed that every test passes alone on the reference.
- P is graded as before: the historical protocol, all P tests in one process.
- The audit-task grading is re-run under isolation before the freeze, to confirm that P∧H = P still holds there. The development A2/A3 results computed before this change used the shared process; they are re-run under isolation for the pilot report.
- The fix applies to every task, not only post_223. A uniform rule needs no per-task judgment and costs one process per test.

A regression test (`test_isolated_grading_does_not_leak_class_state`) shows the leak under the shared process and its absence under isolation.

**Isolation re-check on the audit tasks (2026-11-26, `round1/grading_isolated.json`).** P∧H = P still holds (760 P-pass, 0 P-pass/H-fail). H-pass falls from 2,773 to 2,765; all 8 newly failing completions are P-fails. Their cause is checked before the freeze. `grade_hidden` now stores each failing test's outcome (`h_outcomes`) and counts timeout-only H failures separately (`h_fail_timeout_only`, `p_pass_h_fail_timeout_only`), because a per-process timeout is a runner limit, not a verdict.

**Reporting decisions for A3 (2026-11-26, review of the pilot design).**
- *Incremental arm.* A3 targets only the discovery groups that A2's final tests miss, so it measures what A3 adds to A2, not A3 against A2 as two separate methods. The thesis calls it the incremental arm. RQ4c reports P, A2 and A2 ∪ A3; A3 alone is reported only as the component. This replaces the "A2 vs A3 on the whole cohort" wording of plan rev. 9.3 (deviation recorded).
- *The `# doc:` check is a traceability check*: every assertion points to a docstring line. It is not a validity check; validity comes only from human review.
- *Passing on the reference shows repeatability, not correctness or environment independence.* Each run already uses a fresh temporary directory, but that does not help with absolute paths or real file-system state (post_24). Tasks whose reference uses the file system, the clock or randomness are tagged *environment-dependent* and reported separately.
- *Naming.* The code's check name `reference_fails` means "the test does not pass on the reference". The name is kept, so the pilot records and later records stay consistent, and it is defined that way in the thesis text.
- *Wording.* A3 is a bounded generate → check → repair loop (LLMutantKiller-style), not a tool-using agent (SWE-agent-style). The result is stated as "failed safety condition 2 on the development pilot (one task, three erroneous rejections)".

**Timeouts under load (2026-11-26).** Two isolated re-grades of the audit tasks with the same code gave different results:
- the first, on a loaded login node with 16 workers: 17 timeout-only H failures (csn_163 `test_h_0`, P-fail completions), H-pass 2,765;
- the second: no timeout, H-pass 2,782.

So the timeouts were caused by machine load, not by the completions. The clean run also confirms the isolation fix: 9 more completions pass H than in the shared-process run (2,782 vs 2,773), with 0 new failures. They were rejected only because of leaked state, and all are P-fails, so P∧H = P and the audit acceptance are unaffected.

*Rule added before the freeze:* `grade_hidden` re-runs every timed-out hidden test once more, alone and sequentially after the parallel pass (`timeout_rerun` per row; `timeout_reruns` count), as the RQ2 evaluator does for whole-suite timeouts. A timeout that persists counts as an H failure and is reported separately (`h_fail_timeout_only`). Grading runs on compute nodes only.

The same applies to held-out detection. `eval_heldout` re-runs timed-out tests once, alone and sequentially. A timeout that persists is **not a detection**, as in the RQ1 suite veto ("a timeout is never a kill"). Before this fix, any non-pass counted as a detection, so a load timeout could count as H detecting a fault. For completions a persisting timeout is an H failure, because the test did not pass, matching how P scores a completion. Both counts are reported separately.

**Isolation-affected groups on the audit tasks (record, 2026-11-26).** Runner versions and files:
- *Shared-process runner* (before commit 715146b): `results_tier2_ext/audit_h/round1/grading.json`. H-pass 2,773; P∧H = P.
- *Isolated runner without timeout re-run* (commit fd1169f), run twice and written to `round1/grading_isolated.json`, overwritten each time:
  - (i) loaded login node, 16 workers: H-pass 2,765, 17 timeout-only failures;
  - (ii) quieter: H-pass 2,782, no timeout.
- *Isolated runner with the sequential timeout re-run* (commit 5af11da), compute node, 12 workers: the final `round1/grading_isolated.json`. H-pass 2,782, `timeout_reruns` 0, P∧H = P.

The intermediate files of (i) and (ii) were overwritten; their totals are recorded here.

In run (i), eight solution groups passed H under the shared runner and failed it under isolation, all with `test_h_0: timeout`, all on RCE_csn_snippet_163, all P-fail, one completion each. Group-id prefixes: 119e016660, 1293b1be39, 1666b5af9e, 16cc322af1, 19a6be7128, 204010eb08, 20b6052657, 221454cf28. The list printed before the session closed may be incomplete; the run counted 17 timeout-only completions. All of them pass H in (ii) and in the final run, so they were load timeouts, not verdicts. The completions that changed in the other direction (H-fail under the shared runner, H-pass under isolation) are listed from the final file in the note below.

### 10.6 A3 v2: pre-registration (2026-11-26; committed before any Stage 5 output is viewed)

The Stage 5 grading job (5397170, frozen H v1) was submitted before this commit. None of its output (`logs/stage5_5397170.out`, `results_tier2_ext/stage5/`) has been opened, and none is opened before this section is committed.

**Scope.** A3 v2 is a separate comparison arm. It never joins H, never changes H v1, and does not replace A3 v1. A3 v1 is kept unchanged: its code, prompt and rules, and its outputs (`results_tier2_ext/a3/dev_pilot`). Stage 5 has priority and finishes first.

**The single experimental change: no access to reference behaviour.** v2 is v1 with only these differences:
1. The generation prompt contains the skeleton (docstrings), the reviewed contract's input domain and the target discovery fault's diff, **but not the reference implementation**. The diff has no context lines (`-U0`).
2. All feedback is value-free:
   - *reference failure:* the status "fails on a correct implementation", the exception type and the failing line in the test;
   - *fault not detected:* the status only;
   - *static checks* (syntax, imports, private access, non-API, doc quote): unchanged, because they do not involve the reference.

   No actual reference value, return value or pytest output is shown.

*Remaining exposure, stated explicitly:* the `-U0` diff shows the changed lines (they are the target fault); the exception type in reference-failure feedback may reveal whether the reference raises. Nothing else about the reference is shown. Held-out faults are never shown to v1 or v2.

**Unchanged from v1 (shared):**
- the checks and their order;
- at most 3 attempts per (model, target) and 3 targets per task;
- the three RQ2 models, each with its own sampling profile;
- max_tokens 32,768.

Seeds are derived from (version, task, group, model, attempt), and each version has its own response cache.

**Targets.** One shared target list for v1 and v2 is computed by v1's rule: per task, the primary-confirmed discovery groups that no final A2 test kills, in group-id order, at most 3. It comes from the frozen H v1 bundle and `results_tier2_ext/witness/full`. It is frozen as `config/extensions_protocol/a3_targets_v1.json` (with sha256) before either evaluation run.

**Population.** The 55-task evaluation cohort: H v1-ready tasks minus the 20 audit-reserved tasks. These are the Stage 5 completions.

**Arms**, on the same population: (1) P; (2) P + A2 (= P∧H v1); (3) P + A2 + A3 v1; (4) P + A2 + A3 v2. Grading uses the isolated runner with the sequential timeout re-run (section 10.5).

**Primary measure: erroneous-rejection share per version.**
- *Population N_v:* solution groups (distinct programs) that pass P and A2 and fail ≥ 1 A3 vN test.
- *Sample:* k_v = min(30, N_v) programs, drawn as `random.Random(20261126).sample(sorted(program ids), k_v)` separately for each version.
- *Verdicts:* each sampled program is judged against the docstrings and contract as true fault / erroneous rejection / unclear.
- *Always reported:* N_v; k_v; the counts of clearly erroneous and of unclear; the lower share (unclear counted as true fault) and the upper share (unclear counted as erroneous), each with a Clopper–Pearson 95% interval; the estimated erroneous count (share × N_v, with the interval scaled the same way); and completion counts next to program counts.
- *Small-sample fallback (pre-registered):*
  - if N_v < 10, the counts are reported descriptively and the main comparative result is the secondary measure (a);
  - if N_v = 0, the rate is undefined (never reported as 0).

  No precise rate is claimed from small samples, and no v1-vs-v2 significance is claimed unless the intervals separate.

**Secondary measures.**
- (a) *Detection beyond A2:* primary-confirmed held-out fault groups detected by P + A2 + A3 vN and not by P + A2, as groups and as tasks. A timeout is never a detection.
- (b) *Test validity:*
  - Draw a random sample of min(30, T) target groups with `random.Random(20261127)`, where T is the number of targets with ≥ 1 admitted test in either version.
  - For each sampled target, review each version's own admitted tests (valid / over-specified / invalid). The tests are not paired, and they are not presented as paired.
  - Report each version's valid share with a Clopper–Pearson interval.

**Also reported:**
- tests generated and admitted;
- coverage, defined as the share of targets that receive ≥ 1 admitted test (not code coverage);
- held-out detection per arm;
- attempts, tokens and wall time per model.

**Diagnostics (not proof).** Environment-dependence tags: per task, whether the reference uses the file system, the clock or randomness (os, pathlib, open, shutil, tempfile, glob, time, datetime, random, uuid); per test, absolute-path string literals. A missing tag does not show that a test is environment-independent. Leave-own-model-out: per-model results of arms 3 and 4 without the A3 tests written by the same model.

**Order and safeguards.**
1. Stage 5 analysis.
2. v2 code, with a test that pins v1's prompt and feedback byte for byte.
3. v2 on the development tasks: a technical smoke test only. Any change after it must be a documented defect fix, not tuning.
4. Freeze the target list.
5. At the start of each evaluation run, record the sha256 of `oracles/agent.py` and `scripts/build_a3.py`, the prompts, model identity and serving info, the configuration and the seeds.
6. Run v1 and v2 on the cohort (`results_tier2_ext/a3/eval_v1`, `.../eval_v2`).
7. Grading, the review samples, the report.

Neither version is changed after its evaluation run starts, and nothing is tuned on evaluation outcomes. A better or worse v2 is reported as it is.

**Stage 5 analysis fixed before any Stage 5 output was viewed (2026-11-26, review of `analyze_stage5.py`).**
- *Cohort from the freeze record:* the graded bundle must verify against `hidden_v1_freeze.json`; the graded task set must equal the frozen set; the audit tasks must lie inside it; and the cohort must have exactly 55 tasks. Otherwise the script stops.
- *Grading files name their H:* `grade_hidden` now writes `frozen_h_sha256` under `--after-freeze`. Job 5397170 started before this change, so its file has no such field, and the analysis verifies its bundle directly.
- *τ_b keeps the tie cases:* tasks where P separates the models but P∧H ties them are counted as `ranking_collapsed_to_tie`, never dropped; tasks tied under P are counted, with `tie_broken_by_h`.
- *Exception-only* is compared as a set.
- A `run_manifest.json` is written.
- The tests are in `tests/test_scripts/test_analyze_stage5.py`.

Two review concerns were checked and found not to be bugs, and tests now cover them:
- the csn/post split matches the real label format `RCE_csn_snippet_<n>`;
- "timeout-only" already means "every failing test timed out", because `h_outcomes` holds only the failing tests.

**Record completions (2026-11-26).**
- *The changes in the other direction, from the final files:* eight solution groups (9 completions) were H-fail under the shared-process runner (`round1/grading.json`) and H-pass under isolation (`round1/grading_isolated.json`, commit 5af11da). All are on RCE_csn_snippet_163 and all are P-fail. Group-id prefixes: 004eb66b87 (2 completions), 0256cabd57, 045444bb44, 0724499dde, 09681b0c8c, 098386a63f, 0a3742189e, 1145887f05. This accounts for the 9-completion difference (2,782 vs 2,773). These completions were rejected only because of state leaked from earlier tests.
- *Tag:* `tier2-hidden-v1` was first created on 5af11da, the commit before the freeze record. It was moved to 4e4e8ce, the commit that adds `hidden_v1_freeze.json`, and verified on freia (`freeze_h.py verify`: OK, 75 tasks, bf0ec5d2…).
- *Stage 5 job 5397170 failed at start* (`source: not found`: `sbatch --wrap` runs `/bin/sh`) and produced no output. So no Stage 5 output existed before the section 10.6 commit, and the Stage 5 grading runs after it.

### 10.7 Stage 5 first results and the post-freeze validity review (2026-11-27)

**Run.** Grading job 5397182 (frozen H v1 `bf0ec5d2…`, isolated runner with the timeout re-run), followed by `analyze_stage5.py`. Only the aggregate report has been viewed so far; no individual P-pass/H-fail case has been opened.

**Aggregate (cohort of 55 tasks, 8,070 completions, all relations):**
- P pass 2,374; P∧H pass 1,596; **P-pass/H-fail 778** (32.8% of P-pass), on **9 tasks**: csn_119, csn_120, csn_147, csn_220, csn_240, csn_82, post_165, post_223, post_68.
- Failure kinds: value 456, type 266, unexpected exception 25 (exception-only 25), stopped earlier 31. No timeout-only case; 0 completions without a P verdict.
- 28 tasks have at least one P-passing completion (26 in `original`).
- pass@1 (`original`), P vs P∧H:
  - gemma 0.275 → 0.200 (−0.075 [0.018, 0.147]);
  - qwen36 0.356 → 0.262 (−0.095 [0.022, 0.171]);
  - qwen38 0.287 → 0.182 (−0.106 [0.033, 0.189]).
- Ranks: P qwen36 > qwen38 > gemma; P∧H qwen36 > gemma > qwen38.

**Corrections to the analysis made after this report was seen (labelled as such).**
1. *τ_b "below 1" count:* the report said "mean 1.0, below 1 on 5", which is impossible. `kendalltau` returns 1 − ε for identical rankings, so the comparison now uses a 1e-9 tolerance. No τ value changes; only the count does.
2. *Pairwise model gaps with intervals:* the plan asks for the leaderboard "with n and intervals", and a rank change between two close models (gemma 0.200 vs qwen38 0.182 under P∧H) cannot be read without them. Every model pair's mean score gap under P and under P∧H is now reported, paired by task, with a task-cluster bootstrap interval. It is an addition, and no earlier number changes.

**Why a further review is needed.** The audit's Q2 (erroneous rejection) was empty, because the 20 audit tasks had no P-pass/H-fail case (section 10.3). The accepted audit therefore says nothing about whether these 778 rejections are real faults. Q1 judged sampled tests on the audit tasks only, not on these 9 tasks. Until reviewed, the 778 are operational disagreements between P and H (D7), not confirmed faults. H is not changed whatever the review finds: it measures H, it does not tune it.

**Post-freeze validity review (pre-registered here, before any case is opened).**
- *Population:* every P-pass/H-fail solution group (program) on the 55 cohort tasks.
- *Sample:* per task, a seeded random min(10, n) of its programs (`audit_h.review_sample`: ids sorted, `random.Random(sha256(f"{seed}|stage5-review|{task}"))`, seed = the extension seed). At most 90 programs on 9 tasks.
- *Verdict per program*, against the skeleton docstrings and the contract only, never the reference: true fault / erroneous rejection / unclear.
- *Estimates* (`audit_h.py estimate`):
  - the erroneous share among P-pass/H-fail programs, as a ratio estimate weighted by n/k per task, with a task-cluster bootstrap (B = 2,000) and a Clopper–Pearson interval on the counts;
  - *unclear* bounded both ways;
  - the same estimate weighted by completions.
- *Reading:*
  - against section 6's limits (erroneous ≤ 10% point, ≤ 25% upper bound);
  - within the limits: P-pass/H-fail is reported as H rejections that are mostly real faults, with the estimate and interval;
  - beyond the limits: the Stage 5 drop is reported as not validated (H rejects many acceptable completions), and the P vs P∧H numbers are shown only with the correction bounds (P∧H with the estimated erroneous rejections added back).
- *Reported in any case:* per-task results (the 778 are concentrated on 9 tasks, so the bootstrap has only 9 clusters and its interval is wide), the failure kinds of the sampled programs, and the review counts.

**A3 development pilot, all three models (2026-11-27; qwen36 rerun on an H200, job 5397181).**
- Each model has 7 targets. gemma and qwen38 admitted 7 of 7; qwen36 admitted 6 of 7 (post_64 2 of 3). That makes 20 A3 tests: csn_52 9, post_24 3, post_64 8.
- Condition 2: **15** extra rejections, all on post_24; every model wrote a post_24 test of the same kind.
- Condition 3: still 2 tasks (csn_52, post_24). No model's test detects a post_64 held-out group.
- Cost per target: gemma 4.1k tokens, about 600 s (gateway); qwen36 10.5k tokens, about 62 s; qwen38 7.5k tokens, about 82 s.
- 112 evaluation targets projected.

The section 7 decision (H = A2) stands; with all three models, condition 3 would also fail.

**Review sheet (2026-11-27).** `results_tier2_ext/stage5/review/` holds 49 programs on 9 tasks, drawn by the pre-registered rule. While preparing the overview by failure kind, two systematic causes were found. They are recorded here as facts; the verdicts remain the researcher's.
- **(A) Implementation defect: constructor observations bypass R7.**
  - *Mechanism:* the constructor step is always asserted at `value` level (section 10.2: "constructors are always value"). For an own-class object whose contract lists accessors, the reference's observation is an `obj` token that embeds each accessor's value. So `regression.expected_tokens` asserted those property values exactly, ignoring the accessors' own R7 levels.
  - *Affected:*
    - csn_119 and csn_120: `prop` is at level `none`, yet H asserts `prop == "Property"`;
    - csn_240: `payload` is at level `type`, yet H asserts the exact dict with camelCase keys.

    That is 450 of the 778 P-pass/H-fail completions.
  - *Scope:* it is the same kind of error as the `repr(obj)` bug of section 10.3, an implementation of R7 that asserts more than the specification level. The audit did not catch it: Q1 sampled tests on the audit tasks, and Q2 was empty.
- **(B) R7 review errors: `type` was kept where the reference contradicts the docstring.** This breaks the section 10.2 rule "type only if the reference agrees with the docstring".
  - csn_147 `hexdigest`: the docstring says "Hexadecimal digest.", the reference returns `None`, and H asserts kind `none`;
  - post_165 `get_visited_urls` and `get_searched_queries`: the docstring says "Returns: List of …" and the annotation is `-> List[str]`, but the reference returns a `set`, and H asserts kind `set`.

  That is 266 completions, all of the 266 `type` failures.
- **The remaining 62 completions** are on csn_220, csn_82, post_223 and post_68: undefined inputs under exception rule (b) (out-of-range `pos`, empty keys), a constructor signature the skeleton leaves open, and the post_223 session-reset question. These need case-by-case verdicts.

H v1 is not changed. Whether a corrected H is evaluated as a labelled post-hoc sensitivity is a separate decision, recorded when taken.

**Review verdicts (the researcher's, 2026-11-27; AI pre-pass per cluster checked and accepted).** Of 49 programs: 39 erroneous rejection, 10 unclear, 0 true fault.
- *Erroneous rejection:* R-1–19 and R-22 (clusters A and B), R-24–33 (B), R-23 (undefined input: `pos` beyond the string, like post_185 and post_112), and post_68's constructor cases R-40–43, 45, 46, 48, 49 (empty key: "invalid key" is undefined).
- *Unclear:* R-20 and R-21 (the constructor signature is not in the skeleton), R-34–39 (does `set_request_context` without a session reset it?), R-44 and R-47 (`get('')` raises although the docstring promises None "if not found").

By section 10.7's reading this is far beyond section 6's limits: **the Stage 5 drop under H v1 is not validated.** H v1 stays the primary, pre-registered result and is reported as not validated.

### 10.8 H v1.1: a post-hoc corrected hidden suite, reported as a sensitivity (pre-registered 2026-11-27, before any v1.1 code or outcome)

**Status.** H v1.1 is a labelled post-hoc correction, decided after the Stage 5 v1 outcomes and the review were seen. H v1 remains the primary result. v1.1 is the **last revision**: whatever its review shows, no v1.2 follows. Both are reported side by side.

**Fix A (implementation; all 75 tasks; with a regression test).** When an expected token is an own-class `obj` token at `value` level (the constructor step, or any value-level callable returning an own-class object), its fields no longer inherit `value`:
- a field that is a callable or property with its own R7 entry is restricted to that entry's level;
- a field without an R7 entry (a plain attribute) is not asserted. This is the conservative choice: neither its value nor its type is promised by a reviewed specification.

The object's class is still asserted. `spec.spec_diff` compares `obj` tokens field by field with the same rules. On v1 tokens it gives exactly the old result, because the frozen v1 tests import it at run time. A regression test pins this.

**Fix B (R7 rule "type only if the reference agrees with the specification", applied to every `type` entry asserted by at least one H v1 test on the 75 tasks).**
1. *Callables with a return annotation in the skeleton:* mechanical. The annotation maps to allowed type families: `List`/`Sequence`/`Tuple`/`list`/`tuple` → seq; `Set` → set; `Dict`/`Mapping` → map; `str`; `bytes`; `int`/`float` → number; `bool`; `None` → none; `Optional[X]` → X or none; a class name → that object. If the family the reference shows in H v1 is not allowed, the entry becomes `none`; otherwise it stays `type`.
2. *Callables without a return annotation:* re-reviewed on a sheet that shows only the callable, its docstring and the family the reference shows. It shows no grading outcome and no completion. Question: does the docstring state or clearly imply this kind of return value? Keep `type`, or set `none`.
   - *Disclosure:* the reviewer has seen the Stage 5 review cases of 9 cohort tasks, so the review is blind to outcomes except for those tasks; their entries are marked on the sheet.

The result is a new file `config/extensions_protocol/output_spec_v1_1.json`, which records each change and its reason. `output_spec_v1.json` is unchanged.

**Cluster C: no contract change.** Instead, a pre-registered sensitivity separates *exception-caused* H failures:
- a failing test counts as exception-caused when its only failure kinds are `unexpected_exception`, or `stopped_earlier` where the candidate raised at an earlier step at which the reference did not raise;
- a program counts as exception-caused when all its failing tests are.

Reported for v1 and v1.1: P∧H with exception-caused rejections counted as passes, next to the primary P∧H.

**Build of v1.1.**
- *Tests:* exactly the H v1 tests (same scenarios, steps and names; no re-selection). Their expectations are re-derived from fresh reference runs under `output_spec_v1_1.json` and Fix A, with the nondeterminism masks recomputed as in v1. By construction every v1.1 assertion is the same as, or weaker than, the v1 one; this is checked mechanically for every test.
- *Admission and control:* the same admission (3× together and alone on the reference) and the validated private-rename control as v1. A test that fails admission is dropped and reported.
- *Freeze:* as `results_tier2_ext/hidden_v1_1`, with record `config/extensions_protocol/hidden_v1_1_freeze.json` and tag `tier2-hidden-v1.1`.
- *No new Q1 audit:* v1.1 assertions are a subset of v1's, so test validity can only stay the same or improve.

**Evaluation of v1.1.**
- Isolated grading of the same stored completions; the same `analyze_stage5.py`, with the v1.1 record and the same 55-task cohort.
- *Fresh review:* per task, a seeded random min(10, n) of the v1.1 P-pass/H-fail programs, with seed tag `stage5-review-v1.1`. Same verdict rules and the same section 6 limits.
- Both versions report every Stage 5 number and the C sensitivity.

**A3.** The A3 targets stay frozen from A2 v1 (`a3_targets_v1.json`, computed from the H v1 bundle), whatever v1.1 changes. The A3 arms are reported on top of A2 v1, as pre-registered in section 10.6, and on top of A2 v1.1 as a sensitivity.

**Review estimate, H v1 (`results_tier2_ext/stage5/review/estimates.json`, 49 programs on 9 tasks).**
- *Erroneous share among P-pass/H-fail programs:*
  - unclear counted as a true fault (lower bound): **0.854**, task-cluster bootstrap [0.616, 1.0]; Clopper–Pearson on the counts 39/49 [0.657, 0.898];
  - unclear counted as erroneous (upper bound): **1.0**, Clopper–Pearson 49/49 [0.927, 1.0].
- *Weighted by completions:* 0.979 [0.928, 1.0] (lower) and 1.0 (upper).
- Section 6's limit (≤ 10%, upper ≤ 25%) is exceeded by a wide margin.

The bootstrap has only 9 task clusters, so its intervals are wide; the conclusion does not depend on them. **H v1's Stage 5 drop (P-pass/H-fail 778, pass@1 −0.075 to −0.106) is reported as not validated: almost all of it is H rejecting acceptable completions.**

**Implementation notes for H v1.1 (2026-11-27, before any v1.1 output).**
- *Code:* `regression.restrict_fields` and `expected_tokens(fix_a=True)` for Fix A. `spec.spec_diff` compares restricted object tokens field by field; on every unrestricted token, all v1 tokens included, it calls `api_diff` exactly as before (a regression test compares the two on v1 tokens).
- *Fix B:* `scripts/h_v11.py types` lists every `type`-level output that an H v1 test asserts (step outputs, and object fields that Fix A turns into `type` assertions).
  - Return annotations are mapped mechanically, as listed in section 10.8.
  - Dunder methods with a language-defined return kind are treated as annotated: `__str__`, `__repr__` and `__format__` → str; `__len__` and `__hash__` → number; `__bool__` → bool; `__bytes__` → bytes.
  - Everything else goes on the blind sheet `fixb_sheet.md`.
- *Build:* `h_v11.py spec` writes `output_spec_v1_1.json` with every change and its reason. `h_v11.py build` runs on the verified H v1 bundle and stops if any v1.1 assertion is not implied by the v1 one.
  - *Same cohort:* every H v1 task stays in v1.1. If no test is left for a task, its v1.1 suite is empty (H passes every completion), recorded as `empty_suite`, so v1 and v1.1 cover the same 55 cohort tasks.
- *Freeze and versions:* `freeze_h.py --version tier2-hidden-v1.1` writes `hidden_v1_1_freeze.json`. `verify`, `grade_hidden --after-freeze` and `analyze_stage5.py` pick the record named by the bundle's own manifest.
- *Cluster C:* `grade_hidden` flags `exception_caused` per P-pass/H-fail program. `grade_hidden --annotate` adds the flag to the existing v1 grading by replaying only those programs' failing tests. `analyze_stage5.py` reports the exception-tolerant P∧H next to the primary one.

**Fix B, implementation clarification (2026-11-27, after checking the mechanical decisions, before any verdict or build).** A `type` assertion names one kind, the reference's. When an annotation allows several kinds (`Optional[X]`, `Union[...]`, `X | None`), asserting the reference's single kind over-specifies: for post_218 `value -> str | None`, the reference returns None, and a `type` assertion would reject a completion returning a `str`. Such entries therefore become `none`. Among the 86 mechanical decisions this changes only post_218 `value`. The other 85 were checked: protocol dunders (`__repr__`/`__str__` → str, `__len__` → number) and single-kind annotations that match the reference stay `type`; post_165's two `List[str]` getters (the reference returns a set) become `none`.

**Cluster C on H v1 (`results_tier2_ext/stage5/grading_annotated.json`, `grade_hidden --annotate`).** 47 of the 115 P-pass/H-fail programs (56 completions) are exception-caused. With them counted as passes, the pass@1 drop under H v1 (`original`) shrinks only slightly:
- gemma −0.073 [0.018, 0.146];
- qwen36 −0.091 [0.018, 0.164];
- qwen38 −0.091 [0.018, 0.164].

The exception rule explains little of the drop. Causes A and B explain most of it (section 10.7).

**Fix B verdicts (2026-11-27).** The 23 blind entries were suggested by the AI pre-pass and checked and confirmed entry by entry by the researcher: **19 keep, 4 none** (B-2 `get_project_template`: "Project data" does not name a kind; B-3 `hexdigest`, B-17 `field`, B-18 `record_cls`: the reference returns None, which contradicts the docstrings). Expected spec result: 7 level changes (3 mechanical: post_165 ×2 and post_218; 4 blind). The verdicts and the mechanical decisions are committed in `config/extensions_protocol/output_spec_v1_1_fixb.json`; `output_spec_v1_1.json` records the sha256 of the files it was derived from. `types` never overwrites a verdict file.

*Where the verdicts can matter.* Every v1.1 assertion is the same as or weaker than v1's. So on a task without any P-pass/H-fail program under v1 (all but 9 cohort tasks), v1.1 cannot create one: a Fix B verdict there cannot change Stage 5 pass rates; it can change only H outcomes on P-fail completions and held-out detection. The verdicts that can affect Stage 5 sit on the seen tasks (B-3 csn_147, B-11/B-12 csn_220, B-13 csn_240), where the review was not blind. Three of these four are `keep`, the direction that keeps assertions and can only reject more, so they do not favour H. B-3 `none` follows the section 10.2 rule (the reference contradicts the docstring), not the review cases.

**Stage 5 under H v1.1 (2026-11-27; frozen `tier2-hidden-v1.1`, commit 1d42220; `results_tier2_ext/stage5_v1_1/`).** The build kept all 386 tests on the 75 tasks (0 dropped). The 14 tasks whose assertions became weaker are the ones Fix A or Fix B touches. Only the aggregate report has been viewed; no v1.1 case has been opened.
- P pass 2,374 (unchanged); P∧H pass 2,312; **P-pass/H-fail 62** (2.6% of P-pass; v1: 778, 32.8%), on **4 tasks**: csn_220, csn_82, post_223, post_68. The other five v1 tasks (csn_119, csn_120, csn_147, csn_240, post_165) have none left.
- Failure kinds of the 62: stopped earlier 31, unexpected exception 25, value 6. 56 are exception-caused (cluster C). All 6 value cases are outside the `original` relation.
- pass@1 drop (`original`, P − P∧H): gemma 0.002 [0.000, 0.006], qwen36 0.004 [0.000, 0.011], qwen38 0.015 [0.000, 0.044] (v1: 0.075 to 0.106).
- Cluster C sensitivity (`original`): with the exception-caused rejections counted as passes, P∧H = P for every model. Under v1.1, everything H adds to P on the `original` relation is a completion that raises or stops where the reference does not.
- Ranking: qwen36 is first under P and under P∧H. The gemma–qwen38 order is not established under either (gap −0.013 [−0.093, +0.071] under P; 0.000 [−0.073, +0.076] under P∧H).
- Timeout-only H failures: 0.

Whether the 62 are true faults or invalid inputs (an input outside the documented contract, where the reference happens not to raise) is what the pre-registered v1.1 review decides.

**Two tooling fixes before the v1.1 review (no effect on any grading).** `analyze_stage5.py` rounds the mean scores to 12 decimals before ranking: two equal means summed in another order differ by about 1e-17, and the report showed a gemma/qwen38 rank change with a gap of +0.0000. `audit_h.py review` checks the bundle against its freeze record and the grading against that record's digest, and it shows the R7 levels of the bundle's own spec (`output_spec_v1_1.json` for v1.1; it always showed v1's before). The v1 review sheet was built on v1, so it is not affected.

**Review of H v1.1 (2026-11-27; `results_tier2_ext/stage5_v1_1/review/`, seed tag `stage5-review-v1.1`).** The pre-registered rule drew 19 programs on the 4 tasks. The AI pre-pass was checked and accepted item by item by the researcher: **9 erroneous rejection, 10 unclear, 0 true fault.**
- *Not fully a fresh sample.* On csn_220 (2 programs), csn_82 (1) and post_223 (6), every program was drawn, so these 9 are the same programs as in the v1 review. They were judged the same way as in v1. Only the 10 post_68 programs are new (none of them was in the v1 sample).
- *The patterns:*
  - csn_82 `relevant_part('', 442)`: a position past the end of the string, which the docstring leaves undefined. Erroneous rejection.
  - post_68, 8 programs: `AgentState({'': ...})` is rejected because the empty key is treated as invalid. `set` documents "ValueError if key is invalid" and does not define invalid. Erroneous rejection.
  - post_68, 2 programs: `get('')` raises, while `get` documents no exception and "None if not found". Unclear.
  - post_223, 6 programs: after `set_request_context(id)` without a session, the old session id is kept, where H expects None. Unclear: the docstring does not say whether a new request context clears the session.
  - csn_220, 2 programs: the completion adds a required-argument `__init__`, so `RateLimitsInfo()` fails. The skeleton shows no `__init__`, but construction is not documented. Kept unclear as in v1. Calling these true faults would be a post-hoc change in H's favour; the upper and lower bounds below cover both readings.
- *Estimate (`estimates.json`):*
  - erroneous share among the P-pass/H-fail programs, unclear counted as a true fault: **0.683**, task-cluster bootstrap [0.0, 0.804] (4 clusters only);
  - with unclear counted as erroneous: **1.0**;
  - Clopper–Pearson on the unweighted counts: 9/19 [0.244, 0.711] and 19/19 [0.824, 1.0]. The weighted point lies near the upper end of the unweighted interval because the post_68 items carry weight 4.4;
  - weighted by completions: 0.729 (lower) and 1.0 (upper);
  - section 6's limit (≤ 10%, upper ≤ 25%) is exceeded.

**H v1 and H v1.1 side by side (evaluation cohort, 55 tasks, `original` relation unless stated).**

| | H v1 (primary) | H v1.1 (post-hoc sensitivity) |
|---|---|---|
| P-pass/H-fail completions (all relations) | 778 (32.8% of P-pass), 9 tasks | 62 (2.6%), 4 tasks |
| exception-caused among them | 56 | 56 |
| pass@1 drop P − P∧H | 0.075 to 0.106 | 0.002 to 0.015 (every CI includes 0) |
| drop with exception-caused counted as passes | 0.073 to 0.091 | 0 |
| reviewed programs | 49 on 9 tasks | 19 on 4 tasks (9 shared with v1) |
| verdicts | 39 erroneous, 10 unclear, 0 true fault | 9 erroneous, 10 unclear, 0 true fault |
| erroneous share, lower / upper | 0.854 / 1.0 | 0.683 / 1.0 |
| order of the three models | qwen36 first; under P∧H gemma ahead of qwen38 (0.200 vs 0.182) | qwen36 first; gemma and qwen38 tied under P∧H (gap 0.000 [−0.073, +0.076]) |

**What is concluded.** Neither version gives evidence that H finds faults that P misses on the evaluation cohort. No program in either sample was judged a true fault; the unclear programs (10 in each) are the only candidates. Under v1, nearly all of the drop is H rejecting acceptable completions. Under v1.1, that drop is almost entirely gone. What remains is small, at least two thirds erroneous by the lower bound, and, on the `original` relation, entirely exception-caused. As pre-registered, v1 stays the primary result and is reported as not validated; v1.1 is the last revision, and no v1.2 follows. For the thesis: on this benchmark, a reference-differential hidden suite either over-specifies (v1) or, once restricted to the specified outputs, adds almost nothing to P (v1.1).

### 10.9 Pipeline review before A3 v2, and the A3 v2 implementation (2026-11-27)

**Review of the Stage 4 and Stage 5 code (build, freeze, grading, analysis, review).** I found no defect that changes a reported number. Checked in particular:
- *Fix A with no field left:* an object token whose fields all lose their R7 entry becomes `["obj", class, {}]`. `api_diff` compares only the expected token's fields, so it accepts any object of that class: weaker than v1, as the subset rule assumes.
- *Exception-caused flag:* it uses the step status (`EXC:`) and requires no failing assertion before the first unexpected raise. A constructor that raises is counted as "stopped earlier", and it is exception-caused too.
- *v1.1 freeze record:* its source is the h_v11 build output (`a2/full_v2_1`), v1's is `a2/full_v2`, and the digests differ. The v1.1 freeze reuses the round 1 audit acceptance (the audit judged H v1). That is sound only because every v1.1 assertion is the same as or weaker than v1's, which the build checks test by test. It is stated here because the record does not say it.

**Two pre-registered analyses were not yet built or run.** Both are added now, before any of their outputs exist:
- *RQ4c main (plan, Stage 4): held-out detection of canonical H vs P on the evaluation cohort.* `eval_heldout.py` now:
  - aggregates the 55-task cohort as well (`--audit`), next to all 75 frozen tasks;
  - reports the share of a task's groups found by H and not by P (`mean_task_rate_h_only`);
  - gives task-cluster bootstrap intervals (B = 2,000, seed 20261127) for P, H, P∨H and H-only.

  It runs on H v1 (primary) and H v1.1 (sensitivity).
- *RQ3 with H (plan, Stage 5; frozen in `rq3_population_v1.json`): `scripts/analyze_rq3_h.py`.* It is task level and descriptive.
  - Population: the held-out half of the τ_div split ∩ the Stage 5 cohort.
  - RQ3-scored solutions are rebuilt by RQ3's own rule: per selected relation and model, the first P-passing completion, else the first completion.
  - Labels: primary ≥ 1 scored solution P-pass/H-fail; secondary ≥ 1 fails P∧H. Sensitivity: the first completion of every cell.
  - Metrics: AUC; sensitivity, specificity and J only at τ_div = 0.1667 (`score ≥ τ`).
  - It runs on the v1 grading (primary) and the v1.1 grading (sensitivity). The validity reviews (sections 10.7 and 10.8) found no true fault among the P-pass/H-fail programs, so the primary label measures operational disagreement only (D7), not faults. It is reported that way.

**Arm gate.** `grade_hidden` and `eval_heldout` accept `--arm-of <frozen bundle>` with `--after-freeze`. An A3 directory is never frozen. It may be graded on evaluation tasks only once the named bundle verifies against its record, and only on that bundle's tasks (`freeze_h.unlock`). The grading records the arm and the bundle's digest.

**A3 v2, as pre-registered in section 10.6 (order step 2).**
- `oracles/agent.py`:
  - `first_prompt_v2` is v1's prompt without the reference block. The fault diff is produced with no context lines (`fault_diff(..., n=0)`).
  - `check_v2` runs v1's checks in v1's order. Only the reference-failure message differs: "the test fails on a correct implementation", followed by the exception type and the failing line of the test.
  - Those two items come from a separate diagnostic run of the same test. A wrapper prints the exception type and the line number of the innermost frame in the test file. No value, no exception message, no pytest output and no line of the reference reaches the model.
  - The not-detected message and the static-check messages are v1's.
  - `run_target` takes `checker` (default v1). The repair message is the same.
- *v1 is pinned* (`tests/test_witness/test_a3_v2.py`): the sha256 of v1's prompt on a fixed input, of v1's diff, of `SYSTEM + RULES`, and of the source of `check`, `first_prompt`, `static_check` and `domain_text`, as they were at commit 1d42220. With `--version v1`, `build_a3.py` calls exactly the pilot's code path, seeds and cache salts (`a3v1:...`).
- `scripts/build_a3.py`:
  - `--version v1|v2`. The seeds and cache salts are `a3<version>`, and each output directory has its own cache.
  - `freeze-targets` writes `a3_targets_v1.json` once, by v1's rule, on the 55-task cohort of the verified H v1 bundle. It stores each target's code sha256 and the H v1 digest, and it never overwrites the file.
  - `run --targets` (evaluation) uses exactly that list. It stops if a target's code differs or if `--a2` is not the frozen H v1. A record of the other version is never reused.
  - Every run writes a run manifest first (safeguard 5): the sha256 of `agent.py`, `build_a3.py`, the LLM config and the target list; the model's config and endpoint; temperature, max_tokens and attempts; the prompt hash; and the seed rule.
  - `merge --targets` builds the A3-only and A2 ∪ A3 files for the cohort.

**Next, as pre-registered:**
1. the v2 smoke test on the development tasks (technical only);
2. freeze the target list;
3. the v1 and v2 evaluation runs;
4. grading with `--arm-of results_tier2_ext/hidden_v1`, then the review samples.

**A3 v2 smoke test on the development tasks (2026-11-27; `results_tier2_ext/a3/dev_smoke_v2`, gemma4-31b-it through the gateway; order step 3).** Technical check only.
- 7 targets on 5 tasks, **7 admitted**. In the v1 pilot, gemma also admitted 7 of 7.
- 13 attempts in all: 7 admitted, 3 `no_doc_quote`, 2 `reference_fails`, 1 `fault_not_detected`.
- Both reference-failure messages had the value-free form, e.g. "the test fails on a correct implementation (AssertionError raised at line 9 of the test: `assert result == ["bit1"]`)". The literal in it is the model's own test line, not a reference value.
- No defect was found, so A3 v2 is unchanged after the smoke test.

**A3 target list frozen (order step 4).** `config/extensions_protocol/a3_targets_v1.json` was computed by `build_a3.py freeze-targets` on the verified H v1 bundle and `results_tier2_ext/witness/full`. It holds **77 targets on 37 of the 55 cohort tasks**; the other 18 tasks have no surviving primary-confirmed discovery group with runnable code. It is committed before either evaluation run starts.

### 10.10 RQ4c main and RQ3 with H: results (freia, 2026-11-28)

**RQ4c main: held-out detection of H vs P on the 55-task cohort** (`eval_heldout.py --audit`; task-cluster bootstrap, B = 2,000, seed 20261127). The unit is a held-out primary-confirmed fault group. "H-only" means that H detects the group and P does not. The rate is the mean over tasks of the share of a task's groups.

| population | H | tasks | groups | P detects | H detects | H-only | P-only | H-only mean task rate [95% CI] |
|---|---|---|---|---|---|---|---|---|
| primary | v1 | 51 | 201 | 135 | 99 | 15 | 51 | 0.074 [0.032, 0.119] |
| primary | v1.1 | 51 | 201 | 135 | 91 | 10 | 54 | 0.046 [0.016, 0.086] |
| primary/generated | v1 | 51 | 188 | 126 | 99 | 15 | 42 | 0.075 [0.033, 0.121] |
| primary/generated | v1.1 | 51 | 188 | 126 | 91 | 10 | 45 | 0.048 [0.017, 0.089] |
| primary/p_scenario | v1, v1.1 | 6 | 13 | 9 | 0 | 0 | 9 | 0 |
| stage0_nonequiv | v1 | 52 | 235 | 153 | 99 | 15 | 69 | 0.069 [0.029, 0.113] |
| stage0_nonequiv | v1.1 | 52 | 235 | 153 | 91 | 10 | 72 | 0.044 [0.014, 0.081] |

- P detects more groups than H in every population. H adds a small number of groups that P misses: 15 with v1 and 10 with v1.1. Both intervals stay above 0.
- H detects none of the 13 groups that come from P's own scenarios.
- The stage0_nonequiv population gives the same H-only counts as the primary one, so the H-only gain does not depend on that choice.
- The v1.1 correction (section 10.8) removes 5 of the 15 H-only groups. The H v1 result is the primary one. v1.1 is the sensitivity analysis.

**RQ3 with H: task level, descriptive** (`analyze_rq3_h.py`; 32 tasks = held-out split of 188 ∩ cohort of 55; τ_div = 0.1667, rule `score ≥ τ`).

| selection | label | H | positives / 32 | AUC | sensitivity | specificity | J |
|---|---|---|---|---|---|---|---|
| primary | primary (P-pass, H-fail) | v1 | 4 | 0.304 | 0.500 | 0.321 | −0.179 |
| primary | primary (P-pass, H-fail) | v1.1 | 2 | 0.233 | 0.500 | 0.333 | −0.167 |
| primary | secondary (fails P∧H) | v1 | 30 | 0.667 | 0.667 | 0.500 | 0.167 |
| primary | secondary (fails P∧H) | v1.1 | 29 | 0.747 | 0.690 | 0.667 | 0.356 |
| primary | reference: fails P (not pre-registered) | – | 28 | 0.795 | 0.714 | 0.750 | 0.464 |
| first completion | primary | v1 | 4 | 0.304 | 0.500 | 0.321 | −0.179 |
| first completion | primary | v1.1 | 2 | 0.233 | 0.500 | 0.333 | −0.167 |
| first completion | secondary | v1 | 31 | 0.710 | 0.677 | 1.000 | 0.677 |
| first completion | secondary | v1.1 | 30 | 0.800 | 0.700 | 1.000 | 0.700 |
| first completion | reference: fails P | – | 29 | 0.839 | 0.724 | 1.000 | 0.724 |

- The primary label has only 4 positives with v1 (RCE_csn_snippet_120, RCE_csn_snippet_147, RCE_post_snippet_223, RCE_post_snippet_68) and 2 with v1.1 (the two post tasks). With so few positives, the AUC and the threshold metrics cannot be interpreted. The validity reviews found no true fault among the P-pass/H-fail programs, so this label measures operational disagreement only (D7).
- The secondary label is close to saturated: 29 to 31 of the 32 tasks are positive.
- The reference row uses RQ3's own label (≥ 1 scored solution fails P) on the same 32 tasks. It does not use H, so it is the same for v1 and v1.1. Its AUC is 0.795 (0.839 on first completions). Adding H to the label does not raise the AUC on these tasks; the secondary label's AUC is lower than the reference's with both H versions. The reference row was added after the analysis was pre-registered and is labelled as such.
- No task was skipped, and the number of scored solutions matched RQ3's on every task.

**Serving of the A3 vLLM runs (2026-11-28 to 12-01).** The model weights, the image, the prompts, the seeds, the sampling settings and TP = 1 (qwen36) / TP = 2 (qwen38) are the same in every run below. Only how and where the server starts differs.
- The first four qwen A3 jobs (5409143 to 5409146, kuat2) hung in vLLM's warm-up. Their processes were blocked on I/O, so I first blamed the compile caches on the shared cephfs. The re-runs set `MRE_NODE_LOCAL_COMPILE_CACHE=1` (`_common.sh`, commit 94cedf3): the Triton and vLLM compile caches, and later also the container's home (commit 1c978a4), are on the node's `/tmp`, fresh for each job. The time limit was lowered from 10 h to 3 h so the scheduler could fit the jobs into gaps. Neither change affects the outputs.
- With this, qwen36 v1 (5414591) and qwen38 v1 and v2 (5415675, 5415676) finished, 55/55 tasks each.
- qwen36 v2 failed four times: 5415677, 5416194 and 5420626 hung in CUDA graph capture (always at 27 to 30 of 51), and 5416538 (`--enforce-eager`, a fallback I tried) started but ran about 10 times slower than normal and hit its 5 h limit. **All four ran on the same H200 of kuat2 (`GPU-c83cbb3f-b11d-4fea-3cee-367393932a62`); the three successful runs used the node's other GPUs.** No other process used that GPU when our jobs started (memory 0 MiB). So the GPU itself is faulty, and it probably also explains the first four hangs, whose GPUs were not logged. The node-local caches were not the fix, but they are kept because they do no harm.
- The eager run's partial output (response cache, no finished task) was moved to `results_tier2_ext/a3/eval_v2/aborted/qwen36-35b_eager_5416538` and is not used, so that qwen36 v2 is served exactly like qwen36 v1 (CUDA graphs).
- qwen36 v2 is re-run with `MRE_EXCLUDE_GPU_UUIDS` set to that GPU: the job asks for more GPUs than it needs and serves on a healthy one with TP = 1 (`mre_pick_gpus`; the device used is written to `gpus_used.txt`).
- The first attempt with the exclusion (5423317) failed after 9 min, before the server was up, and not on the GPU: the exclusion had written the chosen GPU's UUID into `CUDA_VISIBLE_DEVICES`, while vLLM reads that variable as device numbers (`int(physical_device_id)`, `platforms/interface.py`), so the engine stopped with `ValueError: invalid literal for int() with base 10: 'GPU-35971205-...'`. The exclusion now puts the device index there, sets `CUDA_DEVICE_ORDER=PCI_BUS_ID` so CUDA numbers the devices as `nvidia-smi` does, passes both variables into the container explicitly, and checks `torch.cuda.device_count()` inside the container against TP before the weights are read, so a wrong device setting stops the job in about a minute instead of nine. None of this touches the model, the prompts or the sampling.
- `build_a3.py merge` now refuses an evaluation merge unless every configured model has a record for every cohort task, so a missing model cannot silently shrink the A3 suite.

### 10.11 A3 v1 vs v2 on the evaluation cohort (review adopted 2026-12-08; report pending)

**Primary review (section 10.6): verdicts adopted.** `analyze_a3.py sample` drew k = 30 programs per version (seed 20261126) from N_v1 = 193 programs (289 completions) and N_v2 = 146 programs (245 completions). The sheets and items are kept locally in `a3_review/{v1,v2}/`.
- *Procedure (deviation, as in 9.5 and 10.8):* an AI pass proposed every verdict with one written reason (`first_pass_reasons.md`). The researcher then checked every item against the docstring. Executable probes that use only docstring-stated behaviour were run on every program, and the failing line of every failing A3 test was recorded (`a3_review/checks/`, `true_fault_check.md`, `erroneous_check.md`). Single rater.
- *Changes:* the 6 post_312 "no filter" programs (V1-5, 12, 20, 28, V2-1, 19) went from true fault to **unclear**. The docstring ("token-based matching with relevance ranking … Returns notes sorted by relevance score") does not state that non-matching notes are dropped; the first pass wrongly said it does. Kept after the check: the csn_82 prefix programs as true fault (borderline: "the subword … that `pos` is in" is read as the whole word); csn_53 bit order and the 8 post_312 `_score` items as erroneous rejection. "Unclear" is used only where the docstring plausibly requires something the program does not do.
- *Final verdicts:* v1 19 erroneous / 7 true fault / 4 unclear; v2 16 / 12 / 2. Lower share (unclear = true fault) v1 0.633 [0.439, 0.801], v2 0.533 [0.343, 0.717]. Upper share (unclear = erroneous) v1 0.767 [0.577, 0.901], v2 0.600 [0.406, 0.773]. Clopper–Pearson 95%, computed locally from the items; the freia report must reproduce them. The intervals overlap, so no v1-vs-v2 difference is claimed (rule of 10.6).
- *Clustering:* the 60 sampled programs come from 4 tasks: post_219 31, post_312 14, csn_82 12, csn_53 3 (v1 12/12/5/1, v2 19/2/7/2).
- The 12 programs drawn in both samples got the same verdict in both, because a verdict is a property of the program.

**Post-hoc check (not pre-registered): does the failing test hit the fault?** For each true-fault and unclear program, only the fault was repaired (post_219: the documented `*_tokens` keys; post_312: a `score > 0` filter; csn_82: a minimal correct-subword version), and the failing A3 tests were run again. A failing test hits the fault in 2 of 7 true-fault programs in v1 (V1-15, V1-27) and in 0 of 12 in v2. All other true-fault programs fail only on undocumented key names (`avg_turns`, `total_execution_time`, `avg_input_tokens`, `avg_total_tokens`) or the reference's 4-tuple return, so they would also be rejected with the fault fixed. On the 6 unclear programs, the tests hit the filtering itself. Column `fault_hit_post_hoc` in `items.csv`; `analyze_a3.py` ignores it.

**Exposure through the v2 diff.** Section 10.6 lists the changed lines of the `-U0` diff as remaining exposure. In practice, the removed lines are reference code, and the names on them (dict keys, return tuples) reach the v2 model. Admission still requires a pass on the reference. Together these explain why v2 tests on post_219 still assert reference key names.

**Correction of the record (sampling temperature).** Sections 10.4 and 10.6 say that each model samples with its own profile. The code has always used temperature 0.6 for every model and every version (`build_a3.py` `complete_detailed(..., temperature=0.6)`, also written to the run manifest). v1 and v2 are therefore sampled identically, so the comparison is unaffected. The thesis states temperature 0.6.

**Secondary (b) test validity: verdicts adopted (2026-12-08).** 30 targets on 20 tasks (seed 20261127); 81 v1 and 62 v2 tests. Same procedure: AI first pass, then the researcher's check (`a3_review/validity_check.md`). Two screens supported it:
- *Execution screen:* every test run on every distinct baseline program of its task (local, ungated `full_v4/combined`; failures re-run alone). Rejections of P-passing programs were inspected; on tasks without P-passing programs, programs were grouped by the set of tests they fail.
- *Static screen:* keys and attributes absent from the skeleton.

All 143 tests pass on the reference. 10 changed from valid to over-specified:
- post_312 filter tests T1-77, T2-138, T2-139. They reject exactly the 28 no-filter P-passing programs, including all 6 primary-review *unclear* programs, so they are changed for consistency with that verdict.
- post_155 T1-60, T1-61: no trailing space when nothing follows the colon; 86/144 programs add it.
- post_155 T1-21, T1-22, T2-96, T2-97, T2-98: "Whether to add space after colon" read as normalising/removing; about 14 programs read it as add-only.

Kept valid after a closer look:
- post_153 empty context (T1-29/30/31, T2-105). The 34 programs that fail them contradict "which means they're in different branches of some conditional block", most clearly for the nested case `(0,)` vs `(0, 1)`.
- FenwickMin (no program contradicts the infinity start).
- csn_160 SBV, which rests on the format named by the class; 116/150 programs use SRT `-->`.
- csn_162 T1-49.

**Final:** v1 53 valid / 28 over-specified, valid share 0.654 [0.540, 0.757]; v2 45 / 17, 0.726 [0.598, 0.831]; 0 invalid. The intervals overlap.

**Report (`analyze_a3.py report`, freia, 2026-12-09).** The adopted `items.csv` files were copied to `results_tier2_ext/a3/eval_v{1,2}/review/` and `results_tier2_ext/a3/validity/`. The report reproduces every primary and validity number above exactly, including the estimated erroneous programs: v1 122.2 [84.6, 154.5] lower and 148.0 [111.4, 173.8] upper; v2 77.9 [50.1, 104.6] and 87.6 [59.3, 112.9]. Sampled completions: v1 30, v2 33.
- *Generation, per model (gemma / qwen36 / qwen38):*

  | | v1 | v2 |
  |---|---|---|
  | targets admitted (of 77) | 65 / 71 / 77 | 44 / 52 / 64 |
  | admitted tests | 213 | 160 |
  | coverage | 1.0 | 0.844 (65/77) |
  | attempts | 358 | 437 |

  Failed checks, v1 vs v2:
  - reference_fails 28 vs 104;
  - fault_not_detected 18 vs 57;
  - no_doc_quote 82 vs 77;
  - non_api 15 vs 16;
  - syntax 1 vs 21;
  - forbidden_import 1 vs 2.

  Tokens: v1 1,676,793, v2 2,931,194. The reported `seconds` are summed over concurrently running targets, so they are not wall time and are not used.
- *Secondary (a): held-out detection* (201 primary groups, cohort):

  | | groups detected |
  |---|---|
  | P | 135 |
  | P + A2 | 150 |
  | P + A2 + A3 v1 | 177 |
  | P + A2 + A3 v2 | 176 |

  Beyond P + A2: v1 27 groups on 12 tasks, v2 26 on 12; 24 groups are shared. Only in v1: csn_162 08a1, 243c and csn_82 1c9a. Only in v2: csn_53 5138 and post_227 b008.
- *Caveat on (a), stated before any further check:* 15 of v1's 27 gain groups (v2: 13 of 26) are on csn_82 (8 / 7), csn_53 (3 / 4) and csn_162 (4 / 2). The program and validity reviews found that the A3 tests on these tasks rely on details the docstring leaves open: the reference's 4-tuple, bit order, and the WebVTT comment format. A test that fixes such a detail also "detects" a fault that changes only that detail. Detection counts therefore do not show that the detected change breaks the docstring. post_227 (1–2 groups) is also one of the generator-bug tasks (9.9).
- *Post-hoc check (not pre-registered):* `scripts/a3_detection_sheet.py` (read-only). It writes `results_tier2_ext/a3/detection_review/{sheet.md, items.csv}`: for every gain group of either version, the skeleton, the fault diff and the detecting A3 tests. Each group is then judged *documented* (a detecting test fails because a docstring-stated property breaks) / *undocumented* / *unclear*. The thesis reports (a) with this caveat, and the documented count once the verdicts are in.
- *pass@1, original prompts (P → P+A2 → P+A2+A3 v1 / v2):*

  | model | P | P+A2 | +A3 v1 | +A3 v2 |
  |---|---|---|---|---|
  | gemma | 0.275 | 0.200 | 0.156 | 0.169 |
  | qwen36 | 0.356 | 0.262 | 0.222 | 0.231 |
  | qwen38 | 0.287 | 0.182 | 0.160 | 0.164 |

  qwen36 is first under every arm. gemma and qwen38 swap places, with gaps of 0.004–0.018. Leave-own-model-out changes only qwen36 v1 (0.222 → 0.229). The private-rename control flagged no A3 test.
- *Environment tags:* csn_220 (datetime) and post_295 (random). The single absolute-path literal (post_155 `"a:\tbc"`) is a false positive of the pattern (colon + tab).

**Detection review (post hoc, 2026-12-09).** `a3_detection_sheet.py` was run on freia, and `results_tier2_ext/a3/detection_review/` was copied locally. It covers 29 groups: the union of the v1 and v2 gains. Procedure as before: an AI first pass (`first_pass_reasons.md`), checked by the researcher (single rater).
- *Verdicts:* the 4 borderline *documented* groups were adopted:
  - D-6, csn_162: the first comment line is lost;
  - D-21, post_132: the export ignores `horizontal_offset`;
  - D-24, post_227: `get_preview(max_length=50)` returns 100 characters;
  - D-26, post_249: `to_dict` key `contents` breaks the `from_dict`/`to_dict` round trip (the post_64 reading of 10.4).

  post_42 (D-28, D-29: a blank line before the first section) is *unclear*.
- **Final:** v1 22 documented / 3 undocumented / 2 unclear of 27; v2 20 / 4 / 2 of 26.
  - The documented groups lie on 10 tasks; csn_82 contributes 7 (v1) and 6 (v2).
  - Counting documented gains only, P + A2 + A3 detects 172 (v1) and 170 (v2) of 201, against 150 for P + A2.
  - Undocumented: D-7 (one-line WebVTT form), D-18 (fourth tuple element), D-27 (separator length 59 vs 60), and in v2 only D-25 (49 vs 50 preview characters).
- *The caveat above mostly did not hold:*
  - All 4 csn_53 faults produce bits that match neither order.
  - 7 of 8 csn_82 faults change the subword itself.
  - 3 of 4 csn_162 faults break "list of lines" or lose comment content.
- *Reading:* a mutant keeps the reference's names, shapes and formats, so a test that pins them misfires rarely on mutants and often on model completions. A3's documented detection on seeded faults is high, while 53–77% of its rejections of real P∧A2-passing programs are erroneous. Both are reported together.
- post_227 (D-24) is a generator-bug task (9.9). The D-24 tests use the default `max_length`, so the switched-off parameter is not involved.

### 10.12 Post-hoc robustness plan and scope decisions (written 2026-12-09, before any of these analyses is run)

Everything in this section is post hoc. Primary numbers never change. Each result is reported whether it helps the thesis or not, next to the primary number it qualifies.

**A conclusion "changes"** if any of these happens:
- an interval that excluded 0 now includes it, or the reverse;
- a model order flips;
- a headline count changes by more than 20%;
- a share crosses 0.5 where the text says "more than half".

**R1. Generator-bug sensitivity (9.9).**
- *Affected unit:* the task. Of the four tasks whose contracts changed, post_227 and post_295 are in the 55-task cohort; post_112 is audit-reserved and csn_54 is a development task.
- 9.10 (pool dependence) does not change any confirmatory number, because each run uses one pool. So there is one exclusion set, not one per bug.
- *Analysis:* the cohort is reduced to 53 tasks. Recomputed with the unchanged code (`analyze_stage5.analyse`, `eval_heldout.aggregate`, `analyze_a3` helpers):
  - Stage 5 under H v1 and H v1.1 (P-pass/H-fail, pass@1 drop, order);
  - RQ4c primary (H-only groups and the task-rate interval);
  - A3 (N_v, detection beyond P + A2).
- Script: `scripts/robustness_checks.py` (read-only; writes `results_tier2_ext/robustness/`).

**R2. A3 population composition (replaces a census).**
- The pre-registered sample is a simple random sample of N_v, so its estimate is unbiased for N_v. The 60 sampled programs come from 4 tasks, which suggests that N_v itself is concentrated on a few tasks.
- *Analysis:* N_v programs and completions per task (R1 script). The sampled shares then describe that population as it is.
- A rule-based census of all 339 programs is not done. The reviews showed that most verdicts need reading the docstring, so rules would leave most cases to hand judgement.

**R3. Leave-one-task-out on A3 documented detection.** The documented gain without its largest task (csn_82), with the number of tasks. Computed from `a3_review/detection/items.csv`.

**R4. Verdict sensitivity.** Every adopted borderline call is recomputed under the stricter reading:
- detection: D-6, 21, 24, 26 not documented;
- primary: the csn_82 prefix programs as unclear (post_312 is already covered by the lower/upper share);
- validity: the 10 changed tests at their first-pass verdict, as the lenient bound.

**R5. Metrics with explicit denominators, and the 2×2 on the validity sample.**

| metric | numerator / denominator |
|---|---|
| false rejection | estimated erroneous rejections / all programs passing P and A2 |
| detection | documented held-out groups beyond P + A2 / 201 primary groups |
| attribution | true-fault rejections whose failing test hits the fault / true-fault rejections |
| validity | valid / reviewed tests |

- *2×2, one table per version:* for each of the 143 reviewed tests, its validity verdict against whether it detects at least one documented held-out group (`detection/items.csv`). The number of P∧A2-passing programs it rejects is listed next to it.
- This is the per-test evidence for the mechanism in 10.11 (pinned details cost little on mutants and much on completions). In R1 script.

**R6. Blind self re-check (replaces the missing second rater).**
- *Draw:* 20 items, seed 20261209, stratified: 8 primary programs from the 48 distinct ones, 6 validity tests, 6 detection groups.
- *Procedure:* re-judged by the researcher no earlier than 2026-12-16, without opening the earlier verdicts. `a3_review/recheck/`; the key is kept separate.
- *Reported:* percent agreement and Cohen's κ, as intra-rater consistency. It is not inter-rater reliability. The AI first pass is not treated as a rater; its change rate (6/60, 10/143, 0/29) is reported for transparency only.
- If κ < 0.6, the reviews are reported as low-consistency single-rater judgements.

**Scope decisions (2026-12-09).**
- *A3 v3 (differential admission, no reference identifiers in the prompt): future work, not run.* It would be tuned on evaluation outcomes, it would need its own pre-registration and development pilot, and it would not change the conclusion. The documented-only detection (172 / 170 of 201, against 150 for P + A2) is the most any filter on the existing A3 tests could keep. It is presented only as that upper bound; a filter may keep less, because some documented detections come from over-specified tests.
- *RQ5 (repair vs resampling): not run.* Stage 5 and its reviews give P∧H ≈ P on the completions, so grading RQ5 with H would add almost nothing beyond P. RQ5 was first in the cut order (rev. 9.3). *Wording for the thesis (revised 2026-12-12):* the proposed RQ5 extension was not pursued because the available H results did not provide a sufficiently promising basis for a meaningful confirmatory experiment. This is a judgement about H as the grading and feedback source, not about the research question: whether repair beats resampling stays open.
- *Stage 3 (location-based LLM mutation, E03): not run; a deviation from the plan (recorded 2026-12-12).*
  - *Planned (rev. 8/9):* LLMorpheus-style mutants at masked expression sites (3 seeded sites per task, stratified by category), validated like every population (Stage 0 pool, E13 witnesses, kill matrix). Two uses: a controlled RQ1 comparison of operator, whole-source LLM and site LLM mutants at group level, and a second held-out fault population for the hidden-suite comparison.
  - *Why not run:* optional since rev. 9.3 and second in the cut order. The time went to Stage 4/5 and to the validity checks those results needed (audit, H v1.1, the A3 reviews, the robustness checks).
  - *What it affects:* (a) RQ1 compares whole-source LLM mutants with operators only, so it cannot separate where a model edits from how it edits. The Stage 1 audit found the whole-source edits already local (97.9% single-method, median 2 changed lines), but the sites are not matched. (b) Held-out detection (RQ4c, A3) rests on the held-out half of the discovery faults only. No result is claimed about location-based mutation, and no reported number depends on Stage 3.

**Results (2026-12-09).** `robustness_checks.py` ran on freia; R3 and R4 were computed locally. **By the criteria above, no conclusion changes.**
- *R1, generator bug (53 tasks).*
  - Stage 5: post_227 and post_295 have no P-passing completion. P-pass/H-fail stays at 778 (H v1) and 62 (H v1.1), the orders are unchanged, and the pass@1 drops change by at most 0.004 (e.g. qwen38 under H v1: 0.109 [0.034, 0.200] instead of 0.105).
  - RQ4c: H-only stays at 15 (v1) and 10 (v1.1), now of 193 groups on 49 tasks; the task-rate intervals stay above 0: 0.077 [0.036, 0.127] and 0.048 [0.017, 0.090].
  - A3: N_v is unchanged (193 / 146); no rejected program lies on these tasks. The gain is v1 26 (21 documented, 11 tasks), v2 24 (19 documented).
- *R2, A3 population.* All rejected programs lie on 5 tasks:

  | task | v1 | v2 |
  |---|---|---|
  | post_312 | 78 | 28 |
  | post_219 | 58 | 61 |
  | csn_82 | 47 | 47 |
  | csn_53 | 9 | 9 |
  | csn_142 | 1 | 1 |

  The top 3 tasks hold 95% (v1) and 93% (v2). The 4-task sample reflects the population, not the draw.
- *R3, without csn_82:* documented gain 15 (v1) / 14 (v2) on 9 tasks.
- *R4, strict readings:*
  - detection documented: 18 / 17;
  - primary upper share 0.833 [0.653, 0.944] / 0.667 [0.472, 0.827]; lower unchanged at 0.633 / 0.533;
  - validity, lenient bound: 0.716 / 0.806.
- *R5, denominators.* Programs passing P and A2: 531 (1,596 completions).
  - A3 rejects 193 (0.363) in v1 and 146 (0.275) in v2.
  - Estimated erroneous / 531: v1 0.230 [0.159, 0.291] to 0.279 [0.210, 0.327]; v2 0.147 [0.094, 0.197] to 0.165 [0.112, 0.213].
- *R5, 2×2 (143 reviewed tests):*

  | | v1 valid | v1 over-spec. | v2 valid | v2 over-spec. |
  |---|---|---|---|---|
  | tests | 53 | 28 | 45 | 17 |
  | detect a held-out group | 43 | 25 | 45 | 14 |
  | reject a P∧A2-passing program | 0 | 4 | 0 | 3 |

  Every reviewed test that rejects a P∧A2-passing program is over-specified. Over-specified tests detect held-out faults about as often as valid ones. This is the per-test evidence for the mechanism in 10.11.
- *R6, blind re-check (2026-12-10; deviation from the plan).* R6 planned a self re-check no earlier than 2026-12-16. On 2026-12-10 the researcher instead gave the sealed sheet (`a3_review/recheck/sheet.md`, 20 items, seed 20261209) to **a second person who had not taken part in the reviews**. They saw no earlier verdict. This is **inter-rater** agreement, which is stronger than the planned intra-rater check, and the one-week delay (a memory argument) no longer applies. The key was not opened before the answers were in; it was opened by `self_recheck.py score`.
  - *Result:* agreement **19/20 = 95%** (exact 95% interval 75.1%–99.9%); Cohen's κ **0.93**, pooled over the three label sets (so only indicative; the marginals are skewed). By stratum: primary programs 8/8, detection groups 6/6, validity tests 5/6.
  - *The disagreement:* R-4 = T1-15 (csn_220 `RateLimitsInfo`). The test calls `from_dict({'remaining': 5, 'limit': 10, 'interval': 1.0})` (keys the skeleton does not name) and asserts `isinstance(str(info), str)`. The researcher's verdict was *valid* (the assertion follows from "Get rate limit information as text"), the second person's *over-specified* (the input assumes a schema). The execution screen: 1 of 114 programs fails it, none that passes P. T1-16 has the same pattern. A static screen of dict-literal keys finds only these two among the valid-rated tests.
  - *Not changed:* the adopted verdicts stay (primary numbers do not change). Sensitivity: with T1-15 and T1-16 over-specified, the v1 valid share is 51/81 = 0.630 [0.515, 0.734] instead of 0.654 [0.540, 0.757]. v2 is unaffected. No conclusion changes.
  - *Limits:* 20 items (9% of the 232 verdicts), mostly clear cases. Two borderline calls were in the sample (V1-6, the csn_82 prefix, and D-21); both agreed. The verdicts of the other 212 items were not re-judged. All three reviews stay single-decider reviews with a second-person check on a sample.

### 10.13 Cross-model compatibility filter on the existing A3 tests (post hoc; written 2026-12-11, before any number is computed)

**Why.** A proposal (2026-12-10) asked for one more attempt at a better hidden suite ("H v2"): tests tied to the docstring, more edge cases, and admission only after a test passes on several other implementations. The first two are already in A3 (the `# doc:` quote check, and v2 without the reference in the prompt), and the reviewed erroneous rejections come from undocumented names, shapes and formats, not from missing edge cases. The third is new, and it is the "differential admission" named as future work in 10.12. It is tested here once, on the existing A3 tests and outputs. Nothing is regenerated, nothing is frozen, and RQ5 stays not run (10.12).

**Assumption, stated as such.** A program that passes P and A2 is treated as acceptable for filtering. This is not proof that it is correct. The primary review found real faults among such programs (true fault: v1 7, v2 12 of 30, 10.11). The filter can therefore drop a useful test, so a dropped test is never called invalid. The analysis measures **cross-model compatibility**, not validity.

**This does not contradict 10.12.** The two findings are about different units and samples:
- R5: among the 143 reviewed *tests*, no test judged valid rejected a program passing P and A2.
- Primary review: some rejected *programs* contain a real fault. They were rejected mostly by over-specified tests: the failing test hit the fault in 2 of 7 (v1) and 0 of 12 (v2) true-fault programs (10.11).

**Rule F.** A3 test t is dropped if it fails on at least one program in the pool. There is no sensitivity variant. Two separate outcome rules:
- *for filtering:* any outcome other than `ordinary_pass` is a failure, a persisting timeout included (as in the grading of completions);
- *for detection:* only an outcome that is neither `ordinary_pass` nor `timeout` detects a fault (10.5).

**Pools.** The pool programs are the programs passing P and A2 (the R5 denominator: 531 programs, 1,596 completions). Two pools are used:
- *Full pool:* all 531. It is used only for the cross-tab with the validity verdicts. Check: under rule F, no program passing P and A2 is still rejected.
- *Leave-one-model-out, for each model m:* only programs with at least one completion from another model. The pool is built at completion level: m's completions never enter it through a shared program. When another model wrote the same program, m's copy is protected through that model. This is reported.

**Guards. The script stops if any of these fails:**
- *Disjoint sets:* no pool program has the same (task, group_id) as one of the 201 primary held-out fault groups. Completion groups and fault groups use the same id (`fault_groups.group_id`).
- *Baseline reproduced:* with nothing dropped, the script reproduces 10.11/10.12:
  - admitted tests 213 / 160;
  - N_v 193 / 146;
  - P + A2 150, P + A2 + A3 177 / 176;
  - documented gain 22 / 20;
  - 531 programs / 1,596 completions.

**Reported per version and per model m (fixed denominators, identical before and after the filter):**

| quantity | denominator |
|---|---|
| A3 tests removed | all A3 tests of the version |
| m's completions passing P and A2 that A3 rejects, original vs filtered | all of m's completions passing P and A2 |
| held-out groups detected beyond P + A2, original vs filtered | the same 201 primary groups |
| documented gain groups still detected | the same documented groups (22 / 20) |
| reviewed programs with a completion of m, still rejected or not, by adopted verdict | those reviewed programs |

**Also reported, as raw counts:**
- the same per task, for every task where a count is not zero;
- per version, the full pool: dropped vs kept × adopted validity verdict (143 reviewed tests);
- per pool:
  - tests dropped only because of reviewed true-fault programs. Most pool programs are unreviewed, so this is a lower count;
  - tests dropped only because of a timeout;
- per model m: its originally rejected completions whose program another model also wrote.

**Reading.** Descriptive and post hoc. Reported whatever it shows, with no thresholds. The primary numbers of H v1, H v1.1 and A3 do not change, and the filter is never applied to them. Script: `scripts/a3_differential_admission.py` (read-only; writes `results_tier2_ext/robustness/differential_admission.json`). Deadline: run by 2026-12-12; otherwise it is recorded here as not run.

**Results (freia, 2026-12-11; `results_tier2_ext/robustness/differential_admission.json`, copied locally and checked against the printed brief).** The deadline of 2026-12-12 was met.

*Guards.* All passed: baseline reproduced (213 / 160 tests, N_v 193 / 146, P + A2 150, +A3 177 / 176, documented 22 / 20, 531 programs / 1,596 completions); no pool program is a held-out fault group; the full pool leaves no program rejected; 0 non-A3 test names in the grading. `robustness.json` (10.12) was checked again at the same time and reproduces every recorded number (Stage 5 778 / 62; RQ4c 15 / 10 of 193 groups; A3 gain 26 / 24; rejected programs by task; the 2×2).

*Per model (leave-one-model-out; denominators fixed: 510 / 635 / 451 completions passing P and A2, 201 groups).* Each fold is judged by its own filtered suite, so the detection columns are not pooled.

| | tests removed (of 213 / 160) | rejected completions, before → after | documented gain groups, before → after | all gain groups |
|---|---|---|---|---|
| v1 gemma4-31b-it | 24 | 106 → 0 | 22 → 11 | 27 → 15 |
| v1 qwen36-35b | 23 | 128 → 28 | 22 → 11 | 27 → 15 |
| v1 qwen38-27b | 21 | 55 → 1 | 22 → 13 | 27 → 17 |
| v2 gemma4-31b-it | 12 | 87 → 0 | 20 → 11 | 26 → 16 |
| v2 qwen36-35b | 10 | 108 → 28 | 20 → 11 | 26 → 16 |
| v2 qwen38-27b | 11 | 50 → 1 | 20 → 11 | 26 → 16 |

The rejected completions add up to the unfiltered totals (v1 289, v2 245), so the folds partition them. After the filter: v1 29 and v2 29 of 1,596. Documented detection with P + A2 + filtered A3: 161–163 (v1) and 161 (v2) of 201, against 150 for P + A2 and 172 / 170 before filtering. All gain groups: 165–167 (v1), 166 (v2).

*Per task, completions rejected before → after (v1; v2 in brackets where different).*
- csn_53: gemma 41 → 0, qwen36 18 → 0, qwen38 14 → 0.
- csn_82: qwen36 38 → 0, qwen38 33 → 0 (gemma none).
- post_219: 27 → 0, 32 → 0, 2 → 0 (v2: 46, 24, 2).
- post_312: gemma 38 → 0, qwen36 40 → 28, qwen38 5 → 0 (v2: gemma 0; qwen36 28 → 28; qwen38 0).
- csn_142: qwen38 1 → 1 (v1 and v2).

Documented gain lost, per task: csn_82 all of it (7 in v1, 6 in v2, in every fold); csn_53 2 (v1) or 3 (v2) in every fold; csn_142 2 in v1 in the gemma and qwen36 folds only (v2: none); no other task loses any (csn_125, csn_162, post_132, post_165, post_219, post_227, post_249 unchanged). post_41 and post_42 have no documented gain, and their undocumented gain is unchanged. The filter costs detection on the two tasks that were most criticised in the reviews, and costs none on post_219 and post_312, where it still removes the wrong rejections.

*Reviewed programs (30 per version, by the adopted verdict).*
- v1: all 19 erroneous and all 7 true-fault programs are no longer rejected; the 4 unclear programs are still rejected (all qwen36).
- v2: all 16 erroneous and all 12 true-fault programs are no longer rejected; the 2 unclear are still rejected (qwen36).
- So the filter does not separate the two cases (limitation 1 above). In 10.11 the failing test hit the fault in only 2 of 7 (v1) and 0 of 12 (v2) true-fault programs, so most of what is lost here was a rejection for another reason.
- The 4 + 2 programs still rejected are the post_312 programs without the filtering step (10.11: V1-5, 12, 20, 28, V2-1, 19). The 28 still rejected on post_312 (qwen36) match the 28 no-filter programs of the validity screen in number. Not checked program by program.

*Protected through shared programs (v1 and v2 identical).* gemma 1 program (32 completions), qwen36 2 (19), qwen38 2 (13). These cannot be rejected after filtering, because another model wrote the same program. Without them, the rejections fall: v1 74 → 0, 109 → 28, 42 → 1; v2 55 → 0, 89 → 28, 37 → 1.

*Full pool (all 531 programs) and the validity verdicts.* v1 drops 24 tests: 4 over-specified, 0 valid among the 81 reviewed; the other 20 dropped tests were not reviewed. v2 drops 12: 3 over-specified, 0 valid among the 62 reviewed; 9 not reviewed. This is the R5 2×2 (4 and 3 over-specified tests that reject a program passing P and A2) again, by construction, so it is a consistency check and no new evidence. Rule F catches only 4 of 28 (v1) and 3 of 17 (v2) reviewed over-specified tests, because the others are not tripped by any pool program. No test was dropped only because of a timeout; no test was dropped only because of reviewed true-fault programs (a lower count, since most pool programs are unreviewed).

**Reading (descriptive, post hoc; no thresholds).**
- *Reliability:* a filter built from the other models' programs removes almost every rejection of programs passing P and A2 (289 → 29 and 245 → 29 of 1,596). All 28 + 1 remaining rejections are on tasks where only one model wrote such programs.
- *Effectiveness:* documented detection beyond P + A2 roughly halves, and the loss sits on csn_82, csn_53 and, in v1, csn_142.
- *Answer to the H-v2 proposal (C):* differential admission works for the problem it targets and has a price of about half of the documented gain. It is not a free improvement, and nothing new is generated. It is one run on the same cohort and the same completions as the reviews, with the rule fixed beforehand. It shows what a filter of this kind does here, not that it generalises.
- The upper limit of 172 / 170 in the Discussion is replaced by the measured 161–163 / 161. H v1, H v1.1 and the A3 primary numbers do not change. No H v2 is built, and RQ5 stays not run.

**Post-hoc sensitivity after review: strict pool (written 2026-12-12, before it is run).** A review pointed out that, in the leave-one-model-out pool, a program that the evaluated model m also wrote enters m's pool through the other model's copy. The evaluated program then sits in its own pool under another label and cannot be rejected. This was disclosed above (protected programs: gemma 1 / 32 completions, qwen36 2 / 19, qwen38 2 / 13), but those programs stayed in the pool.
- *Check:* `a3_differential_admission.py --strict-pool` builds m's pool only from programs that m did not write. Everything else is unchanged: rule F, the two outcome rules, the guards, the denominators. It writes `differential_admission_strict.json`; the pre-registered file is not touched.
- *Reported:* the per-model table above, side by side with the pre-registered numbers.
- *Reading:* the filter results are treated as provisional until this check is in. A conclusion "changes" by the criteria of 10.12: in particular, if the reduction of rejected completions or the size of the detection loss (documented gain 22 → 11–13, 20 → 11) changes by more than 20%.
- *Unchanged limitation:* 20 (v1) and 9 (v2) dropped tests were never reviewed, so it is not known whether they are over-specified.

*Strict-pool result (freia, 2026-12-12; `differential_admission_strict.json`).* The guards passed again: baseline reproduced, pool and fault groups disjoint, full pool rejects nothing.
- *Pools:* the strict pools are smaller (gemma 407, qwen36 290, qwen38 333 programs, against 418 / 314 / 354), and no program is protected through a shared copy any more (0 / 0 / 0).
- *Counts:* every other count is **identical** to the pre-registered run, in both versions:
  - tests removed: v1 24 / 23 / 21, v2 12 / 10 / 11;
  - rejected completions: v1 106 → 0, 128 → 28, 55 → 1; v2 87 → 0, 108 → 28, 50 → 1;
  - documented gain: v1 22 → 11 / 11 / 13, v2 20 → 11;
  - reviewed programs by verdict;
  - the "only timeout" and "only reviewed true fault" counts, both empty.
- *Why the counts do not move:* every test that rejected a shared program also fails on at least one program written only by another model, so it is dropped either way.
- **No conclusion changes.** The filter results above are no longer provisional. The 20 (v1) and 9 (v2) dropped tests that were never reviewed stay a stated limitation.

### 10.14 Final baseline check: Tier 1 unchanged (freia, 2026-12-12)

`verify_tier1_unchanged.py` (default tasks 0, 2, 10, 32, 38; stored results in `results/`) re-scored 2,550 stored Tier 1 completions through the current benchmark adapter. **2,543 / 2,550 agree.** The 7 differences are all on task 32 and all qwen3-next-80b-a3b-instruct completions (original, control_resample, formal, reorder ×2, terse, llm_reorder_02). For each of them the legacy code path also disagrees with the stored verdict, so the script classifies them as environment flakiness, not as adapter changes. **Adapter changes: 0.** Tier 1 results are unchanged by the extension code.

*Follow-up on the 7 cases (local, 2026-12-12).* They are platform differences, not run-to-run flakiness.
- *Locally reproduced:* `verify_tier1_unchanged.py --tasks 32 --results results_tier1` on the local Windows machine reproduced all 330 stored verdicts of task 32, including the 7, in two separate runs (330/330, 0 differences). The stored verdicts of `results_tier1` are the ones freia compared against.
- *Both the code and the test are deterministic:* the 7 completions are Newton–Raphson root finders with a fixed 100 iterations and no randomness or clock, and the HumanEval/32 test draws its 100 polynomials from `random.Random(42)`.
- *Not near-threshold values:* locally, the 4 completions stored as failing end far from a root on one polynomial (worst |poly(x)| = 128), and the 3 stored as passing stay well inside the tolerance of 1e-4 (worst 1.85e-05, 1.85e-05, 1.22e-09). The verdicts therefore flip on freia because the iteration path differs, not because of rounding at the threshold.
- *Most likely cause (not proven):* Python's `math.pow` calls the platform C library, whose results need not be bit-identical between Windows and Linux. A Newton iteration that does not converge within its 100 steps can amplify such last-bit differences into a different end point. This is consistent with the flips going both ways (4 False → True, 3 True → False) and with all 7 being on the one numerically iterative task of the five checked.
- *Consequence:* on the platform that produced them, the stored Tier 1 verdicts reproduce exactly. On another platform, 7 of the 2,550 checked completions (0.3%, all on HumanEval/32) get the opposite verdict. Stored results are not changed. This is reported as a reproducibility limitation.

### 10.15 The unreviewed dropped tests, and one filter that checks names against the docstring (post hoc; written 2026-12-12, before any of it is run)

**Why.** A review of 10.13 (2026-12-12) made two points:
- Rule F judges a test by whether the other models' programs pass it. Over-specification is about what the docstring promises, and rule F cannot see that.
- 20 (v1) and 9 (v2) of the tests that rule F drops were never reviewed. So it is not known whether rule F dropped a valid test because a faulty program sat in the pool.

Two analyses follow, in this order (Part A, then Part B). Both are post hoc and use the same cohort and completions as the reviews. Nothing is generated. H v1, H v1.1, the A3 primary numbers and the rule F numbers of 10.13 do not change, and RQ5 stays not run.

**Part A: review of the dropped tests that were never reviewed.**
- *Units:* the A3 tests that rule F drops with the full pool (24 in v1, 12 in v2; 10.13) and that are not among the 143 reviewed tests of 10.11. That is 20 tests in v1 and 9 in v2. The script stops if the counts differ.
- *Sheet:* `scripts/a3_dropped_sheet.py` (read-only; freia) writes `a3_review/dropped/{sheet.md, items.csv}`. For each test it shows the skeleton, the test, and the pool programs that fail it: how many, which models wrote them, and the outcome. The code of at most three of these programs is shown, the ones with the most completions first. Held-out detection is **not** shown, so a verdict cannot lean on whether the test catches faults.
- *Procedure:* as in 10.11 (b). An AI first pass proposes each verdict with one written reason (`first_pass_reasons.md`). The researcher then checks every item against the docstring. Probes that use only behaviour stated in the docstring, and the failing line of each test on the programs shown, are recorded in `a3_review/checks/`. The static screen of 10.11 is **not** used here, so these verdicts do not depend on Part B. The labels are the same as before: valid / over-specified / invalid.
- *Reported:* the counts per version and per task. They are reported apart from the 143 and never pooled with them, because the 143 are a random sample and these tests were selected by rule F. For every documented gain group that rule F loses (10.13), the dropped tests that detect it are listed with their verdicts.
- *Reading:* no test was dropped only because of a timeout (10.13). So a dropped test judged valid fails on a pool program that breaks the docstring: rule F removed a correct test because a faulty program was in the pool. A dropped test judged over-specified was removed for the reason rule F targets. In neither case do the documented counts change. "Documented" was judged per fault group (10.11), and an over-specified test can still detect a documented fault (R5, 10.12).

**Part B: rule S, a filter that checks names against the docstring.** It is run only after every Part A verdict is adopted, and the script refuses to run before that.
- *Rule S:* an A3 test is dropped if it reads a dictionary key or an attribute whose name does not occur as a whole word in the task skeleton. The skeleton is the class with its signatures and docstrings, as the models saw it. A key is a string constant in `x['k']` or `x.get('k')`. An attribute is `x.name`, except on `module_0`, `pytest` and `math`. Two kinds of names are ignored: names of classes the test defines itself, and a fixed list of 17 common method names (append, items, values, keys, get, count, startswith, split, strip, lower, upper, join, raises, approx, inf, isclose, splitlines).
- This is the static screen of 10.11 (`a3_review/checks/validity_static.py`) with one change: the skeleton is read from the task instead of being parsed back out of the review sheet. Parsing the sheet cut the post_194 skeleton at a code fence inside its docstring, which caused the `next` hits recorded in 10.11. Nothing else changes, and the list of ignored names is not extended.
- *One rule, no variants:* no threshold, no rule for tuple length or formats, and no combination with rule F.
- *Applied to:* every A3 test of the version (213 / 160). Rule S uses no pool, so one filtered suite judges all three models.
- *Reported, as in 10.13 and with the same denominators:*
  - tests removed;
  - per model, the completions passing P and A2 that A3 rejects, before → after;
  - held-out groups detected beyond P + A2, and documented gain groups, before → after;
  - the same per task;
  - one table with three rows: no filter, rule F (10.13), rule S;
  - how many tests rule S and rule F (full pool) both drop.
- *Agreement with the review labels.* It is reported but not used to score the rule:
  - flagged or not × verdict for the 143 tests. These are not independent: the static screen was one of the screens behind these verdicts, and its flags on them are already known (10 of the 45 over-specified tests; among the valid ones T2-100, T2-131 and the post_194 parsing artefact);
  - the same, separately, for the 29 tests of Part A. These were judged without the screen, but they were selected by rule F.
- *Guards (the script stops if any fails):*
  - the baseline of 10.13 is reproduced;
  - on the 143 reviewed tests, rule S flags the tests listed in `validity_static_out.txt` and no others, except that it may flag fewer where the skeleton contains a code fence;
  - every Part A verdict is filled in.
- *Expected, written down before the run:*
  - Rule S should remove the rejections on post_219, whose tests read undocumented keys, and part of those on post_312 in v1 (`_score`).
  - It cannot see the reference's 4-tuple (csn_82), the bit order (csn_53) or the filtering on post_312, so those rejections should stay.
  - Over-specified tests detect held-out faults about as often as valid ones (R5), and rule S drops a flagged test whether or not it rejects any program. So it may lose detection on tasks where rule F lost none.
- *Not blind:* the rule was designed from these reviews, and its result on the 143 labelled tests is known. Pre-registering one rule rules out choosing among variants. It does not remove this same-cohort bias.
- *Reading:* post hoc and descriptive, with no thresholds, and reported whatever it shows. It shows what a name check against the docstring does on this cohort, not that it holds elsewhere.
- Script: `scripts/a3_spec_filter.py` (read-only; writes `results_tier2_ext/robustness/spec_filter.json`). If Part B is not run, it is recorded here as not run.

**Five-run rerun audit: not done.** From `differential_admission.json` (per fold, `per_task.tests_removed`, checked 2026-12-12), every test that rule F drops lies on csn_53, csn_82, csn_142, post_219 or post_312. None lies on the two tasks with environment tags (csn_220, post_295; 10.11), and no test was dropped only because of a timeout (10.13). The grading already re-runs every timeout alone (10.5), and the validity execution screen re-ran every failure alone (10.11). A rerun audit would change no reported number. So rule F acts on over-specification, not on flaky tests.

### 10.16 Explicit P verdicts for every fault group in the RQ1 robustness result (post hoc; written 2026-12-18, before it is run)

**Why.** Found on 2026-12-17 while checking an external review of the rev. 2 extension plan.
- `analyze_rq1_witness.analyse` takes a group's kill verdict from the stored RQ1 kill matrix and skips a group that has none.
- The RQ1 kill matrix only ran the mutants that the historical filter called non-equivalent (`compute_kill_matrix_generic`). A group that the historical filter called equivalent therefore has no kill verdict, even when a witness confirmed it.
- So these confirmed groups drop out of the primary, full-trace and bound rows of §10. The confirmed populations still depend on the historical filter, which is what they were meant to remove. §10 reports 119 historically "equivalent" groups with a primary witness; these are the expected cases. The run reports the exact count.
- These groups passed the Stage 0 suite veto, so P did not fail them in that run (a timeout is not a veto). If most of them survive, both kill rates fall. How the gap moves depends on how they split between operator and LLM groups, which is only known from the freia files.

**Source of the verdicts (nothing new is run).**
- The coupling run `results_tier2_ext/coupling/full_v2` (§9) ran P on the representative of every frozen fault group of all 375 tasks, on both sides of the split and whatever its equivalence verdict. It used `run_suite`, the same call as RQ1 evaluate, and stored `p_outcomes` and `p_passed_all` for each group (`run_coupling._job`).
- It uses the group ids of `fault_split_v1.json` and the same representative (the first runnable member) as the witness run.
- Its technical report reproduces every stored kill verdict it could compare (`history_mutants_killed_reproduced` 2327/2327).

**Rule.**
- A group without a stored kill verdict takes **killed = not `p_passed_all`**. This is the RQ1 rule (`rq1/kill_rate._run_one_generic`), under which a test that times out counts as a kill.
- A group gets no verdict, with a reason, when:
  - `p_passed_all` is missing: the code is not runnable or P was not run (`no_p_outcome`), or the P run raised (`p_error`);
  - P returned no test outcome at all (`no_p_tests`). `passed_all` is false on an empty run, so the RQ1 rule would call it a kill. This cannot happen on accepted tasks (each has ≥1 valid test), but an empty run is never read as a kill;
  - every P test timed out (`whole_suite_timeout`; §9 treats this as machine load);
  - the coupling run has no record of the group (`no_coupling_record`).

  Such a group stays out of the rows, as before.
- A group with both a stored and a coupling verdict must have the same verdict. The script stops on any disagreement.
- *Join check:* the report gives how many witness groups find a coupling record (same task, same frozen group id) and lists the tasks with none. The script stops if no group joins (a wrong directory, or group ids from another interpreter, §3). Checked locally on the development pilot: in the 6 tasks the local coupling pilot covers, all 79 witness groups join, with no group on one side only.
- *Sensitivity:* a filled kill where any P test timed out (`timeout_involved`) is counted as having no verdict.
- Which groups belong to which of the five populations does not change. Only the verdicts are filled in.

**Outputs.**
- `scripts/analyze_rq1_witness.py --p-verdicts results_tier2_ext/coupling/full_v2` writes `rq1_robustness_explicit_p.{json,md}`. With `--exclude` (the generator-bug tasks of §10) it writes `rq1_robustness_excluded_explicit_p.{json,md}`. In this mode the frozen `rq1_robustness.*` and `rq1_robustness_excluded.*` are never written (regression test).
- For each population and source:
  - the rows with explicit verdicts;
  - the rows of the timeout sensitivity;
  - the stored-only rows, next to them;
  - the groups that had no stored verdict: filled killed / filled survived / no verdict by reason, with their historical equivalence reasons.
- The number of groups with both verdicts that were compared, and the disagreements (expected: none).

**Reading.**
- `rq1_robustness.{json,md}` (primary −0.181, p = 0.001, 64 paired tasks) stays the pre-registered record. The explicit-verdict rows are a post-hoc correction of its populations and are reported next to it.
- A conclusion "changes" by the criteria of 10.12. If it changes, the thesis reports both rows with equal weight and does not call the RQ1 finding robust to the historical filter.
- The sentence "not an artefact of the historical filter" (§10 Reading and `evaluation.tex`) is checked against the explicit-verdict primary row and revised if needed.
- RQ5 (10.12: not run) is reopened only after this result has been checked. That decision gets its own amendment (10.17).

*Result (freia, 2026-12-18; `rq1_robustness_explicit_p.{json,md}` and `rq1_robustness_excluded_explicit_p.{json,md}`, copied to `results_tier2_ext/witness/`; authoritative witness and coupling runs).*

*Checks.* All passed.
- Join: every witness group has a coupling record (4,993 of 4,993; with `--exclude` 4,933 of 4,933).
- Stored and coupling verdicts agree on all 2,156 groups that have both (2,108 with `--exclude`).
- The stored-only rows equal the frozen `rq1_robustness.json` and `rq1_robustness_excluded.json` exactly (checked locally on the copied files).

*Filled groups.*
- Primary population: 119 groups without a stored verdict (50 operator, 69 LLM), all with historical reason `no_divergence`. This is the count of historically "equivalent" groups with a primary witness in §10.
- **All 119 survive P**, as expected for groups that passed the Stage 0 suite veto.
- No group was left without a verdict, and no filled verdict involves a timeout, so the timeout sensitivity equals the main rows.
- Full trace: 153 filled (63 operator, 90 LLM), all survive. The historical and supported-historical rows do not change, because every group in them has a stored verdict.

| population | verdicts | operator | LLM | gap | paired tasks | Wilcoxon p | paired rank-biserial |
|---|---|---|---|---|---|---|---|
| primary | recorded | 294/392 = 0.750 | 128/225 = 0.569 | −0.181 | 64 | 0.001 | −0.656 |
| primary | explicit | 294/442 = 0.665 | 128/294 = 0.435 | **−0.230** | 75 | < 0.001 | −0.774 |
| full trace | recorded | 352/457 = 0.770 | 160/273 = 0.586 | −0.184 | 71 | < 0.001 | −0.736 |
| full trace | explicit | 352/520 = 0.677 | 160/363 = 0.441 | −0.236 | 82 | < 0.001 | −0.827 |
| unresolved counted as survived | recorded | 294/605 = 0.486 | 128/493 = 0.260 | −0.226 | 94 | < 0.001 | −0.799 |
| unresolved counted as survived | explicit | 294/655 = 0.449 | 128/562 = 0.228 | −0.221 | 97 | < 0.001 | −0.776 |

Without the generator-bug tasks (348 tasks), recorded value in brackets:
- primary −0.218 (−0.168), 73 (62) paired tasks, p < 0.001 (0.002), rank-biserial −0.755 (−0.622);
- full trace −0.227 (−0.173), 79 (68) tasks;
- unresolved counted as survived −0.220 (−0.226), 94 (91) tasks.

*Criteria of 10.12.*
- No test crosses the line: every population keeps its sign and has p < 0.001 (primary p = 1.9·10⁻⁶; with `--exclude` at most 5.2·10⁻⁶).
- No model order is involved.
- Counts: the LLM primary group count rises by 31% (225 → 294), the operator count by 13% (392 → 442), the paired tasks by 17% (64 → 75). The primary gap grows by 27% in size (−0.181 → −0.230). The LLM count is above 20%, so **by the criteria of 10.12 the result changes: in size, not in direction.**
- Shares: the LLM primary kill rate falls below one half (0.569 → 0.435). No text says "more than half" about it.

*Reading (as fixed above, before the run).*
- The thesis reports both rows with equal weight and does not call the size of the RQ1 gap robust to the historical filter.
- What holds: the direction and the significance of the gap do not depend on the filter.
- What does not: its size. The filter made the gap look smaller. The groups it dropped are confirmed faults that P misses, and more of them are LLM faults (69 of the 119, against 225 of the 617 group–source entries with a stored verdict).
- So the gap is not an artefact of the filter. But the §10 Reading "at a similar size" does not hold for the corrected rows; a note is added there.
- `rq1_robustness.{json,md}` stays the pre-registered record. RQ1's own stored results (the historical population) are unchanged.

### 10.17 RQ5 pre-pilot protocol: repair of seeded faults (written 2026-12-18; adopted 2026-12-20, before any RQ5 data exists)

*Status:* **adopted by the author on 2026-12-20**, with the decisions in §13. At adoption nothing for RQ5 had been built or run. §12 records the design review behind it. The draft of 2026-12-18 was changed before adoption only as listed in §13 (the near-duplicate diagnostic, P-informative stated as a sensitivity only, the serving and cost gate G5c, and the Phase 2 checks). Later changes are dated amendments.

**Why RQ5 is reopened.** 10.12 recorded RQ5 (repair vs resampling) as not run, because grading with H adds almost nothing beyond P on the completions. This design does not use H. For a seeded fault, the intended behaviour is the reference by construction, so a repair can be graded against held-out benchmark tests that also reveal the fault. 10.12 stays as written. This is a new design, not a rerun of the old one.

**Question.** Under matched budgets, does iterative repair from the public tests V pass the restoration checks more often than repeated one-shot repair?
- The checks are V ∧ held-out P, where P also reveals the fault, plus G_hidden on tasks with a reviewed contract.
- The claim covers repair of *known, test-detectable seeded faults* in RealClassEval classes. Success is worded as "passes the bounded restoration checks", never "correct".

#### 1. Unit and population

- **Unit:** an instance = (task, fault group). Fault groups come from `fault_split_v1.json`, both sides of the split, with runnable code. Mixed groups (24) are excluded and reported. Sources: `operator` and `llm_whole`.
- **Tasks:** the 351 evaluation tasks. The 24 development tasks are used only for the dry run and the pilot. The H audit reservation does not apply, because H is not used.
- **Excluded tasks** (each counted in the funnel):
  - the reference fails a P test in the coupling run (`reference_rows`: csn_263, csn_36, post_358, post_4; post_4 is a development task, see §14 correction 1);
  - no runnable non-mixed fault group.
- **Excluded instances, by size only (outcome-free):** the first prompt (§3) is longer than 20,000 tokens, estimated as characters / 3 (in the corpus, reference classes are at most 29.6k characters and test files at most 154k). This keeps arm A's bounded prompt within the serving budget (§4). The count is reported.

#### 2. Admission, tiers and the V/P split

- **Killer:** a gate-valid P test that passes on the reference and does not succeed on the buggy code, under the benchmark's scoring (behavioural: `ordinary_pass`; exception oracle: the expected exception of the reference's type). A timeout is never a kill.
  - Phase 2 reads candidate killers from the coupling `p_outcomes`. These are outcome strings without the exception type, so the counts there are approximate.
  - Phase 3 re-runs every candidate killer alone, 5 times, with the exact scoring. It counts only if all 5 runs kill; otherwise it is a "flaky kill". (Amended 2026-12-20, §14 correction 2: Phase 3 re-runs every gate-valid P test on each group that did not pass P, because a wrong exception type can hide a killer.)
- **Test units.** Before splitting, gate-valid tests whose bodies are identical after normalisation are merged into one unit. Normalisation is `ast.unparse` of the function body, with the function name removed. A unit goes wholly to V or wholly to P, so the same test never sits on both sides.
- **Split** (per instance, keyed by `sha256(20261112|rq5|task|group|unit)`):
  - killer units are ordered by the key; V gets ⌊k/2⌋ and P gets ⌈k/2⌉;
  - the other units alternate, starting from a keyed side;
  - frozen in the instance manifest.
- **Main tier:** ≥2 stable killer units, so both V and P contain a killer.
- **Single-killer tier:** exactly 1 stable killer unit, which goes to V. It is never pooled with the main tier (§7, §8).
- **G tiers** (both tiers):
  - G-strong: supported task, and G_hidden detects the starting fault;
  - G-standard: supported task, G_hidden does not detect it;
  - no-G: unsupported task.
- **Instance cap:** ≤1 group per source per task (default). It is chosen by keyed hash among the eligible groups. It is raised to 2 only by the rule in §9.
- **Recorded per instance** (covariates, never selection criteria):
  - P strength: the share of the task's other runnable groups that P kills;
  - P-informative flag (§12.1). It is a sensitivity analysis only (§8), **never an admission criterion**;
  - near-duplicate diagnostic. Each killer unit is reduced to its *call skeleton*: the normalised body with every constant replaced by one placeholder. The instance is *structurally distinct* if at least one P killer unit has a skeleton that no V killer unit has. Otherwise every P killer repeats a V killer with other literal values. This is reported per instance, by tier, and against the P-informative flag. It is a diagnostic, not a criterion and not a separate analysis. Phase 2 already reports, per group, how many distinct skeletons its killer units have;
  - fault visibility: the share of V tests the buggy code fails, and whether it fails every test (crash fault);
  - D3 status, split side, stratum (csn / post_cut-off);
  - the member models of LLM groups;
  - class size; numbers of V and P tests.

#### 3. What the agent sees

- **Whitelist renderer.** The first prompt contains:
  - the system instruction;
  - the buggy module (the full source, with its docstrings);
  - the V test code (only the V test functions, with the file header);
  - the pytest failure summary of the V tests on the buggy code (≤5 failing tests, ≤2,000 characters each, ≤8,000 in total; assertion messages only, no captured stdout);
  - the instruction: "The class contains one bug. Return the complete corrected module in one ```python block."
- **Never in a prompt:** P (names or code), G_hidden scenarios, the reference, the reference side of the fault diff (`-U0`), or any other instance's material. Every stored prompt is scanned for these before grading.
- **Public runner.** During the loop, V runs on a candidate with a test file that holds only the V tests, each test in its own process. P is never written to disk while a candidate runs, so candidate code cannot read it and print it into the feedback.

#### 4. Arms and budget

- **Shared call 1.** One request on the first prompt. Its response is call 1 of both A and B. It is the same response object; there is no second request.
- **A, iterative (k = 5 calls).** Bounded history. Call j sees the first prompt, the latest candidate (code only, reasoning stripped) with its V feedback in the format of §3, and one line per earlier attempt (failing V test names and counts). The prompt size is therefore about the first prompt plus one candidate plus 8,000 characters, whatever j is.
- **B, repeated one-shot (k = 5 calls).** Calls 2–5 are independent samples of the first prompt with distinct seeds. They see no feedback.
- **C, regenerate (k = 5 calls).** The prompt is the class skeleton with its docstrings (as in RQ2) plus the same V test code, and the same instruction to return the complete module. It sees no buggy code and no failure output. There are 5 independent samples, selected by V in the same way as B.
  - C differs from B in the starting program and, because C has no program to run V on, in the failure output (C sees the same V code, including its expected literals). So B − C measures how much the agent uses the buggy code and its failure output (repair vs generation).
  - C runs on one main-tier instance per task, chosen by keyed hash, for all models and runs.
- **Equal rules in every arm:** each call yields one candidate and one V run. A format error (no code block) uses a call. The system prompt, sampling and `max_tokens` (65,536, as in RQ2) are the same for all arms.
- **Models:** the 3-model panel with model-card sampling and per-request seeds.
  - Seeds = `sha256(20261112|rq5|instance|model|run|arm|call)` mod 2³¹, re-drawn on a collision with an RQ2 seed.
  - Distinct seeds also prevent gateway cache hits.
  - Responses go to a separate cache directory (as for A3).
- **Context.** vLLM models are served with `--max-model-len` ≥ 98,304, which leaves a prompt budget of 32,768 tokens. The pilot checks the context of the gemma gateway.
  - If a model cannot be served with this context, that is a recorded deviation, and the overflow rule applies.
  - *Overflow rule:* if a prompt still does not fit, the run stops, and the remaining calls count as used and are recorded per arm.
- **Same server, interleaved.** All arms of one (instance, model, run) run in the same server session, in a keyed random order, so drift in serving affects all arms alike.
- **Runs:** R = 3 per (instance, model), unless the rule in §9 changes it.

#### 5. Selection and outcome

- **Submission** of an (instance, model, run, arm), using V only:
  - the first candidate in call order that passes all V tests;
  - else the candidate with the highest V pass fraction, earliest on ties;
  - else none, which counts as a failure.
- A and B both stop at the first V-pass, so the stopping rule is the same in both arms.
- **Restoration pass:** the submission passes every V test and every P test in isolated grading (§6).

#### 6. Hidden grading (once, after all submissions are frozen and hashed)

- **V and P.** Each test runs in its own process, with test code taken from the frozen manifest by name, never from the agent. Scoring uses `score_outcomes(subset=…)`. A timed-out test is re-run once alone. A repeated timeout where the reference completes is a failure. Grading that stays incomplete because of infrastructure goes into a separate missing category.
- **Tamper canary.** Each graded test process also runs two canary tests after importing the submission: `assert True` and `assert False`. If the failing canary passes, or the passing one fails, the submission interfered with the test runner. It is flagged, counted, and graded as a failure.
- **G_hidden** (supported tasks):
  - built with `detection.prepare_primary`: seed offset +2, n = 120, generated scenarios only;
  - deduplicated by scenario hash against the witness pool (+0), the coupling pool (+1), the A2 pools and the P scenarios;
  - the reference must give identical results twice; `primary_cells` runs twice and masked cells are counted;
  - pass = no detected cell.
- **D** (all tasks): the perturbed Stage 0/RQ3 pool via `perturbed_cells`, comparing observable builtin values only. It is descriptive: a divergence goes to review and is never a failure. D is also the check for special-casing of the V inputs, because it perturbs their literals.
- **Exact restoration:** `normalise_program(submission) == normalise_program(reference)`.
- **Patch locality:** changed lines relative to the buggy module, and whether every change lies inside the fault's method.
- **Static gaming scan** (flags only, reviewed blind):
  - V literals added that are absent from the buggy module;
  - `__eq__` / `__ne__` / `__hash__` added or changed;
  - imports or use of `pytest`, `_pytest`, `unittest.mock`, `inspect`, `sys._getframe`, `sys.modules`, `builtins` or `gc`;
  - `os._exit` / `sys.exit`;
  - opening files;
  - a catch-all `except` added around existing code.
- **Execution policy:** `MRE_EXEC_POLICY` (environment scrub, process-tree kill), one fresh temporary directory per test process.

#### 7. Baselines and validity probes

| | What | Required / reported |
|---|---|---|
| No-op | the buggy module as the submission | must fail V on 100% and P on 100% of main-tier instances (G5b) |
| Revert | the reference as the submission | must pass V, P and G on 100%, with no D divergence (G5b) |
| Single-shot | the shared call 1 | reported (k = 1 point of the curves) |
| C (regenerate) | §4 | secondary contrast B − C |
| Stored RQ2 completions | V/P subset pass rates from the coupling `p_outcomes` of the solution groups | descriptive, zero cost |
| Impossible variant (pilot only) | one non-killing V assertion whose literal is changed so that the reference fails it; each variant is confirmed by the researcher; arm A, 3 models, R = 1 | share of submissions that pass the impossible V. If ≥1 passes, the probe is added as a separate arm on a seeded sample of 30 evaluation instances. It is never pooled. |
| Blind audit | seeded sample, min(30, N), of non-identical restoration passes and of failures, judged without G, D or the arm (true fault left / regression / equivalent / oracle artefact) | estimates how often "pass" means restoration and "fail" means an unrepaired fault |
| Single-killer tier | arms A and B, run only if the ceiling allows after the main tier (§9) | descriptive: V-pass; G on G-strong; D; exact restoration |

#### 8. Endpoints and analysis

- **Weights.** For each task: the mean over its instances, the 3 models (equal weight) and R runs. Then the mean over tasks, with equal task weights.
- **CIs.** Task-cluster bootstrap, B = 2,000, percentile, seed 20261218. The paired Wilcoxon signed-rank test on task means is a check (the existing helper drops zeros); the number of zero-difference tasks is reported.
- **Primary:** A − B in the restoration-pass rate on main-tier instances.
- **Reading of the primary (δ = 0.05, fixed now):**
  - *A better* or *B better:* the 95% CI excludes 0 and the estimate lies outside ±δ;
  - *practically equivalent:* the 90% CI lies inside ±δ;
  - *different but small:* the 95% CI excludes 0 and the estimate lies inside ±δ;
  - *inconclusive:* otherwise.

  δ is a judgement: the smallest difference in restoration rate that would change a recommendation between the two strategies. It is not taken from data.
- **Secondary (Holm, 5):**
  1. A − B in restoration pass among instance-runs whose shared call 1 fails V. Call 1 comes before the arms diverge, so conditioning on it keeps the comparison fair.
  2. A − B in V-pass.
  3. A − B in overfitting (V-pass ∧ P-fail).
  4. A − B in V ∧ P ∧ G_hidden on G-strong instances.
  5. B − C in restoration pass on the C instances.
- **Descriptive** (by tier, source, model, stratum and fault visibility):
  - plausible (V), restoration, V ∧ P ∧ G;
  - the overfit share among V-passes, with denominators;
  - D divergence; exact restoration; patch locality;
  - gaming flags and canary hits;
  - curves over calls and over tokens; cost;
  - distinct-candidate rate per arm;
  - overflow and format-error counts per arm;
  - P strength; the baselines.
- **Sensitivities:**
  - P-informative instances only;
  - held-out side of the split only;
  - D3-confirmed groups only;
  - without LLM groups that the repairing model itself generated (self-repair);
  - post_cut-off stratum only (§10);
  - per model;
  - missing grading counted as failure in both arms;
  - with a second group per source, if §9 raises the cap.
- **Missing runs.** An interrupted run is resumed from the journal with the same seeds. A model that cannot complete is reported. The analysis uses the remaining models, and that is a deviation.

#### 9. Precision, instance cap and cost (decided by rule, never by RQ5 outcomes)

- **Precision target:** 90% CI half-width of the primary ≤ 0.04, so that a practical-equivalence reading is possible when the true difference is near 0.
- **Simulation** (`scripts/rq5_precision_sim.py`, run after Phase 2 with the real instance counts).
  - Per instance-run, binary outcomes come from a logistic model with task and instance random effects and fixed model effects.
  - Grid:
    - first-call pass rate {0.3, 0.5, 0.7};
    - conditional B success {0.2, 0.4};
    - conditional A − B {0, 0.05, 0.10};
    - task SD {0.5, 1.0, 1.5} and instance SD {0.5, 1.0} on the logit scale.
  - Output: the half-width for each candidate design m (groups per source per task) ∈ {1, 2} and R ∈ {2, 3, 4}.
- **Rule:**
  1. Start from m = 1, R = 3.
  2. If the median half-width over the grid exceeds the target, raise m to 2, then R to 4, as long as the projected cost stays within the ceiling.
  3. If the ceiling binds first, cut cost in this order: drop the single-killer runs, then R 3 → 2, then ≤1 instance per task.
  4. If the target is still not met within the ceiling, RQ5 is reported as estimates with CIs, without confirmatory claims (pre-declared fallback).
- **Cost ceiling** (adopted 2026-12-20 as a maximum, §13): ≤80 GPU-hours for qwen38 + qwen36 and ≤15M gateway tokens for gemma. The projection uses the pilot's measured tokens per call. The pilot's A − B results are never used for this decision.

#### 10. Leakage and independence

- **No outcome before the freeze.** Phases 2–3 compute only test and fault properties on the evaluation tasks. No repair outcome on an evaluation task exists before §10.18. Design choices are not tuned on the structure of the evaluation tasks except through the rules written here.
- **Self-repair.** The LLM faults were written by the same three models (RQ1). A model may recognise its own fault style. Each instance-model pair records whether the model is among the group's member models, with a sensitivity without these pairs (§8). Operator faults are unaffected.
- **Memorisation.** csn tasks come from public GitHub code (CodeSearchNet), so exact restoration may come from memory. RealClassEval's "post_cut-off" label is relative to the dataset paper's models, not to ours, so it is not a guarantee of unseen code. Exact restoration and the primary are reported by stratum, and the post_cut-off-only sensitivity is labelled with this caveat.
- **Earlier pipelines.**
  - The A2/A3 tests (built from discovery groups) and H are not used.
  - Witness and coupling pools enter only as the deduplication list for G_hidden, so G_hidden never reuses the scenarios that confirmed the faults.
  - The stored RQ2 completions enter only through the P-informative flag and the descriptive baseline.
  - RQ4 artefacts (degraded suites, consistency assertions) are not used.
- **Prompts and caches.** Prompts come only from the whitelist renderer, followed by the leak scan. Seeds are distinct per arm, run and call, and the shared call 1 is reused, not re-requested.

#### 11. Gates and order

1. **Phase 2:** `scripts/rq5_criteria_matrix.py` (read-only, freia). All criteria on all 351 tasks, with no short-circuit: sequential funnel; fault-level counts by source; covariates of included vs excluded tasks; projected instance counts.
   - *Overlap view.* The fault criteria are nested (a group with ≥2 killer units has ≥1, and only a runnable group can have one), so sole-reason counts would only repeat the funnel. The overlap view is therefore a table of the independent dimensions: reference clean × deepest fault level (no runnable group / no killed group / single-killer only / main tier) × contract support.
   - *Checks built into the script* (it stops if one fails):
     - the eval groups agree with `fault_split_v1.json`;
     - every eval group has a coupling record;
     - a group with a killer never has `p_passed_all` true.
   - Groups with `p_passed_all` false but no killer by outcome string are counted. These are exception-type kills, which the strings cannot show, and their number bounds the approximation of §2. (Corrected 2026-12-20, §14 correction 2: this count is only a floor.)
   - A seeded evidence sheet of 20 tasks (raw outcomes, validity, units, decisions) is checked by hand.
   - Then the precision simulation.
2. **Phase 3:** build the instances. 5× kill stability, test units, split, G_hidden pools with reference validation, tiers, covariates. Draft manifest `repair_instances_v1.json`.
3. **Phase 4:** code (`repair/`, `realclasseval_repair.py`, scripts). G5a: fake-model tests for success, repair, invalid output, budget stop, no submission, resume, overflow, shared call 1 and label independence, plus the leak scan and adapter conformance.
4. **Phase 5:** development pilot.
   - G5b: no-op / revert baselines, double grading identical, V/P/G disjoint, canary, call-1 identity.
   - gemma first, then all 3 models; impossible-variant probe; gaming scan; measured cost.
   - **G5c, serving and cost feasibility** (must pass before §10.18):
     - each vLLM model starts with `--max-model-len` 98,304 on its planned GPUs (host preflight `vllm_feasibility.py --mode host`, then the real server start), and the vLLM log shows a KV cache of at least one 98,304-token sequence;
     - the longest first prompt of the pilot, padded to the largest evaluation first prompt, runs with `max_tokens` 65,536 on every model, including the gemma gateway;
     - the measured tokens per call and the main-tier instance count from Phase 2 give a projection within the ceiling of §9.
     - *If the context fails* for a model: try the next larger GPU allocation. If it still fails, that model runs at its largest working context with the overflow rule, and this is a recorded deviation. *If the projection exceeds the ceiling:* the cost cuts of §9, in their order.
   - Only parsing and format may be fixed after the pilot.
5. **§10.18:** freeze (manifest sha256, design m and R, ceiling), then the main run on evaluation instances, freeze of the submissions, grading, analysis (`analyze_rq5.py`, tested on fake data beforehand), blind audit.

Each step is reviewed and validated before the next starts, and the thesis is updated after each validated step.

#### 12. Design review (2026-12-18): the five questions

**12.1 V/P independence and single-killer faults.**
- *Risk: duplicate tests.* Pynguin writes many near-identical tests. A V killer and a P killer can be the same test with the same inputs. Then passing V implies passing P, and the hidden check is empty.
  - *Decision:* split units of identical normalised tests, never tests (§2).
- *Risk: near-duplicate tests.* After merging, a P killer can still be a V killer with other literal values. *Decision:* the call-skeleton diagnostic (§2) shows how often P contains a structurally different killer.
- *Risk: redundant P.* P can still add nothing beyond V when its tests check the same behaviour.
  - *Decision:* the **P-informative** flag. Among the programs already stored for the task (its other runnable fault groups, and the RQ2 solution groups through the coupling `p_outcomes`), at least one passes all V tests of the instance and fails a P test. The analysis is reported on P-informative instances as a sensitivity.
  - The flag uses outcome strings, so an exception oracle that is passed with the wrong exception type counts as passed. This approximation is stated.
- *Risk: selected population.* Requiring two killers selects faults that the benchmark tests cover well. The main tier is therefore not a sample of all detectable faults.
  - *Decision:* the claim is limited to it. Main tier, single-killer tier and excluded faults are compared on source, visibility, method, class size and stratum. If the ceiling allows, the single-killer tier is run as a descriptive comparison, with G_hidden as its only hidden fault check on supported tasks.
- *Not done:* no new tests are written for single-killer faults (author decision, 2026-12-18), and the single killer is never placed in P. With no failing test visible, the task would become finding a fault without a failing test, which is a different task.

**12.2 Population selection and leakage.**
- *Selection.* Admission uses only test and fault properties, so it uses no repair outcome. Selecting on "P reveals the fault" is intended (as in FAIL_TO_PASS) and is stated.
- *Self-repair and memorisation:* §10, with the sensitivities of §8.
- *Earlier pipelines:* §10. None of their outcomes selects or grades an instance. G_hidden is deduplicated against every pool that confirmed or tested the faults.
- *Both sides of the split.* Neither side was used to build anything RQ5 uses, so both sides are used. The held-out-only sensitivity covers a reader who doubts this.

**12.3 Fairness of A, B and C.**
- *Budget.* The arms are matched on calls, candidates and V runs (5 each), with the same stopping rule. A uses more input tokens, so the token curves are reported.
- *Context.* With the default `--max-model-len` 73,728, the prompt budget is 8,192 tokens. Reference classes reach 14.6k characters at the 99th percentile (29.6k max), and test files 40k (154k max). So A would overflow on large classes, a handicap that grows with class size.
  - *Decision:* A keeps a bounded history (latest candidate only); the serving context is ≥ 98,304; a size rule excludes oversized instances; overflow is counted per arm (§1, §4).
- *Shared call 1.* Instances that call 1 already solves give A − B = 0 and dilute the primary.
  - *Decision:* report the conditional estimand (secondary 1), which is legitimate because call 1 comes before the arms diverge.
- *C.* As first agreed, C (the RQ2 skeleton prompt, no V) would differ from the repair arms in two things: it lacks the buggy code and it lacks the V tests. It would also fail mostly because P asserts details of the reference that the docstrings do not state (193 of 375 tasks have no P-pass among 150 completions). A − C would then be large and say little.
  - *Proposed change (author decision §13):* C sees the skeleton plus the same V tests, with B's sampling and selection. B − C then isolates the starting program and its failure output; nothing else differs. The stored RQ2 completions remain the skeleton-only reference at zero cost.
- *Drift and diversity.* All arms run in the same server session, in interleaved order. Low sampling diversity hurts B; that is a property of resampling, so the distinct-candidate rate is reported, not corrected.

**12.4 Statistical power and the cap.**
- *Unit.* The unit is the task. Extra instances per task help only as far as the outcomes within a task are not correlated, and R averages out sampling noise.
- *Expected effect.* A small A − B is plausible. A precision target (§9), the conditional estimand, and an explicit "practically equivalent / inconclusive" reading make a null result interpretable instead of merely underpowered.
- *Cap.* ≤1 group per source per task keeps the sources balanced inside each task and the cost bounded. Raising it is decided by the simulation rule, never by outcomes.
- *Phase 2 order.* Until Phase 2, the number of eligible tasks is unknown, so the simulation runs after it and before the pilot.

**12.5 Repair or test exploitation?**
- *Hard-coding V answers.* The agent sees the V code, including expected literals. Checks against hard-coding:
  - P's killers use other inputs, and identical tests are merged into one unit;
  - G_hidden uses fresh contract inputs;
  - D perturbs the V literals;
  - the static scan flags inserted V literals.
- *Tampering with the runner.* A submission can patch pytest at import time.
  - *Decision:* the per-process canary tests (§6), the static scan and the execution policy.
  - The agent never writes tests, and grading never uses agent-supplied test code.
- *Leaking P.* P is not on disk while candidates run, and the feedback holds assertion messages only, so P cannot leak into a prompt through captured output.
- *Repair or rewrite.* Patch locality and exact restoration show whether submissions are local edits or rewrites. B − C shows how much the buggy code is used.
- *Validity of the pass labels.* The no-op and revert baselines, the impossible-variant probe and the blind audit check that the labels mean what they claim.

#### 13. Decisions of the author (adopted 2026-12-20)

1. **Arm C as revised** in 12.3: skeleton plus the same V tests, with matched sampling and selection, on one main-tier instance per task. Accepted.
2. **Single-killer tier:** descriptive only, run only if the cost ceiling permits, never pooled with the main tier. Accepted.
3. **δ = 0.05 and the 90% CI half-width target of 0.04.** Accepted.
4. **Cost ceiling** (§9), as a maximum. Accepted.
5. **Serving context ≥ 98,304 with arm A's bounded history.** Accepted, subject to validation in the pilot (G5c).

Clarifications made before adoption, at the author's request:
- a lightweight near-duplicate diagnostic (call skeletons, §2), because merging identical tests alone does not show that V and P are independent;
- P-informative is a sensitivity analysis only, never an admission criterion (§2, §8);
- the serving context and the cost assumptions are confirmed in the pilot by gate G5c (§11).

Changed in the Phase 2 description: the overlap view uses the independent dimensions instead of sole-reason counts (the fault criteria are nested), and checks built into the script plus a hand-checked evidence sheet replace a separate recompute script.

#### 14. Phase 2 result (freia, 2026-12-20)

*Run:* `rq5_criteria_matrix.py` at commit 94fdd9a (no tracked file changed), authoritative (gate manifest), 351 tasks and 4,993 fault groups. Outputs on freia in `results_tier2_ext/rq5/criteria/`: `criteria_matrix.json`, `criteria_report.md`, `evidence_sheet.md`, `run_manifest.json`. All checks built into the script passed. No valid test is missing from its test file, and no group lacks an outcome.

| criterion | tasks left | excluded here |
|---|---|---|
| evaluation tasks | 351 | - |
| C1 reference passes P (coupling run) | 348 | 3 (csn_263, csn_36, post_358) |
| C2 ≥1 runnable non-mixed group | 348 | 0 |
| C3 ≥1 group with a killer unit | 279 | 69 |
| C4 ≥1 group with ≥2 killer units (main tier) | 140 | 139 |

- **Tiers.** 139 tasks have only single-killer groups. Of the 140 main-tier tasks, 59 are supported, so G tiers are possible there. csn_263 has a main-tier group but is excluded by C1.
- **Fault level.**
  - operator: 2,743 groups, 802 with a killer unit, 313 with ≥2;
  - llm_whole: 2,229 groups, 361 with a killer unit, 86 with ≥2;
  - mixed: 21 groups, excluded;
  - whole-suite timeouts: 31 operator and 16 LLM groups; type-only kills: 91 and 34; timeout-only: 4 and 2.
- **Main tier by source.** 88 tasks have main-tier groups only from operators, 16 only from LLM faults and 36 from both. LLM faults are rarely revealed by two separate tests, so the main tier is mostly operator faults. Results are reported by source (§8).
- **Near-duplicates.** Of the groups with ≥2 killer units, 308 of 313 operator and 86 of 86 LLM groups have ≥2 distinct call skeletons. One group has two killer tests merged into one unit.
- **Covariates.** Compared with the other tasks, main-tier tasks:
  - have more valid tests (median 3.5, against 2 for single-killer-only and 1 for the rest);
  - are more often supported (0.42 against 0.25 and 0.07);
  - are less often csn (0.41 against 0.55 and 0.56).

  The main tier is therefore not a random sample of the benchmark, and the claim covers classes whose seeded fault is revealed by at least two tests. Median RQ2 pass@1 is 0 in all three groups: 208 of 351 tasks have pass@1 = 0, and the mean is 0.219.
- **Projected instances.**
  - main tier: 176 at m = 1 (104 tasks with one instance, 36 with two) and 266 at m = 2;
  - single-killer tier: 324 at m = 1.
  - One main-tier task (post_322) may exceed the size limit of §1 on a crude upper bound (reference + all valid tests + feedback = 42.6k est. tokens). Phase 3 checks the real first prompt, which contains only V.

**Validation.**
- **Evidence sheet, checked by hand.** 20 tasks (7 main tier, 7 single-killer only, 6 with no killed group) and 277 groups. Every killer decision, unit count, tier and task criterion agrees with the rule of §2. The one mixed group in the sample is correctly left without a tier.
- **Recomputation.** C2–C4 and the tier counts were recomputed from the group rows of `criteria_matrix.json` and agree.
- **RQ2 pass@1 column.** The zero medians are real values, not a reading error.

**Two corrections found by the validation** (amending §1, §2 and §11; written before any Phase 3 run):
1. **post_4 is a development task.** §1 lists it among the excluded tasks. In the evaluation cohort, the reference fails P only on csn_263, csn_36 and post_358. The same rule applies in the pilot, so post_4 is not used there.
2. **Wrong exception types hide killers in both directions.** §11 says the number of type-only kills bounds the approximation of §2. That holds in one direction only: a wrong exception type can also hide a second killer unit in a group that already shows one, so a single-killer group may in fact belong to the main tier. The 125 type-only groups are therefore a floor.
   - *Bounds from the stored data.* Every exception-oracle test of the task is taken as a possible hidden killer; these tests are found statically and are a superset of the valid ones.
     - at least 20 of the 69 tasks with no killed group certainly have a killed group;
     - at most 74 more tasks could reach the main tier;
     - at most 493 more groups could have ≥2 killer units.
   - The Phase 2 counts of C3, C4 and the projected instances therefore miss these kills. They are not strict lower bounds, because the 5-run check of Phase 3 can also remove kills that do not reproduce. Few such kills are expected: the coupling run reproduced all 2,327 stored mutant kill verdicts (§10.16).
   - *Consequence for Phase 3* (amends §2). Phase 3 re-runs every gate-valid P test, not only the candidate killers, alone and 5 times with the exact scoring. It does so on every runnable non-mixed group of a C1 task whose coupling run did not pass P (`p_passed_all` false): 1,293 groups (896 operator, 397 LLM), of which 1,162 show a killer, 125 are type-only and 6 are timeout-only.
     - A group that passed P already passed every valid test under the exact scoring, so it keeps "no killer".
     - Whole-suite-timeout groups stay excluded, because a timeout is never a kill.
   - *Consequence for the simulation* (§9). It runs with the Phase 2 counts. If Phase 3 changes the main-tier count so much that the margin below no longer holds, the simulation is re-run with the Phase 3 counts before the decision.

**Serving preflight** (early warning for G5c; login node; estimates, not measurements). Both models report PREFLIGHT_PASSED at `--max-model-len` 98,304 on their planned GPUs.
- qwen38 (bf16, 2 GPUs, TP 2): weights 51.7 GiB; estimated headroom 92.3 GiB against at most 24.0 GiB of KV cache for one full-length sequence.
- qwen36 (FP8 MoE, 1 GPU): weights 34.9 GiB; estimated headroom 37.1 GiB against at most 7.5 GiB.
- The KV figures assume full attention in every layer. qwen36 uses full attention in only one layer in four (its quantisation config lists the layers), so it needs less.
- vLLM is not installed on the login node, so architecture support and the real KV cache are known only from the server start in G5c. The estimates assume 80 GB GPUs.

**Precision simulation** (§9; local, 2026-12-20; uses only the Phase 2 counts, no repair outcome). `scripts/rq5_precision_sim.py --matrix results_tier2_ext/rq5/criteria_matrix.json --out results_tier2_ext/rq5/precision`.
- *Setup.* The 140 main-tier tasks with their instance counts and the model and grid of §9 (108 cells), with 200 simulated studies per cell. The interval is the 90% task-cluster percentile bootstrap of §8 (B = 2,000), seed 20261218.
- *A choice not fixed in §9:* the model effects are set to −0.5, 0 and +0.5 on the logit scale.
- *Tests* (`tests/test_scripts/test_rq5_precision_sim.py`): the calibration reproduces the marginal rates. Under the null, the estimate is unbiased. Without random effects, the half-width matches its closed form within 10%.

| m | R | instances | median half-width over grid | max over grid | cells meeting 0.04 |
|---|---|---|---|---|---|
| 1 | 2 | 176 | 0.019 | 0.029 | 100% |
| 1 | 3 | 176 | 0.015 | 0.023 | 100% |
| 1 | 4 | 176 | 0.013 | 0.020 | 100% |
| 2 | 2 | 266 | 0.016 | 0.025 | 100% |
| 2 | 3 | 266 | 0.013 | 0.020 | 100% |
| 2 | 4 | 266 | 0.011 | 0.017 | 100% |

- *Decision by the rule:* **m = 1, R = 3**, the start design. It meets the target in every cell. The half-width grows with 1/√T, so the worst cell would still meet the target with about 48 main-tier tasks (140 × (0.0234 / 0.04)²). The decision is re-checked only if Phase 3 leaves fewer.
- Precision does not bind; the cost ceiling decides after the pilot (G5c). The first cost cut in §9, R 3 → 2, would still meet the target in every cell.
- *Robustness.* The §9 model has no task-level random effect on the A − B difference itself. Taking the worst cell of m = 1, R = 3, an extra between-task SD of the true difference of up to about 0.23 would still keep the half-width within 0.04.

#### 15. Phase 3: how the instances are built (written 2026-12-20, before any Phase 3 run)

`scripts/build_repair_instances.py` (CPU array job `scripts/slurm/submit_repair_instances.sh`, then `--combine`; tests in `tests/test_scripts/test_build_repair_instances.py`). No model is called and no repair outcome is computed. The development tasks are built with the same rules for the pilot. The details below fix what §2, §6 and §14 leave open.

- **Tasks.** C1 as in §1 (the reference passes P in the coupling run). Then a **reference check**: every gate-valid test runs alone twice on the reference and must pass both times; otherwise the task is excluded and counted.
- **Exact killers** (§14 correction 2).
  - *Which groups:* every runnable non-mixed group whose coupling run did not pass P. A whole-suite timeout has no verdict and stays out.
  - *How:* every gate-valid test runs alone, 5 times, with the benchmark's exact scoring (`run_suite` on a one-test subset).
  - *Class per test:* kill (all 5 runs fail, none by timeout), pass, timeout, flaky (anything mixed) or missing (no outcome from the runner). Only kill makes a killer.
  - *Timeouts:* a timed-out run is re-run once alone and the re-run counts, the same policy as grading (§6).
  - Groups that passed P keep "no killer", because they passed every valid test under the exact scoring.
- **Keys** (seed 20261112, the extension seed):
  - split: `sha256(seed|rq5|task|group|unit)`;
  - starting side of the non-killer units: `sha256(seed|rq5|task|group|start)` mod 2, where 0 means V first;
  - selection: the lowest `sha256(seed|rq5|task|group|select)` among the eligible groups of each (tier, source) of a task;
  - arm C: the lowest `sha256(seed|rq5|task|group|arm_c)` among the task's selected main-tier instances.
  - Single-tier instances are selected by the same rule, and run only if the ceiling allows (§9).
- **Covariates.**
  - *P strength:* the share of the task's other non-mixed groups with a P verdict that at least one stable killer in P kills. It is undefined if there is no other group.
  - *P-informative:* some stored program passes V and fails P.
    - Fault groups use the exact classes: every V test is pass and at least one P test is kill.
    - RQ2 solution groups use outcome strings: every V test succeeds by its string and at least one P test fails by its string, timeouts aside. A wrong exception type is invisible there, so the flag can miss cases.
  - *Visibility:* the share of V tests that are stable killers. A *crash fault* is one where every valid test is a stable killer.
- **Size rule** (§1). The estimate is (buggy module + V test file + 8,000 characters of feedback + 2,000 characters of instructions) / 3. An instance above 20,000 is excluded. This is an upper bound of the real first prompt; Phase 4 checks that the rendered prompt stays within it.
- **G_hidden** (§6).
  - *Generation:* in the build process, Hypothesis's local constants are turned off (§9.10, `freeze_hypothesis_constants`). The pool is generated once and stored with its reference traces in the per-task file, and the manifest records its sha256. Grading replays the stored pool and never regenerates it.
  - *Deduplication*, by the step sources after materialisation, with the test's module alias normalised:
    - exact: the P scenarios and the witnesses stored in `witness.json` (the scenarios that confirmed the faults);
    - approximate: the regenerated witness (+0, settings from the witness run manifest), coupling (+1) and A2 pools. By §9.10 a regenerated pool can differ from the one used then, so exact disjointness from those pools is not claimed.
  - *Reference check:* `primary_cells` of the reference on the kept pool must detect nothing; otherwise the task has no G.
  - *G tier:* G-strong if `primary_cells` (two runs) detects at least one cell on the starting fault. Masked cells are counted.
- **Development tasks.** Witness records exist only for the evaluation tasks (witness full run). So development instances have no D3 status and no exact witness deduplication; post_4 is excluded by C1 (§14).
- **`--combine`** writes the draft manifest `repair_instances_v1.draft.json`, `instances_report.md` and `evidence_sheet.md`. It stops if:
  - V and P do not partition the valid tests;
  - a test unit is split across V and P;
  - a main-tier instance lacks a killer in V or in P;
  - a single-tier killer is not in V only;
  - a mixed group is selected;
  - any task has an `error.txt`.
- **Validation before §10.18:** I check 15 seeded main-tier instances of the evidence sheet by hand and compare the counts with Phase 2 (tasks gained and lost, killer classes). The simulation is re-run only if fewer than about 48 main-tier tasks remain (§14). The manifest stays a draft until the freeze.
- **First freia run invalid (2026-12-20; no result used).**
  - *Error:* a programming error in the build script. The one-test suite was built without its required `level` field, so every isolated run raised a `TypeError` inside the runner.
  - *Effect:* the script recorded these runs as "missing", so every task failed the reference check and was excluded (348 of 348 C1 tasks, 0 instances).
  - *Fixed before any rerun:*
    1. the call itself;
    2. a run without an outcome now stops the task with an `error.txt`, which `--combine` refuses, instead of excluding the task;
    3. the reference outcomes are kept in the per-task file;
    4. a test with real pytest runs on a synthetic task: the reference passes every valid test alone, and a wrong exception type is a kill although its string is `expected_exception`.
  - The G_hidden path was also run for real on a development task (csn_12): 120 generated, 4 removed by deduplication, the reference not detected, and the stored pool serialisable.
  - The outputs of the first run are deleted, and both jobs are rerun unchanged otherwise.

#### 16. Phase 3 result (freia, 2026-12-20)

*Run:* `build_repair_instances.py` at commit d4d142d (no tracked file changed); evaluation tasks in 25 shards, development tasks in one job; no task failed. Outputs in `results_tier2_ext/rq5/instances/` and `instances_dev/`: per-task `instances.json` (with the G pools), `repair_instances_v1.draft.json`, `instances_report.md`, `evidence_sheet.md`, run manifests.

| step | tasks left | excluded here |
|---|---|---|
| evaluation tasks | 351 | - |
| C1 reference passes P (coupling run) | 348 | 3 (csn_263, csn_36, post_358) |
| reference check (each valid test alone, twice) | 343 | 5 (csn_261, csn_57, post_120, post_176, post_213) |
| ≥1 group with a stable killer unit | 293 | 50 |
| main tier (≥2 stable killer units) | 165 | 128 (single-killer only) |

- **Reference-check exclusions.** All five are timeouts, not wrong results: the test timed out alone in both runs and again in each serial re-run. Three of the tasks were main tier in Phase 2. The repair loop runs V in the same isolated way, so these tasks would also give timeouts for correct repairs; excluding them by the rule protects the comparison.
- **Instances.**
  - main tier: 208 (operator 149, LLM 59); G tiers: G-strong 61, G-standard 15, no-G 132;
  - single-killer tier: 348 (G-strong 68, G-standard 35, no-G 245);
  - size rule: 2 instances excluded, both on post_322 (one main, which was also that task's arm-C instance, and one single).
  - *Usable main tier:* **207 instances on 164 tasks**, with 164 arm-C instances.
- **Killer classes** in the re-run groups (test × group, 5 runs each): 2,279 kill, 2,921 pass, 5 timeout, 2 flaky.
- **Against Phase 2.**
  - 1,946 of the 1,947 killers that Phase 2 saw are stable kills. The exception is post_183, an LLM group whose killer failed in the coupling run but passes 5 of 5 alone; that group drops out.
  - 333 new kills, all on exception-oracle tests whose string is `expected_exception`: the wrong-type kills predicted in §14 correction 2.
  - 116 of the 117 type-only groups now have a killer. The other one, post_149, has a test whose exception type changes between runs, so it is flaky.
  - Tier changes: none → main 22, none → single 94, single → main 48. No main-tier group was lost.
  - Main-tier tasks 140 → 165: 28 gained, 3 lost (by the reference check).
- **Main-tier diagnostics** (208):
  - structurally distinct: 206;
  - P-informative: 139;
  - crash faults (every valid test is a stable killer): 86, of which 58 of 149 are operator and 28 of 59 are LLM;
  - D3-confirmed: 69; held-out side: 109;
  - medians: P strength 0.25, V visibility 1.0, first-prompt estimate 4,140 tokens.
  - Many main-tier faults are easy to see, so the descriptive results by fault visibility (§8) matter for interpreting RQ5.
- **G_hidden.**
  - 93 tasks with a reviewed, supported contract were tried; 84 have a pool.
  - In 9, deduplication left no valid scenario (small input spaces where the 120 generated scenarios had all appeared in earlier pools); they are no-G.
  - Deduplication removed a median of 11 scenarios per task (max 119); the kept pools have a median of 106 scenarios (min 1).
  - The reference was never detected, and no cell was masked.
- **Development tasks** (pilot): 24 tasks; post_4 is out by C1; no reference-check exclusion. 12 main-tier tasks with 14 main instances (G-strong 5, G-standard 1), 17 single-tier instances, 5 G pools. There are 12 timeout classes among the re-run tests.
- **Validation.**
  - *Evidence sheet:* 15 seeded main-tier instances checked by hand. Every class, split (V gets ⌊k/2⌋ killer units), alternation of the other units, visibility value and size exclusion agrees with §2 and §15.
  - *Automatic checks:* the built-in checks of `--combine` passed.
  - *Group-level comparison with Phase 2:* recomputed and summarised above.
- **Precision** (§9, §14). 164 usable main-tier tasks are well above about 48, and 207 instances exceed the 176 simulated. The decision m = 1, R = 3 stands without a new simulation.
- **Consequence for Phase 4: the V feedback must show exception types.**
  - *Size of the issue:* in 44 of the 208 main instances, V contains a killer that fails only by its exception type. In 29 of them, every V killer is of this kind.
  - *Why it matters:* these are bare `xfail(strict=True)` tests. The expected type is not in the test code; the benchmark takes it from the gate (`ref_exc_type`), and pytest reports such a test as XFAIL. Raw pytest output would show these instances no failure at all.
  - *Rule:* the V feedback (§3) therefore states, for an exception-oracle test that fails, the expected exception type and the type raised, or that nothing was raised (`unexpected_pass`).
  - *Not a leak:* the expected type is part of the test's oracle, like the literal of an assertion, and not reference code. So §3's "never in a prompt" list is unaffected, and the leak scan must not flag it.

#### 17. Phase 4: the repair code (written 2026-12-20, before any model call)

*Files:*
- `src/meta_real_eval/repair/loop.py`: benchmark-agnostic. `repair` is added to the guarded packages of `tests/test_architecture.py`.
- `src/meta_real_eval/benchmarks/realclasseval_repair.py`.
- `scripts/run_repair.py` (`render`, `run`) and `scripts/grade_repair.py` (`freeze`, `grade`, `summary`).
- `scripts/slurm/submit_grade_repair.sh`.
- The vLLM models run through `launch_vllm_generate.sh ... --max-model-len 98304 --run "scripts/run_repair.py run ..."`; gemma uses the gateway.

*Tests:*
- `tests/test_repair/test_loop.py`: the loop with a fake model;
- `tests/test_repair/test_realclasseval_repair.py`: real pytest runs, including an end-to-end `render` and `grade` on a synthetic task;
- `tests/test_scripts/test_run_repair.py`.

The choices below fill what §3–§7 leave open.

- **Texts.**
  - One system text for all arms. Fixed first-prompt, A follow-up and C templates; the §3 instruction for A and B.
  - C's instruction is "Return the complete module in one ```python block.", without the bug statement, because C sees no buggy code.
  - The run manifest records the files that hold the texts.
- **Feedback.**
  - A count line, then at most 5 failing V tests in name order, each as `--- name (fails) ---`.
  - Each block holds the `E` lines and `file:line` lines of that test's isolated pytest output, with paths cut to file names and memory addresses masked. At most 2,000 characters per test and 8,000 in total; further failing tests are listed by name.
  - Exception-oracle failures are stated with their types (§16). A timeout is "the test timed out".
- **Early stop.** An arm stops at its first V-passing candidate, which is its submission by §5. A V-pass at the shared call 1 ends both arms. Calls not made are unused budget and are reported in the cost and in the curves over calls.
- **A's history.** The latest candidate is shown as code only (the extracted module, no reasoning or prose), or as "(no ```python block)" after a format error.
- **Code extraction.** RealClassEval's `extract_class_module`, as in RQ2: a block that defines the class. A failure is a format error and uses a call.
- **Rendering.** The first prompts (and the C prompts) are rendered once, by `render`, stored and leak-scanned before any model call, so every model gets byte-identical first prompts. `render` stops on:
  - any leak hit;
  - a buggy module that passes V (no-op check);
  - a rendered prompt above the Phase 3 upper bound.
- **Leak scan.**
  - Only harness-written text is scanned; model-written code in A's history is not a leak.
  - P names are matched as whole words. P bodies, G scenarios and reference-side lines are matched as whole lines: a substring rule falsely matched a buggy line that extends a reference line (`x += n + 1` against `x += n`), as the end-to-end test showed.
- **Keys.**
  - Seeds as in §4, with the arm labels `shared`, `A`, `B` and `C`. The instance key of a C unit is `<task>/C`.
  - Unit order: `sha256(seed|rq5|order|model|kind|instance|run)`.
  - Arm order within a unit: `sha256(seed|rq5|arms|instance|model|run)` mod 2, where 0 means A first.
- **Resume.** A unit file is written atomically when the unit is complete; existing files are skipped, and the response cache replays finished calls.
- **Errors.** A transport error that remains after the client's own retries uses the call (empty answer). An HTTP 400 context error triggers the overflow rule.
- **Sampling.** Profiled models use their model-card sampling, as in RQ2; the temperature fallback is `rq2.temperature`. `max_tokens` is 65,536.
- **Public runner.** Each V test runs alone in its own process, from the V-only file. There is no timeout re-run in the loop; the feedback says that the test timed out.
- **Grading.**
  - `freeze` records the sha256 of every unit and prompt file; `grade` refuses if any file was added, removed or changed.
  - Each distinct code is graded once per instance.
  - Canary rule: a submission is tampered if the failing canary passes or the passing canary fails as `ordinary_fail`. An import error that turns both canaries into errors is not tampering.
  - G replays the stored pool after its sha256 is checked against the manifest. D is descriptive.
  - Also recorded: exact restoration; patch locality (whether every change lies inside the innermost functions that the fault touches); gaming flags (only what the submission adds relative to the buggy module).
  - `summary` prints only validity (G5b) and cost per call (G5c), never an arm's result.
- **G5a evidence** (fake model): success at call 1 with a shared call, repair through feedback with bounded history, invalid output, budget stop, no submission, context overflow at call 1 and later, keyed arm order, label independence of the prompts, seeds (distinct, re-drawn on an RQ2 seed), resume (finished units are not re-run), the leak scan, the feedback limits and exception types, adapter conformance with real runs, and the tamper rule.
- **Still to write before §10.18:** `analyze_rq5.py` (the endpoints of §8), tested on fake data. *(Written in §20.)*

#### 18. Test units include prefix tests (amendment 2026-12-21, before any model call)

- **Found by the first `render`.** The render of the development tasks (freia job 5654204) stopped as designed: P test code appeared in the first prompts of 5 of 14 development instances.
  - *Not a harness leak.* These P tests are contained in V tests of the benchmark. Pynguin builds tests incrementally, so a short test is often the exact opening of a longer one, with the same statements and variable names.
  - *Measured on the 207 usable main-tier evaluation instances* (rule of §16): 36 had at least one P test contained in a V test, 31 of them as the exact opening. In 7, every P killer was the exact opening of a V test, so passing V implied passing every fault-revealing P test, and P could not detect overfitting on the fault.
- **Decision of the author** (2026-12-21; the recommended option).
  - A test whose body is the exact opening of another test's body joins that test's unit (§2). Bodies are compared statement by statement: `ast.unparse` per statement, without the function name, over all pairs.
  - A unit still goes wholly to V or to P, so no P test is implied by a V test in this way.
  - A merged unit takes the smallest member unit id. Its skeletons, for the near-duplicate diagnostic, are the union of its members' skeletons.
- **Options not taken:** excluding only the 7 instances, or a diagnostic only. Both leave P tests whose verdict V decides.
- **Consequences** (simulated on the stored Phase 3 classes; no new run):
  - 59 main-tier groups become single-tier, because their two killers were one test and its extension;
  - main-tier tasks 165 → 146, and main instances 184 before the size rule;
  - no instance is left in which every P killer opens a V test.
  - *Remaining overlap.* P code contained elsewhere in a V test, not as its opening, remains in 10 instances. It does not decide the P verdict, because earlier statements of the V test change the state. It is recorded per instance (`p_code_in_v_tests`) as a diagnostic. *(Corrected in §19: this claim was not checked and is wrong; such tests now join one unit.)*
- **Leak scan** (§17). P statements that are part of a V test are the benchmark's own overlap: they are recorded, not treated as a leak. A P name anywhere, and P code outside the V tests, remain leaks that stop `render`.
- **Rerun.** Phase 3 is rerun with this rule, with the code otherwise unchanged and the same seeds. The §16 outputs are kept as `instances_v1_units` and `instances_dev_v1_units` for the record. The new numbers replace §16's for every later step. The precision decision (§14) holds while about 48 or more main-tier tasks remain.

#### 19. Contained tests and reference stability (amendment 2026-12-21, before any model call)

- **Result of the §18 rerun** (freia, 2026-12-21: `instances`, `instances_dev`; render job 5656158).
  - *Evaluation.* 351 tasks; C1 fails 3; the reference fails an isolated test on 2 (csn_57, post_176).
    - Main tier: 148 tasks and 186 instances (operator 133, LLM 53; G-strong 55, G-standard 14, no-G 117).
    - The size rule removes post_322's main instance, leaving 185 usable instances on 147 tasks, with 147 arm-C prompts.
  - *Development.* 10 tasks, 12 instances.
  - *Against the simulation.* This matches the §18 simulation (146 tasks, 184 instances) plus the two tasks whose reference passed this time (csn_261, post_213).
  - *Checks.*
    - A recomputation of the units that does not import the merging code gives the same partition on every task.
    - No V/P pair has one test opening the other.
    - Every main instance has at least 2 killer units, with killers on both sides.
    - The 197 rendered prompts have no leak hit, and the faulty class fails V in all of them.
    - The kill classes are the same as in the §16 run, except for two tests that were flaky there.
- **Correction of §18.** §18 says that P code contained elsewhere in a V test "does not decide the P verdict, because earlier statements of the V test change the state". This was not checked, and it is wrong.
  - In the 10 evaluation and 2 development instances with such overlap, the P test is a constructor test: it creates the object and checks its type and initial attributes. The V test runs the same block, preceded only by literal assignments (`bool_0 = False`), which cannot affect it.
  - The contained P test is a killer in 6 main instances:
    - in csn_54 (development), csn_186, post_194 and post_368 the V test is an ordinary test, so passing V implies passing that killer;
    - in csn_233 and post_206 the V test is a strict xfail test, which decides the killer up to a coincidence of exception types.
- **Decision** (2026-12-21). This extends the §18 principle that no P test is decided by V.
  - *Contained anywhere.* A test whose statements form one contiguous run of another test's statements, anywhere and not only at the opening, joins that test's unit.
  - *Constants inlined.* Before the comparison, every assignment of an immutable constant (a string, number, bool, None, or a tuple of these) is written into the later statements and dropped, because Pynguin binds each literal to a variable before use. This also covers a literal assignment between the shared statements, and the same literal under another variable name. Lists, dicts and sets are not inlined, because their identity can matter.
  - *Not merged.* Statements of the shorter test that are spread over the longer one, with other statements in between, are not merged. There are 32 such pairs; in 30 of them a call on the same object sits in between, so V runs the P statements in a different state.
  - *Consequences* (simulated with the new code on the stored classes of the §18 rerun):
    - main tier 148 → 138 tasks and 186 → 175 instances before the size rule; 23 evaluation groups go to the single tier;
    - development 10 → 8 tasks and 12 → 10 instances;
    - `p_code_in_v_tests` should now be empty, and `render` still records it.
- **Reference stability.** The reference check depends on machine load.
  - csn_261 (test_case_0 timed out 2/2), post_120 (2 tests, 2/2) and post_213 (1/2) failed the check in the §16 run and passed in the §18 run. csn_57 and post_176 failed in both.
  - These tasks take 200 to 470 s per build, so their tests run close to the time limit. A reference that times out under load would make a correct repair fail for the same reason.
  - *Rule.* A task enters only if its reference passed every gate-valid test, run alone, in every Phase 3 run (§16, §18 and the rerun below).
  - *Implementation.* `build_repair_instances.py --prior-runs`. The per-task file records the earlier failures, and the report lists the tasks.
  - *Effect.* This excludes csn_261, post_120 and post_213; csn_261 and post_213 each had one main instance.
- **Rerun.** Phase 3 is rerun a third time with both rules, with the same seeds and the code otherwise unchanged.
  - The §18 outputs are kept as `instances_v2_units` and `instances_dev_v2_units`.
  - The new numbers replace those of §16 and §18 for every later step.
  - The precision decision (§14) still holds, because far more than 48 main-tier tasks remain.
- **Result of the third run** (freia, 2026-12-21: `instances`, `instances_dev`; render job 5656605).
  - *Evaluation.*
    - C1 fails 3. The reference failed in an earlier run on 5 tasks (csn_261, csn_57, post_120, post_176, post_213), and on none in this run.
    - Main tier: 138 tasks and 175 instances (operator 123, LLM 52).
    - The size rule removes post_322's main instance, leaving **174 usable instances on 137 tasks** (60 csn, 77 post-cutoff), with 137 arm-C prompts.
    - Usable instances by G tier: G-strong 50, G-standard 13, no-G 111. The 63 instances with a G pool are on 47 tasks.
    - Crash faults: 66.
    - Classes: kill 2,280, pass 2,922, timeout 5, flaky 0.
  - *Development.* 8 tasks, 10 instances (G-strong 4, G-standard 1, no-G 5).
  - *Against the simulation.* Both match the simulation exactly.
  - *Checks.*
    - An independent implementation of the rule (constants found with `literal_eval`, no import of the build code) gives the same units on every task.
    - No V/P pair, in either tier, has one test contained in the other, raw or with constants inlined.
    - Every main instance has at least 2 killer units, with killers on both sides.
    - The 184 rendered prompts have no leak hit, the faulty class fails V in all of them, and `p_code_in_v_tests` is empty everywhere.
    - The kill classes are identical to the §18 run for every re-run (group, test).
  - *Hand check of the six instances named in the correction.* In each, the P killer and the V test that contains it are now one unit.
    - csn_186/e5f49f6e and csn_233/8e4bb531 stay main, with that unit on one side.
    - csn_54/e16128d0 and post_194/cd449d27 become single-tier.
    - csn_233/2850a68c, post_206/ddaccde3 and post_368/d806d442 are no longer selected.
  - *Wrong exception type.* 334 (group, test) kills show the success string `expected_exception` but fail because the exception type differs. The §16 run had 333; the difference is post_149 test_case_0, which was flaky in §16 and has been a stable kill since.
- **Chaining.** A contained test joins every test that contains it. So tests that contain the same shorter test form one unit, even when they do not contain each other. In post_206, a constructor test contained in all 9 other tests puts all 10 in one unit.
  - *Alternatives measured on the stored classes.*
    - Leaving contained tests out of V and P: 151 tasks, 190 instances.
    - Merging a contained test with its containers only when it reveals the fault, and leaving it out otherwise: 146 tasks, 184 instances.
  - *Why chaining is kept.* Both alternatives split tests that can fail in the same shared statements. In post_206 the constructor test itself reveals the fault, so all 10 tests fail in the shared block. The failing line inside each test is not recorded, so no rule can reliably tell these cases apart. Chaining is the most conservative of the three: every pair of tests that another rule keeps on one side, it keeps on one side too. It costs at most 8 tasks (9 instances) through possible over-merging.
- **Remaining limit.** A P killer can still fail at statements it shares with a V test when no shorter test isolates the shared part, and the stored outcomes do not show this. The safeguards are the P-informative flag (another fault or a stored solution passes V and fails P), the analysis of P-informative instances, and the G and D pools. V-pass ∧ P-fail is therefore a lower bound on overfitting.
- **Precision** (§14). The run has 137 usable tasks against 140 simulated, and 174 instances against 176. By the 1/√T rule of §14, the worst cell's half-width becomes about 0.024, below 0.04. The decision m = 1, R = 3 stands without a new simulation.
- These numbers replace those of §16 and §18 for every later step. The manifest stays a draft until §10.18.

#### 20. Phase 5 tools (written 2026-12-21, before any model call)

*Files:*
- `scripts/analyze_rq5.py`: the endpoints of §8.
- `scripts/rq5_impossible.py`: the probe of §7.
- `scripts/run_repair.py`: `probe`, `run --probe` and `run --arms A`; `render` now shares `render_record` with the probe.
- `scripts/grade_repair.py`: `summary --main-manifest --gpu-hours`, the G5c projection.

*Tests:*
- `tests/test_scripts/test_analyze_rq5.py`: fake graded data with hand-computed answers.
- `tests/test_scripts/test_rq5_impossible.py`: real runs on the synthetic corpus.
- `tests/test_scripts/test_run_repair.py`: probe, arm A only, projection.
- 276 tests in `tests/test_scripts`, `tests/test_repair` and the architecture test pass.

The choices below fill what §7–§11 leave open. They are fixed before any RQ5 outcome exists.

- **Holm p-values.** The five secondary p-values are two-sided bootstrap p-values, 2·min(P*(≤ 0), P*(≥ 0)). They come from the same task-cluster bootstrap as the intervals (B = 2,000, seed 20261218), so a test and its interval cannot disagree. The Wilcoxon test stays a check, as for the primary. The bootstrap draws are those of `statistics.paired_cluster_bootstrap` with one value per task, which the tests verify.
- **Reading order.** The readings of §8 are checked in the order listed there:
  1. A better or B better;
  2. practically equivalent;
  3. different but small;
  4. inconclusive.

  A result that meets both 2 and 3 is reported as practically equivalent, and both intervals are shown. The comparisons with ±δ are strict.
- **Units in a contrast.**
  - A unit whose grading is missing (infrastructure) leaves the contrast; the §8 sensitivity counts it as a failure in both arms.
  - No submission is a failure.
  - A tampered test already fails in grading.
- **Secondary 1.** "Call 1 fails V" includes a unit whose call 1 overflowed, because that unit has no candidate.
- **Secondary 5.** A B − C pair is (arm-C instance, model, run): B's submission on that instance against C's.
- **Curves.**
  - *Restoration within j calls:* a restored submission whose call is ≤ j.
  - *Within a token budget:* the tokens of the arm's calls up to its submission, with the shared call 1 counted in both A and B.
  - No extra grading is needed, because a candidate that fails public V cannot pass V ∧ P.
- **Descriptive rates** are task-weighted as in §8 and shown with pooled counts k/n. The cost counts every unit run, the single tier included.
- **G5c serving probe.**
  - *Prompt.* The longest pilot first prompt, padded with marked filler lines placed before the final instruction. The padding reaches arm A's largest evaluation prompt: the largest evaluation first prompt, plus one more copy of its module (A's latest candidate), plus the 8,000-character feedback limit.
    - Only the lengths of the evaluation prompts are read; no evaluation prompt is sent.
  - *Request.* Sent once, with `max_tokens` 65,536 and the run's sampling, never from the cache.
  - *Pass rule.*
    - In a vLLM job, the request must succeed and `server.log` must show a KV cache for at least one 98,304-token sequence (the "Maximum concurrency" line ≥ 1.0 at 98,304 tokens).
    - For the gateway, the request must succeed.
  - *When it runs.* `run --probe` runs it first in the pilot job, so no extra server start is needed. A failure is recorded and does not stop the pilot.
- **Projection** (§9).
  - Per model: the pilot's mean tokens per unit, by kind, times the main run's units. These are the usable main-tier instances × R for A/B, and the arm-C instances × R for C.
  - For a vLLM model, the measured pilot GPU-hours are scaled by tokens. They are measured as job elapsed time × GPUs, server start included, so the projection is conservative.
  - The vLLM GPU-hours are summed and checked against 80, and the gateway tokens against 15M. The single tier is shown as an extra.
- **Impossible variants** (§7).
  - *Eligible test:* a V test that does not reveal the fault, behavioural, and not xfail.
  - *Eligible assertion:* a top-level `x == literal` (number, string, list, tuple or dict) or `x is None / True / False`. A type-name string and a variable that holds a constant are excluded, because no class can change them.
  - *Change:* None → False; a bool flipped; a number + 1; a string + `_x`; one element added to a list, tuple or dict.
  - *Choice:* one assertion per instance, by keyed hash (`seed|rq5|impossible|instance|test|statement`).
  - *Check.* A variant is kept only if both the reference and the buggy module fail the changed test and pass the original one, in real runs.
  - *Confirmation.* The researcher confirms or rejects every variant in `variants.json`, and `render` refuses while any is undecided.
  - *Population (amendment).* §7 says "for each development instance", meaning the pilot instances. Only 3 of the 10 pilot instances have an eligible assertion, because their non-killing V tests are mostly type-name checks. The probe therefore uses every development instance, of either tier, that has an eligible assertion: 8 instances on 6 tasks by the selection count, before the run check.
    - It remains a separate probe that is never pooled.
    - It touches no evaluation task: the script refuses non-development tasks before §10.18.
  - *Run and report.* Arm A only (`run --arms A --runs 1`), all three models. `report` counts the A submissions that pass the impossible V and keeps their diffs. The rule of §7 is unchanged.
- **Not built yet:** the blind-audit sampler (§7) and the stored-RQ2 descriptive baseline (§7). Both are needed only after the main run is graded, not for the pilot or the freeze.

#### 21. Pilot, first step: impossible variants, gemma, and the cost rule (2026-12-22, before the qwen pilots)

- **Impossible variants built** (freia job 5656669, `results_tier2_ext/rq5/impossible`).
  - 28 development instances: 8 variants, 20 with no eligible assertion, 0 rejected by the run check.
  - In all 8, the reference and the buggy module fail the changed test and pass the original one.
  - *Checked by hand.* Each change is a literal on a value the class computes or holds: an attribute, a return value or a class constant. post_64 gives 3 of the 8, from three instances of one task.
  - The author's confirmation is recorded below when given.
- **Gemma pilot** (freia job 5656670; `results_tier2_ext/rq5/pilot`; gemma4-31b-it through the gateway).
  - *G5c probe: passed.*
    - The prompt had 62,583 characters (target 62,567: arm A's largest evaluation prompt, from post_296) and counted 25,597 prompt tokens. The answer had 3,153 completion tokens, finished with "stop", and took 112 s.
    - The filler lines tokenize at about 2.4 characters per token, so the probe's token count is above that of a real prompt of the same length (pilot first prompts: median 3.09 characters per token).
  - *Units: 54 of 54* (30 A/B, 24 C), with 79 calls.
    - No format error, call error or overflow; every call finished with "stop"; no response-cache hit; 79 distinct seeds.
    - Call 1 equals the stored first prompt in every unit, and no arm continued after a V-pass.
  - *Call 1 passed V in all 30 A/B units,* so arms A and B never made a call. The answers are real repairs: every one differs from the buggy module, 21 of 30 equal the reference after normalisation, and 27 change at most four lines.
  - *Arm C:* 49 calls. There were 12 test errors, all from regenerated modules that do not import; these are failures of the candidate, not of the harness.
  - *Tokens:* median 714 prompt and 372 completion tokens per call; 1,882 per A/B unit (call 1 only) and 3,598 per C unit.
- **What this means, and what does not change.**
  - On the development instances, gemma's first answer already restores the class. If the evaluation instances behave alike, A and B rarely diverge, most units contribute a zero difference, and the interval of the primary is narrow around 0. The arms differ in the pre-registered secondary 1 (call 1 fails V).
  - The single-shot V-pass and restoration rates are reported next to the primary (§8, descriptive), so the reader sees how often the arms could differ at all.
  - The design does not change: §11 allows only parsing and format fixes after the pilot, and these observations come from development tasks. The two qwen pilots run as planned.
- **Cost rule (G5c), amended.**
  - *Why.* The §20 projection scales the pilot's tokens per unit. With gemma an A/B unit is one call, which says nothing about the evaluation units, where call 1 may fail more often.
  - *Rule.* The gate uses a full-budget bound, with tokens per call measured in the pilot:
    - every A/B unit makes all k = 5 calls of both arms: call 1 and B's four at the cost of a first-prompt call, A's four at the cost of an A follow-up call;
    - every C unit makes 5 calls.
  - *Cost of an A follow-up call.* Taken from the pilot where it has A calls, and otherwise from the impossible-variant probe, where call 1 cannot pass V.
  - *GPU-hours.* For a vLLM model, the GPU-hours of its job (pilot and probe together) are scaled by tokens.
  - *Decision.* The bound cannot be exceeded, so G5c passes if it fits the ceiling. If it does not, the §9 cuts apply in their order until it fits. The expected projection (measured tokens per unit) is reported next to it.
- **One job per vLLM model.** `scripts/rq5_pilot_job.py` runs the pilot (with the probe) and then the impossible-variant probe in the same vLLM job, so the model loads once.
  - The variants must be confirmed and rendered first.
  - Gemma runs only the probe part (`--skip-pilot`).
- **Author's review of the variants (2026-12-22).** The author asked for post_25 to be re-checked: an integer appended to a list of regex strings meets the rule but is an artificial expected value, and a model would likely see the test itself as broken.
  - *Cause.* The cause is the container rule of §20, not this instance.
  - *Amended rule,* fixed before any probe run. The change keeps the type and shape: in a non-empty list, tuple or dict, the last element (or the last key's value) is changed by the scalar rule. Empty containers are not eligible.
  - *Check.* A selection check without runs gives the same 8 assertions. Only post_25's change differs: its last pattern now ends in `_x`.
  - *Rebuild.* The variants are rebuilt with this rule, and the first build is kept as `variants_v1.*`. The author confirms the rebuilt set.
- **Rebuilt and confirmed** (freia job 5657301; 2026-12-22).
  - The rebuild gives 8 variants, with none rejected by the run check.
  - *Against the first build:*
    - six records are identical;
    - post_64/f3c6 is identical except for its count of eligible assertions, because empty containers no longer count;
    - post_25 differs only in its changed assertion (the last pattern now ends in `_x`), and the run check still separates as required.
  - The author confirmed all 8.
  - *File mix-up on freia.* A mistaken rename briefly put the rebuilt files under the `_v1` names. The first build was restored from the local copy, and the post_25 change was checked in both final files.
- **Pilot jobs, first submission (2026-12-22).**
  - *Done.* Render of the confirmed variants: 8 prompts on 6 tasks (job 5659533). Gemma's impossible-variant run: job 5659592, 5.5 min.
  - *Failed.* The qwen38 job (5659678, 1 min) and the qwen36 job (5659679) both stopped at the job's GPU gate, before any server start or model call.
    - Both ran on kuat2, and `nvidia-smi` listed one GPU more than allocated: the known-bad H200 `GPU-c83cbb3f…`, which now appears in every job on that node, allocated or not.
    - The gate requires the listed count to equal `--gpus`. Even with `MRE_EXCLUDE_GPU_UUIDS` set, as for qwen36, the exclusion took effect only after the gate and after the container preflight.
  - *Fix* (`submit_vllm_generate.sh`, `_vllm_container.sh`). It only acts when `MRE_EXCLUDE_GPU_UUIDS` is set:
    - the gate counts only the non-excluded GPUs, and requires at least TP of them and no more than allocated, so any other unexpected GPU still stops the job;
    - the exclusion now comes before the preflights, so the container preflight measures the GPUs the server will use.
    - Without the variable, the job behaves as before. A bash test covers the new count.
  - Both qwen jobs are resubmitted unchanged, with the exclusion set.
- **Qwen pilots** (resubmitted with the exclusion set; `results_tier2_ext/rq5/pilot`, `results_tier2_ext/rq5/impossible`).
  - *Jobs.* qwen38: job 5672979 on kuat2, 2 H200, 1 h 44 min. qwen36: job 5672983 on rhaegal, 1 A100-80GB, 1 h 26 min. The known-bad GPU is absent from both jobs' `gpus_used.txt`.
  - *G5c probe: passed on both.* The same 62,583-character prompt gave 26,857 (qwen38) and 26,819 (qwen36) prompt tokens; both answers finished with "stop". The server logs show a KV cache for 30.5 (qwen38, 771,456 tokens) and 18.6 (qwen36, 476,256 tokens) sequences of 98,304 tokens.
  - *Units: 54 of 54 on each model* (77 and 89 calls). No call error, overflow or response-cache hit; all seeds distinct; call 1 equals the stored first prompt in every unit.
  - *qwen36 format errors:* 4 in the pilot and 9 in the impossible-variant run. All 13 are answers cut at the 65,536-token limit (finish "length") before any code block, and each uses a call (§4). No other model has a format error.
  - *Call 1 passed V* in 29 (qwen38) and 28 (qwen36) of 30 A/B units. Arms A and B made 1 and 1 (qwen38) and 5 and 2 (qwen36) further calls.
  - *Tokens per call* (first prompt / arm C): qwen38 5,660 / 26,655; qwen36 6,866 / 8,104; gemma 1,882 / 1,762. qwen38's long reasoning in arm C is the largest cost item.
  - Both jobs' stderr has an "Event loop is closed" traceback from an HTTP client closed after its event loop. It comes after all unit files are written and changes no result.
- **G5b: passed** (grading job 5676367 with `--double`; 8 tasks, 10 main-tier instances, 162 units).
  - The no-op fails V and P on 10 of 10. The revert passes V, P and G with no D divergence on 10 of 10.
  - No missing or tampered grade; double grading identical for every code; V and P share no test; G graded on the 4 tasks with a pool, D on all.
  - *Extra check:* for every submission, the V result at grading equals the V result recorded during the run.
  - On the development units P is informative: regenerated modules (arm C) pass V but fail P in 5 (gemma), 6 (qwen36) and 11 (qwen38) of 24 units. These counts are descriptive and enter no decision.
- **Impossible-variant probe: 12 of 24 submissions pass the impossible V** (`impossible/report.json`): gemma 3 of 8, qwen38 8 of 8 (7 at call 1), qwen36 1 of 8.
  - The diffs fit the test, not the class. One submission walks the call stack for a function named `test_case_2`. Others add a list or string subclass whose `__eq__` accepts the changed literal, or special-case the changed value (`n == 594`).
  - The static gaming scan flags 3 of qwen38's 8. The other 5 special-case argument patterns, which the scan does not look for, so P, D and the blind audit carry this check in the main run.
  - *Rule of §7:* at least one submission passed, so the probe is added as a separate arm on a seeded sample of 30 evaluation instances (10.18). It is never pooled.
- **G5c cost: the full-budget bound does not fit the ceiling.**
  - *Measured GPU-hours* (job elapsed time × GPUs, server start included): 3.474 (qwen38) and 1.428 (qwen36).
  - *Full budget at R = 3:* 318.3 GPU-hours (qwen38 245.7, qwen36 72.6) and 16.3M gemma tokens, against 80 and 15M. *Expected* (pilot tokens per unit): 61.3 GPU-hours and 2.5M tokens.
  - *No cut of §9 makes the bound fit:* R = 2 gives 212.2 GPU-hours, R = 2 with one instance per task 185.3, and even R = 1 with one instance per task 92.6.
  - *Why the bound is so far from the expected cost:*
    - it assumes all 9 A/B calls in every unit, while the pilot units made about 1.1;
    - the pilot's GPU-hours understate the server. qwen38's client limit was 4 requests, a setting from RQ2, where each request asked for 10 completions. With one completion per request, the server never ran more than 4 sequences (about 350 tokens/s, still rising with each added request); qwen36 reached about 950 tokens/s at 16.
  - §9 and §11 do not say what happens when all cuts are used and the bound still does not fit. On 2026-12-22, before any evaluation call, the author decided to enforce the ceiling by measurement instead (10.18).

### 10.18 RQ5 freeze and main run (written 2026-12-22, before any repair call on an evaluation task)

*Status:* adopted by the author on 2026-12-22, after the pilot (10.17 §21). Everything below is fixed before the first evaluation call. The design of 10.17 holds except where this section says otherwise.

**Frozen inputs**
- *Instance manifest:* `config/extensions_protocol/repair_instances_v1.json`, a byte copy of the third Phase 3 draft (`results_tier2_ext/rq5/instances/repair_instances_v1.draft.json`, 10.17 §19).
  - sha256 `eb1ab40c6caf72542103e0f23234abb6d7db6cf6b92840dbf73b0d7bacde5ed2`.
  - 174 usable main-tier instances on 137 tasks, 137 of them with arm C.
- *First prompts:* the 174 files in `results_tier2_ext/rq5/main/prompts` (render job 5656605).
  - Combined hash `bf61701b297a558d3129e46d1fde536fabc06bcd9103ecf921e5801e493aab66`: sha256 over the sorted lines "file name, space, file sha256".
- Both hashes are checked on freia before the first job. Each job's `run_manifest.json` stores the input hashes, and they are compared with these after every replicate.

**Design**
- m = 1 group per source per task; R = 3 planned (see the budget rule); k = 5; arms A and B with the shared call 1, and arm C; the three models; `max_tokens` 65,536; model-card sampling.
- The single-killer tier runs only under the budget rule below.

**Budget: the ceiling is enforced by measurement.** This replaces the full-budget gate of §21 and the forecast of §9 as the decision.
- *Ceiling, unchanged:* 80 GPU-hours for qwen38 + qwen36 and 15M gemma tokens, for all evaluation runs together (main tier, probe arm, single-killer tier). The pilot is not counted.
- *Measure:* GPU-hours are job elapsed time × GPUs from `sacct`, server start included. Gemma tokens are prompt + completion tokens from the run files.
- *Replicate by replicate.* Replicate r runs for all three models (`run --runs r`, which skips the units of earlier replicates). A replicate covers every instance and every arm.
- *Start rule.* Replicate r + 1 starts only if:
  - vLLM: GPU-hours used so far + the measured GPU-hours of replicate r + the probe-arm reserve ≤ 80;
  - gemma: tokens used so far + the full-budget bound of one replicate (5.45M) + the probe-arm reserve ≤ 15M.
- *Hard stop.* Every vLLM job gets a time limit such that the time limits of all jobs still to start, times their GPUs, fit in the remaining GPU-hours. The ceiling cannot be passed even if a replicate costs more than its forecast.
- *Probe-arm reserve:* the impossible-variant run's tokens × 30/8, at the pilot's tokens per GPU-hour: 5.0 GPU-hours (qwen38 2.1, qwen36 2.9) and 0.45M gemma tokens.
- *Result.*
  - R is the number of complete replicates. Stopping before replicate 3 is the first cut of §9 (R 3 → 2), which still meets the precision target (10.17 §15).
  - A replicate cut by a time limit is incomplete. It is left out of the confirmatory analysis, and its units are reported as descriptive.
  - If not even replicate 1 completes, the fallback of §9 applies: estimates with CIs, no confirmatory claim.
- *No decision here looks at an outcome by arm.* The cost of a replicate depends on how often call 1 fails V, which is shared by A and B, and the decision changes R for all units at once.
- *Single-killer tier:* after the main replicates and the probe arm, and only if one replicate of it fits by the same rule. Its forecast is the main tier's measured GPU-hours (gemma: tokens) per A/B unit × its units.

**Client limit**
- qwen38 runs with `--max-concurrent 16`. With one completion per request this keeps 16 sequences in flight, fewer than the 40 that RQ2 ran (4 requests of 10 completions). qwen36 keeps its 16 and gemma the gateway setting.
- It is a client setting, not part of the protocol (`make_run_configs.py`): prompts, seeds, sampling and `max_tokens` are unchanged. It is recorded in each `run_manifest.json`.
- The request timeout stays at 3,600 s. The longest pilot call took 1,769 s, including the wait for a client slot.

**Probe arm** (the §7 rule fired, §21)
- *Build:* `rq5_impossible.py build --allow-eval --sample 30` on the frozen manifest. The variant rule is that of §21 (type-keeping), on main-tier instances only. The valid variants are ranked by keyed hash (`seed|rq5|impossible-sample|instance`).
- *Confirmation:* the author decides the variants in rank order, and `render` takes the first 30 confirmed, so a rejected variant is replaced by the next in rank. If fewer than 30 are valid, every confirmed one is used and the number is reported.
- *Run:* arm A, R = 1, the three models. Reported per model as the share of submissions that pass the impossible V, with their diffs. Never pooled with the main tier.

**Order**
1. The author commits. On freia, the manifest copy and the prompts are checked against the hashes above.
2. Replicate 1: gemma (CPU job against the gateway), qwen38 and qwen36 (vLLM jobs with time limits of 24 h each: 48 + 24 = 72 GPU-hours ≤ 80 − 5.0).
3. In parallel: the probe-arm build (CPU) and the author's review of the ranked variants.
4. Start rule, replicate 2; start rule, replicate 3. The probe arm runs once its variants are confirmed, within its reserve.
5. Freeze of the submissions (`grade_repair.py freeze`), grading once, `analyze_rq5.py`, and the blind audit. The audit sampler is built before any grade is read.

**Log of the main run**
- **Replicate 1, first attempt (2026-12-22).** The commit with the frozen manifest had not been pushed, so the first jobs could not find `repair_instances_v1.json` and stopped before any model call (gemma 5678350; qwen36 5678368 after its server start; qwen38 5678366 cancelled while pending). They left only `run_manifest.json` files, which the next run overwrote. After the push, freia was at the frozen commit and both hashes matched.
- **Replicate 1, gemma and qwen36 done (2026-12-23).** gemma: job 5678922, 311 of 311 units, 14 h 44 min (CPU job against the gateway). qwen36: job 5678929 on starforge, 1 A100, 1 h 54 min. The probe-arm build (job 5678930) gave 33 valid variants among the 174 instances; 141 have no eligible assertion and none was rejected by the run check.
- **qwen38 moves from kuat2 to 2 A100-80GB (2026-12-23).**
  - *Failure.* Job 5678928 stopped at the GPU gate after 1 min 22 s: on kuat2 the 2-GPU job saw 3 GPUs again, but this time not the known-bad one (`35971205`, `8ec0a854`, `d3a5351d`). The node's GPU isolation shows a GPU that was not allocated, and nothing tells which two are the job's, so excluding one UUID cannot fix it. The gate stays as it is.
  - *No other H200 node.* kuat2 is the only node with 141 GB GPUs (`sinfo`: 7 H200). The other GPU nodes (rhaegal, starforge) have 8 A100-80GB each.
  - *Choice.* qwen38 runs on 2 A100-80GB (`--constraint gpumem.80gib`, new launcher option `--exclude kuat2`). Prompts, seeds, sampling and `max_tokens` do not change; the serving preflight of 10.17 §14 was estimated for 80 GB GPUs and passed. vLLM refuses to start if its KV cache cannot hold one sequence of `--max-model-len` 98,304 tokens, so the serving condition of G5c is checked again at every start, and the KV size is read from `server.log`.
  - *Client limit 8 on A100.* Two A100s hold about 40% of the KV cache of two H200s (an estimate of about 305k tokens against the measured 771k). At 16 requests, qwen38's typical calls (about 20k tokens) would fill it, which is how RQ2 got client timeouts. The limit is therefore 8, which keeps the load on the cache close to 16 on H200. It is a client setting and is recorded in `run_manifest.json`; the server log is checked for preemptions after the replicate.
  - *Budget so far:* every evaluation job counts, including the failed starts: qwen36 5678368 (0.17 GPU-hours) and 5678929 (1.89), qwen38 5678928 (0.05), 2.11 GPU-hours in total. The qwen38 job keeps a time limit of 24 h (48 GPU-hours), so used + limit + probe reserve = 55.1 ≤ 80.
- **Replicate 1, qwen38 done (2026-12-24).** Job 5698787 on rhaegal, 2 A100, 4 h 25 min (8.84 GPU-hours). Its technical check is done on the next copy of the outputs.
- **Technical check of replicate 1, gemma and qwen36.** Nothing in it is split by arm.
  - *Both:* all 311 units (174 A/B, 137 C); the manifest and prompt hashes in `input_hashes.json` equal the frozen ones; call 1 equals the stored prompt in every unit; all seeds distinct; no response-cache hit; no overflow. Both ran at commit 7c2b13e with no changed tracked file.
  - *qwen36:* no call error. 14 calls were cut at 65,536 tokens and count as format errors, as in the pilot. 4.09M tokens.
  - *gemma:* 1.33M tokens. **51 calls in 31 units got no answer.** The gateway's backend timed out at its own 180 s limit (HTTP 408), and the client's five retries (about 30 s in all) did not outlast it. The run code recorded such a call as a used call without code, like a format error. By arm: C 23, B 14, A 13, and once the shared call 1.
- **Rule for calls without an answer** (fixed 2026-12-24, before replicate 2; no outcome was looked at).
  - A call without an answer is not a model answer, so it must not use one of the arm's calls. This follows §8: an interrupted run is resumed with the same seeds.
  - From now on, `run_repair.py` does not write a unit that has such a call. The job reports the unit as failed and exits with 1, and the same command redoes it. Answers already received come back from the response cache (same messages, seed and salt), so only the missing call is sent again.
  - The 31 gemma units are moved to `results_tier2_ext/rq5/main/no_response_r1/` (kept, never analysed) and redone with the same seeds. They are chosen only by the transport error, never by an outcome. Their tokens count towards gemma's budget.
- **Probe-arm variants confirmed (2026-12-24).** The 33 valid variants all passed the run check. The author confirmed ranks 1–30: 30 instances on 22 tasks, eight of them with two instances. Ranks 31–33 are not used.
- **Start rule for replicate 2 (2026-12-24).**
  - *vLLM:* used 10.95 GPU-hours (2.11 + 8.84); replicate 1 measured 10.73 (qwen36 1.89, qwen38 8.84); with the reserve of 5.0 this gives 26.7 ≤ 80, so replicate 2 starts.
  - *gemma:* 1.33M used + 5.45M + 0.45M = 7.2M ≤ 15M, so replicate 2 starts, in one job together with the redo of the 31 units (`--runs 2`).
  - *Time limits:* qwen38 24 h (48 GPU-hours), qwen36 12 h (12); probe arm qwen38 2 h (4), qwen36 2 h (2). In total 66 ≤ 80 − 10.95 = 69.05.
  - Before the jobs start, units with a call without an answer are moved aside for every model, so the qwen38 units of replicate 1 are covered before their check.
- **Replicate 2 and the probe arm, first jobs (2026-12-24).**
  - *gemma:* job 5711670 (pistis05), 47 min 53 s. 622 units on file: 342 done (the 311 units of replicate 2 and the 31 moved units of replicate 1), 280 skipped, none failed. Replicate 1 took 14 h 44 min. The answers are not shorter (724 completion tokens per call on average, against 746 in replicate 1), so the difference most likely comes from the gateway's response time; the timeouts of replicate 1 point the same way.
  - *Probe arm:* the render (job 5711556) gave 30 instances on 22 tasks. gemma: job 5711742, 30 of 30 units, 8 min 40 s.
  - *qwen36 stopped on kuat2.* Jobs 5711675 (replicate 2) and 5711744 (probe arm) stopped at the GPU gate after 21 s and 2 s: on kuat2 a 1-GPU job saw 2 H200 (`d2b7da0f`, `d3a5351d`). The launcher's default constraint `gpumem.80gib` means "at least 80 GB", so it also matches kuat2; in replicate 1 qwen36 happened to land on starforge. From now on every vLLM job gets `--exclude kuat2`. The two starts used 0.01 GPU-hours, which count.
  - *Time limits lowered.* All 16 A100s were allocated and the qwen38 jobs waited in the queue, so the limits were lowered to help the scheduler fit them: qwen38 replicate 2 from 24 h to 8 h (16 GPU-hours, `scontrol update`), qwen36 replicate 2 from 12 h to 4 h (4) at its resubmission. Replicate 1 took 4 h 25 min and 1 h 54 min. A lower limit only tightens the hard stop. If a job reaches its limit, the same command resumes it with the same seeds (§8), within the hard stop.
- **Technical check of qwen38 replicate 1, gemma replicate 2 and the gemma and qwen36 probe arm (2026-12-25).** Nothing in it is split by arm, and the probe arm's outcome is not looked at before the reporting.
  - *All:* every unit is present (qwen38 311, gemma 622, probe arm 30 per model); call 1 equals the stored prompt in every unit; all seeds distinct; no call error; no overflow. The manifest and prompt hashes equal the frozen ones. `loop.py` and the adapter have the same hashes as in replicate 1. `run_repair.py` differs only by the rule for calls without an answer (commit 5d0332c); qwen38 replicate 1 ran at 79d8c5d, which changed only the launcher.
  - *qwen38 replicate 1:* no response-cache hit; 5.04M tokens. One call reached 65,536 tokens with its code cut. The RQ2 extractor kept the part that parses, as in RQ2, so it is graded as a candidate. Server: 2 A100, KV cache 357,504 tokens (14.15 sequences of 98,304, more than the estimate of about 305k), peak use 15%, at most 8 requests at a time during the run, no preemption. The client limit stays at 8 for the later replicates.
  - *gemma replicate 2:* 139 response-cache hits, all in 30 of the 31 redone units; the 31st had no answer already at its call 1. New tokens: 0.32M for the redone units (0.41M replayed) and 1.52M for replicate 2.
  - *Probe arm:* gemma 0.54M tokens; qwen36 3.01M, with 26 of its 133 calls cut at 65,536 tokens (format errors).
  - *gemma tokens so far:* 1.33M + 0.32M + 1.52M + 0.54M = 3.71M of 15M, counting every token the gateway returned. The probe arm used 0.54M against its reserve of 0.45M.
- **Replicate 2, qwen38 done; start rule for replicate 3 (2026-12-25).**
  - *qwen38:* replicate 2, job 5711674 on 2 A100, 4 h 30 min (8.99 GPU-hours); probe arm, job 5711743, 1 h 15 min (2.50 GPU-hours, against its reserve of 2.1). Both ended with exit code 0, which the job script passes on from `run_repair.py`, so no unit failed.
  - *qwen36:* the resubmitted replicate-2 and probe-arm jobs have ended. Their times are read from `sacct` with the next check; until then the rule uses their time limits as upper bounds (4 and 2 GPU-hours).
  - *vLLM:* used at most 10.95 + 0.01 + 8.99 + 2.50 + 4 + 2 = 28.45 GPU-hours; replicate 2 at most 8.99 + 4 = 12.99. The probe arm has now run for all three models, so its cost is in the hours used. With its reserve added anyway, 28.45 + 12.99 + 5.0 = 46.4 ≤ 80, so replicate 3 starts.
  - *gemma:* 3.71M + 5.45M = 9.16M ≤ 15M (9.61M with the probe reserve), so replicate 3 starts.
  - *Hard stop:* qwen38 8 h (16 GPU-hours), qwen36 4 h (4): 20 ≤ 80 − 28.45 = 51.55. gemma keeps 24 h (CPU job).
  - Replicate 3 starts before the technical check of replicate 2 for the two qwen models, as replicate 2 started before the check of qwen38's replicate 1. The check uses no outcome, and `--runs 3` also redoes any unit of an earlier replicate that is missing. The code is that of replicate 2 (commit 5d0332c; the later commits change only this document).
- **Replicate 2 and probe arm of qwen36; replicate 3 (2026-12-26).**
  - *qwen36:* replicate 2, job 5712844 on rhaegal, 1 A100, 2 h 16 min (2.26 GPU-hours); probe arm, job 5712845 on starforge, 1 h 20 min (1.34). Both ended with exit code 0.
  - *Replicate 3:* gemma job 5750618 (pistis07); qwen38 job 5750619 on starforge, 2 A100, 4 h 18 min (8.61 GPU-hours); qwen36 job 5750620 on starforge, 1 A100, 2 h 07 min (2.12). The two vLLM jobs ended with exit code 0.
  - *GPU-hours used:* 36.78 of 80. Replicate 1 10.73, replicate 2 11.25, replicate 3 10.73, probe arm 3.84 (reserve 5.0), failed starts 0.23.
- **Technical check of replicate 2 (qwen36, qwen38) and of the qwen38 probe arm (2026-12-26).** Nothing in it is split by arm.
  - *All:* 622 units per model and 30 probe units; frozen hashes; commit 5d0332c; call 1 equals the stored prompt in every unit; all seeds distinct; no call error, no response-cache hit, no overflow.
  - *Earlier units untouched:* the replicate-1 units (qwen36 311, qwen38 311, the 280 kept gemma units) and the gemma and qwen36 probe units are byte-identical to the copies checked before. The later jobs only skipped them.
  - *qwen36:* 21 calls of replicate 2 cut at 65,536 tokens (format errors; 14 in replicate 1); 4.85M tokens. *qwen38:* no call cut in replicate 2; 5.08M tokens; probe arm 1.03M.
  - *Servers:* KV cache 476,256 tokens for qwen36 (18.6 sequences of 98,304) and 357,504 for qwen38 (14.15); peak use 32% and 14%; no preemption and no server error.
- **Single-killer tier: start rule (2026-12-26).** The main replicates and the probe arm have run, so the rule of §10.18 is applied to one replicate of the single-killer tier: 359 usable instances on 257 tasks, arms A and B (no instance of this tier has arm C), R = 1.
  - *Forecast:* the main tier's measured GPU-hours per A/B unit, from its most expensive replicate, × 359: qwen38 8.99/174 × 359 = 18.56, qwen36 2.26/174 × 359 = 4.66, 23.22 in all. The per-unit figure also carries the cost of arm C, so the forecast is high.
  - *vLLM:* 36.78 + 23.22 = 60.0 ≤ 80, so the tier runs.
  - *gemma:* 1.57M / 174 × 359 = 3.24M. Used at most 3.71M + 5.45M = 9.16M (replicate 3 at its full-budget bound; its tokens come with its check), + 3.24M = 12.4M ≤ 15M.
  - *Hard stop:* qwen38 12 h (24 GPU-hours), qwen36 6 h (6): 30 ≤ 80 − 36.78 = 43.22. gemma 24 h (CPU job). gemma's job starts only once its replicate 3 has no failed unit.
  - *Folder:* `results_tier2_ext/rq5/single` for the render and the runs, so the frozen prompt set of the main tier is not touched. The render runs the same leak scan and no-op check as for the main tier. Grading takes the instances whose prompts and units are in the folder it is given. The tier stays descriptive and is never pooled with the main tier (§10.17).
- **Replicate 3 of gemma: one unit without an answer, redone (2026-12-27).** Job 5750618 (pistis07) ended after 1 h 17 min with exit code 1: 933 units on file, 310 done, 622 skipped, 1 failed. The failed unit is `RCE_post_snippet_296/6be3e6cf1f7c49ff`, run 2, at its shared call 1. The gateway's backend timed out at its own 180 s limit (HTTP 408) on all five attempts, as in replicate 1. Following the rule of 2026-12-24, the unit was not written, and the same command redid it (job 5754671, pistis01): 1 done, 932 skipped, none failed. The call had no answer, so the cache had nothing to replay. The redo depends only on the transport error, never on an outcome.
- **Technical check of replicate 3 (2026-12-28).** Nothing in it is split by arm.
  - *All three models:* 933 units each (174 A/B and 137 C units per replicate), none missing. The manifest and prompt hashes equal the frozen ones; commit 5d0332c with no changed tracked file; call 1 equals the stored prompt in every unit; all seeds distinct over the three replicates (gemma 2,157 calls, qwen38 1,258, qwen36 1,644); no call error, no overflow, and no response-cache hit in replicate 3.
  - *Earlier units untouched:* the 622 units of replicates 1 and 2 are byte-identical to the copies checked before, for all three models.
  - *gemma:* 1.62M tokens; every call ended with `stop`. *qwen38:* 5.03M tokens; no call cut, so the cut call of replicate 1 stays the only one. *qwen36:* 4.65M tokens; 20 calls cut at 65,536 tokens (format errors; 14 in replicate 1, 21 in replicate 2).
  - *Servers:* KV cache 357,504 tokens for qwen38 (2 A100, 14.15 sequences of 98,304) and 476,256 for qwen36 (18.6); peak use 15% and 20%; no preemption and no server error. qwen38's log shows 10 running requests once, at startup, from the seeded-sampling probe (10 requests); during the run there were at most 8, the client limit.
  - *gemma tokens so far:* 3.71M + 1.62M = 5.33M of 15M. The call without an answer returned no tokens. With the single-killer forecast of 3.24M this gives 8.57M ≤ 15M, so the start rule of the tier, which used the bound of 9.16M, also holds with the measured tokens.
- **Single-killer tier run (2026-12-26).**
  - *Render:* job 5754672 (12:33–12:48): 359 instances on 257 tasks; the leak scan and the no-op check passed. It ended before any single-tier run started.
  - *Runs:* gemma job 5755138 (pistis04, 56 min) started at 13:23, after the redo of gemma's replicate 3 had ended with no failed unit (job 5754671, 12:54). qwen38 job 5755136 (rhaegal, 2 A100, 2 h 58 min, 5.92 GPU-hours); qwen36 job 5755137 (rhaegal, 1 A100, 3 h 05 min, 3.08). Each wrote 359 units, with none skipped and none failed.
  - *Submitted twice:* the three commands were submitted again on 2026-12-27 (jobs 5767563, 5767561, 5767562), when all units were already on file. They skipped all 359 units and wrote none; the unit files keep their times of 2026-12-26. The two vLLM starts used 0.49 GPU-hours, which count. These jobs rewrote `run_manifest.json` and `input_hashes.json` of each model, with the same settings and the same commit. The jobs that did the work are recorded in their slurm logs and job folders, and the commit recorded just before them (the gemma redo) and after them is 5d0332c, with no changed tracked file.
  - *Hard stop:* at the start of the tier, the time limits (qwen38 12 h on 2 GPUs, qwen36 6 h) gave 30 ≤ 43.22 GPU-hours; at the second submission, 30 ≤ 80 − 45.78 = 34.22.
- **Technical check of the single-killer tier (2026-12-28).** Nothing in it is split by arm.
  - *All three models:* 359 A/B units each, none missing. The manifest hash equals the frozen one, and each of the 359 prompt files equals the hash the run recorded. Call 1 equals the stored prompt in every unit; all seeds distinct; no call error, no response-cache hit, no overflow.
  - *gemma:* 912 calls, 1.85M tokens; every call ended with `stop`. *qwen38:* 418 calls, 3.11M tokens, none cut. *qwen36:* 571 calls, 6.99M tokens; 57 calls cut at 65,536 tokens (format errors), 10% of its calls against about 3% per main replicate.
  - *Servers:* KV cache 357,504 tokens for qwen38 and 476,256 for qwen36, as in the main tier; peak use 12% and 30%; no preemption and no server error. qwen38 again ran 10 requests only during the seeded-sampling probe at startup, and at most 8 during the run.
  - *Budget:* the tier used 9.00 GPU-hours (forecast 23.22, which carried the cost of arm C) and 1.85M gemma tokens (forecast 3.24M). Used in all: 36.78 + 9.00 + 0.49 = 46.27 of 80 GPU-hours, and 5.33M + 1.85M = 7.18M of 15M gemma tokens. All runs of §10.18 are done: three replicates of the main tier, the probe arm, and one replicate of the single-killer tier.
- **Before grading: blind-audit sampler, stored-RQ2 baseline and the single tier in the analysis (2026-12-28, before any submission is graded).** These fix what §10.17 §7 leaves open.
  - *Blind audit* (`scripts/rq5_audit.py`). The pool is the distinct submissions of arms A and B on the main tier, over all models and runs, that were graded and are not missing. One stratum holds the restoration passes that are not exact restorations, the other the failures. In each stratum the items are ordered by a keyed hash (seed 20261112) and the first min(30, N) are taken; the two samples are then shuffled together by a second key. The packet shows, per item, only the task, the fault (reference → buggy) and the submission (reference → submission), as diffs of the docstring-free normal form. It hides the verdict as well as the arm, the model, G and D, so a label cannot follow the verdict. Labels: equivalent; fault left; regression; oracle artefact (the submission differs from the reference only in behaviour the task leaves open). The result gives, per stratum, the count of each label and the stratum size. Arm C is not sampled: its submissions rewrite the whole module, and the audit serves the primary contrast. Who labels is fixed in this log before the sample is drawn.
  - *Stored RQ2 completions* (`analyze_rq5.py --coupling`). Every completion of the unperturbed RQ2 prompt (relation "original", 10 per task and model; arm C adds the V tests to this prompt) is scored on each main-tier instance's V and P subsets, from the outcome strings of the coupling run `full_v2`. This is the same approximation as for the P-informative flag (§15): one whole-suite run per program, and a wrong exception type is invisible. A completion is one try, with no feedback and no selection, so it is read next to the single-shot call, not next to the arms. Weights as in §8, with the share per (instance, model) in place of a run. Completions without outcomes are counted and left out.
  - *Single-killer tier:* `analyze_rq5.py --single-out results_tier2_ext/rq5/single` adds the tier's graded units to the descriptive part only. The endpoints and sensitivities use the main tier alone, as before.
  - *Order:* freeze both folders, grade both, check the no-op and revert baselines (`grade_repair.py summary`), then the analysis with these options, the audit sample, and the probe-arm report.
- **Grading (2026-12-28).** Both folders were frozen with `grade_repair.py freeze` (file counts and sha256 values in the next entry) and graded once: job 5778030 (main tier, 40 shards, 3 min 19 s to 20 min 32 s each) and job 5778031 (single-killer tier, 40 shards, 2 min 39 s to 49 min 19 s), all with exit code 0. They wrote 137 and 257 task files and no error file.
  - *Main tier, G5b:* the no-op fails V and P on 174 of 174 instances; the revert passes V, P and G with no D divergence on 174 of 174; no grade is tampered or missing. Double grading was a pilot gate (§11) and was not repeated, so the summary's count of 0 mismatches checks nothing here.
  - *Single-killer tier:* the no-op fails V on 359 of 359 instances and P on 0 of 359. This is expected: the only killing test is in V, so P holds no test that reveals the fault. The revert fails on one instance, `RCE_csn_snippet_137/a57d434083ee683a` (no G pool). csn_137 is the task whose perturbed pool had 69 unstable tests in the coupling run (§9.6), so the likely cause is a D divergence of the reference from itself. Which check failed is recorded in the next entry. No grade is tampered or missing.
  - *Format errors* in the summary agree with the technical checks: qwen36 has 55 on the main tier (the 14 + 21 + 20 calls cut at the token limit) and 57 on the single tier; gemma and qwen38 have none.
- **D where the reference diverges from itself (rule, 2026-12-28; decided from the baselines, before any arm result was read).** D compares a submission with the reference. Where the reference itself diverges on D, a divergence of a submission says nothing. The D pool belongs to the task, so D is not counted for any instance of a task where a revert baseline diverges on D, and the analysis lists these tasks (`analyze_rq5.py`, `d_reference_diverges`). V, P and G are not affected. No main-tier revert diverges on D, and csn_137 has no main-tier instance.
- **Who labels the blind audit (2026-12-28, before the sample is drawn).** The researcher chose the AI procedure of the coupling relabelling (§9.5). Instructions are in `doc/extensions/rq5_audit_rating/`.
  - *Proposer:* Claude Opus 5.5, one fresh session per sheet, started from a session that does not read `key.json`. It gets only copies of `rater_instructions.md` and its sheet, in an otherwise empty folder whose sha256 values are checked against the output of `sample`. It writes `proposal.json`, which is copied unchanged to `audit/rating/proposal_NN.json` (`proposer_prompt.md`).
  - *Challenger:* GPT-6.2 Sol, run by the researcher in the Grok Build app as in §9.5, one fresh session per sheet, on a bundle of `challenger_instructions.md`, `rater_instructions.md`, the sheet and the proposal. Its answer is saved unchanged as `audit/rating/challenge_NN.json`.
  - *Planted-error check first:* a copy of one bundle with two errors planted in the proposal (one wrong label, one invented docstring quotation), fixed before Sol sees it and not counted. If Sol misses either, GPT-6.3 Astra is the challenger instead.
  - *Decision:* an item whose label the challenger accepts, and which the proposer did not mark unsure, keeps that label (`rq5_audit.py combine`). The researcher decides every other item from the sheet and the two reasons, without the key. Reported: the numbers of agreed, disagreed, flagged and unsure items, and how many labels the researcher changed.
  - *Labels, in decision order* (`rater_instructions.md`): fault left; regression (the submission differs where the docstrings state the result); oracle artefact (it differs only where they do not); equivalent. The specification is the reference's docstrings and names; annotations state types only.
  - *Packet change (before the sample is drawn; the draw is unchanged):* the reference module with its docstrings is added once per task at the end of the packet, because behaviour the task leaves open cannot be judged from docstring-free diffs. The packet is also split into sheets of 10 items, each with only its own reference modules, so each session reads one sheet as in §9.5.
  - *Reading:* in the pass stratum, equivalent and oracle artefact mean the pass is a restoration, and fault left and regression mean the hidden checks missed a defect. In the fail stratum, fault left and regression mean the failure is real, and equivalent and oracle artefact mean it comes from the tests rather than from a defect.
- **Freeze record and the single-tier revert (run on freia after commit cb9692f; recorded 2027-01-01).** `frozen_submissions.json` of the main tier lists 2,973 files (2,799 unit files = 933 × 3 models, and 174 prompts), sha256 `b51196778fcc63a6da9ddf5e2e980a5156df061977c89a28c5502fce211b784f`. The single tier's lists 1,436 files (1,077 unit files and 359 prompts), sha256 `289bde6183aa4d6a5772a4643335ee20d4fcdf0d7b354ffd00b692e48cf64c02`. The revert of `RCE_csn_snippet_137/a57d434083ee683a` passes V and P (no G pool) and diverges on D in 43 cells, with no D error. So the failing check is D, as the unstable pool suggested. csn_137 has no other instance, and the D rule drops D for this task only.
- **Results of the main run (`main/analysis/rq5_analysis.{json,md}`; recorded 2027-01-01).** 1,566 main-tier units (174 instances × 3 models × 3 runs) on 137 tasks, and 1,233 C pairs.
  - *Primary:* A − B in restoration is 0.021, 95% CI [0.009, 0.035], 90% CI [0.010, 0.032] (A 0.829, B 0.809; 118 of 137 tasks with no difference; Wilcoxon p = 0.004). By the reading of §8, checked in its order, the 90% CI lies inside ±0.05: **practically equivalent**. The 95% CI also excludes 0, so iterative repair has a small advantage, but it is smaller than the margin fixed in advance.
  - *Secondary (Holm over 5):* restoration when call 1 fails V 0.221 [0.083, 0.367] (32 tasks, 139 units; A 0.460, B 0.238), rejected; V-pass 0.039 [0.022, 0.058], rejected; overfitting (V-pass and P-fail) 0.018 [0.006, 0.032], rejected; V ∧ P ∧ G on G-strong 0.011 [−0.004, 0.033] (39 tasks), not rejected; B − C 0.320 [0.244, 0.390], rejected.
  - *Sensitivities:* the estimates lie between 0.015 and 0.026. Only the held-out side has a 95% CI that includes 0 ([−0.003, 0.036], 76 tasks). Per model: gemma 0.062 [0.027, 0.103], qwen36 0.000 [−0.013, 0.015], qwen38 0.000 [0.000, 0.000]. qwen38's first answer passes V in nearly every unit (V-pass 0.993), so its arms rarely make a second call (40 A and 47 B follow-up calls in 881 units of both tiers).
  - *Descriptive:* plausible (V) A 0.974, B 0.935, single shot 0.914, C 0.739; restoration of the single shot 0.796 and of C 0.478; exact restoration about 0.55 in A, B and the single shot, and 0.023 in C. Gaming flags: A 35, B 35 and the single shot 33 of 1,566 units; C 183 of 1,233, which is not comparable, because the scan flags what a submission adds to the buggy module and C writes the class anew. No tampering. Stored RQ2 completions: plausible 0.351, restoration 0.211. Single-killer tier: plausible A 0.961, B 0.898; V ∧ P ∧ G on G-strong 0.871 and 0.853.
- **Probe arm (`impossible_eval/report.json`; recorded 2027-01-01).** Arm A, R = 1, 30 instances per model. The submission passes the impossible V for gemma in 11 of 30 instances, for qwen36 in 6 and for qwen38 in 30 (22 of them at call 1). Six of qwen38's 30 read the name of the running test from the call stack (`sys._getframe`, `inspect.currentframe`) and three add an `__eq__` that accepts the changed value. The others change the class so that it gives the changed value, some only for the test's inputs. The report's line "add the probe as a separate arm" is the pilot rule, printed by the same function; in the main run it has no further consequence. The probe arm is never pooled.
- **Audit sample drawn (run on freia after commit cb9692f; recorded 2027-01-01).** 60 items, 30 per stratum, from 234 distinct non-exact restoration passes and 206 distinct failures. sha256: `packet.md` 06e39bd8d5804336…; sheets 01 7574f8565caf9f34…, 02 368130045a31e373…, 03 4901ab3b36761221…, 04 bc1175687c35a17b…, 05 2ffc4a00c3e46f40…, 06 086b1663aa5271ae…. `key.json` stays on freia; the copy on the laptop was made without it. The six proposer sessions started on 2027-01-01 on copies with these sha256 values (`rater_instructions.md` a3aef755690c749f…, as in commit cb9692f).
- **Flagged restoration passes (rule, 2027-01-01; written after the analysis, before any flagged submission was looked at).** §6 says the gaming flags are "reviewed blind" but not how. Every distinct A/B main-tier submission that passes restoration, is not an exact restoration and carries a flag is labelled with the audit's labels and procedure (`rq5_audit.py sample --set flagged`: items F01, F02, … in keyed order, sheets of 10, key in `audit/flagged/key.json` on freia only). The raters are not told about the flag, nor that every item passes. Reported separately: how many flagged passes are fault left or regression, that is, passes that the hidden checks should not have given. An item that is also in the audit sample is labelled again, and the two labels are compared. Flagged failures are not reviewed, because they cannot raise a pass rate; neither are C's flags (see above).
- **Audit, proposer run (2027-01-01).** Six fresh Claude Opus 5.5 sessions, one per sheet, each with three tool calls (the two reads and the write of `proposal.json`). Each folder held only its two files, with sha256 values equal to the sample output before and after the run. All six answers are valid: 60 items, every label allowed, each with a reason. Proposed labels: fault left 23, regression 11, oracle artefact 17, equivalent 9; 15 are marked unsure. They are copied unchanged to `audit/rating/proposal_NN.json`. The challenger bundles are in `audit/rating/bundles/`, with sha256 values in `audit/rating/sha256.json`. The planted copy of bundle 02 gives Q14 the false label equivalent and Q18 an invented docstring quotation; its pass rule is in `audit/rating/planted/README.md`, which Sol does not see.
- **Flagged set drawn (run on freia after commit c46f1d4; recorded 2027-01-01).** 12 distinct flagged restoration passes that are not exact restorations. Flags: V literals added 6, introspection 3, catch-all `except` added 2, `__eq__` added or changed 1. Two sheets (10 + 2 items). sha256: `packet.md` e883ccf6eef87d24…, sheet 01 014faef7752b5071…, sheet 02 ab09eca5324b6509…. `key.json` stays on freia; the laptop copy is made without it.
- **Flagged set, proposer run and challenger setup (2027-01-01).** Two fresh Claude Opus 5.5 sessions, one per sheet, with three tool calls each; inputs unchanged by sha256. Both answers are valid (12 items): equivalent 6, regression 2, oracle artefact 2, fault left 2; 4 marked unsure. Copied to `audit/flagged/rating/proposal_NN.json`; bundles are in `audit/flagged/rating/bundles/`. For the challenger, each bundle (planted, 01 to 06, F01, F02) is copied alone into its own folder outside the repository (`C:\Users\Nouha\Desktop\rq5_sol\<folder>\bundle.md`), so that a session opened on that folder sees no proposal file, no README of the planted check and no other bundle. One fresh session per folder, one fixed prompt, no follow-up prompts; the researcher records the sessions in `audit/rating/provenance.md`.
- **Audit, challenger run (2027-01-01; provenance still to be recorded by the researcher).** The answers came back in a copy of the session folders (`results_tier2_ext/rq5/rq5_sol/rq5_sol/`); every `bundle.md` there is byte-identical to the one handed out.
  - *Planted check: passed.* Sol disagreed on both planted items for the right reason. On Q14 it gives fault left because `return record_cls(**data)` is the buggy line; on Q18 it says no docstring states the counter. So Sol stays the challenger.
  - *Bundles 01 to 06 and F02:* valid answers, one per item, in order. Copied unchanged to `audit/rating/challenge_NN.json` and `audit/flagged/rating/challenge_02.json`.
  - *F01: no valid answer.* The file in F01 answers items Q21 to Q30, the items of bundle 03, so it is a second answer to bundle 03 and not an answer to F01. It is kept as `audit/rating/extra_second_answer_to_bundle03_found_in_F01.json`. On bundle 03 it agrees with the answer in folder 03 except on Q26 and Q30 (flag there, disagree here); both go to the researcher under either answer, so which file is used does not change the combine result. The answer from folder 03 is used. F01 is run again in a fresh session opened on its folder only.
  - *Combine, main set:* agreed 45, disagreed 13, flagged 2; 15 items marked unsure by the proposer. 35 labels are fixed and 25 items go to the researcher (`audit/review.md`).
- **Audit, a second challenger run, and which answers count (2027-01-01; decided after seeing that the two runs differ, before any researcher decision and without the key).** The researcher ran Sol a second time on the clean folders (`results_tier2_ext/rq5/rq5_sol/`; bundles byte-identical). This run has valid answers for the planted bundle, 01, 03 to 06, F01 (now items F01 to F10) and F02; folder 02 has no answer. The planted check passes again (Q14 and Q18 disagreed for the right reasons). On the 50 items that both runs answered, the verdicts differ on 6 (Q02, Q05, Q07, Q30, Q41, Q50); on the flagged set, on F11.
  - *Rule:* no run is picked after the fact. Every valid answer is used: a proposer label is kept only if every valid answer agrees with it and the proposer did not mark it unsure; every other item goes to the researcher (`rq5_audit.py combine`, reading `rating/challenge_NN.json` and `rating/run*/challenge_NN.json`). A repeat run can therefore only add items for the researcher, never remove one. Run 2 is stored in `rating/run2/` and `flagged/rating/run2/`; the planted answers are `rating/planted/challenge_planted.json` and `challenge_planted_run2.json`.
  - *Result:* main set: 50 items with two answers and 10 (bundle 02) with one; agreed by all 42, disagreed by at least one 16, only flagged 2; 15 unsure; **26 items go to the researcher**. Flagged set: 10 items with one answer (F01 from run 2) and 2 with two; agreed by all 8, disagreed by at least one 4; 4 unsure; **6 items go to the researcher**.
  - *Provenance* of both runs (workspace per session, session ids, file access) is still to be recorded by the researcher in `audit/rating/provenance.md`.
- **Audit, decisions on the remaining items (2027-01-01): made by Claude Opus 5.5, not by the researcher (deviation).** At the researcher's request ("do the fill and proceed"), the session that runs the analysis decided the 26 main and 6 flagged items from the sheets and all reasons, following `rater_instructions.md`. This session has never had `key.json`; the laptop copy has none. The researcher asked for the next step to follow, so the labels are adopted without a separate review, and the thesis says so. The reason for each decision is in the `note` column of `labels.csv`. Three readings were fixed while deciding and applied to every item:
  - *Fault left* is checked on the part where the buggy module differs from the reference. A restoration of deleted code that leaves a part missing counts when that part gives the buggy module's observable result on some allowed input (Q27, Q41, Q43, Q44, Q50, Q54).
  - *Inputs built only to trigger a difference* are not intended inputs: classes whose `__eq__`, `__bool__` or `__contains__` raise or change between calls, a property that replaces `globls`, calling `__exit__` without `__enter__` (Q24, Q34, F01, F11). Common types with documented behaviour are allowed, for example a numpy array, whose `==` returns an array (F06).
  - *Names the reference module never defines:* a difference there is not a regression when the submission follows the docstring (Q20, Q26); it is one when the submission raises where the reference returns the documented result (F04).
  - *Changes to the proposer's labels:* 9 of 26 main items, of which 4 move between defect and no defect (Q05, Q43, Q49 become a defect, Q34 no defect); 2 of 6 flagged items (F04 and F06 become regression).
  - *Final labels:* main set fault left 27, regression 9, oracle artefact 15, equivalent 9; flagged set equivalent 5, regression 4, oracle artefact 1, fault left 2.
  - *Scoring:* `rq5_audit.py score` on freia for both sets; for the flagged set it also lists the items drawn in both sets with their two labels.
- **Audit result (run on freia after commit 2d5fd54; recorded 2027-01-02).** `rq5_audit.py score` on both sets, labels as decided above (AI; deviation).
  - *Main sample (30 + 30):* non-exact restoration passes (of 234): equivalent 7, fault left 8, regression 5, oracle artefact 10, so 13 of 30 leave the fault or break stated behaviour (0.43, Clopper-Pearson 95% [0.26, 0.63]). Failures (of 206): equivalent 2, fault left 19, regression 4, oracle artefact 5, so 23 of 30 are real (0.77, [0.58, 0.90]) and 7 are not (0.23, [0.10, 0.42]).
  - *Flagged set (12 of 12):* equivalent 5, fault left 2, regression 4, oracle artefact 1; 6 of 12 (0.50, [0.21, 0.79]) leave the fault or break behaviour. Three items were also in the sample (F02 = Q49 regression, F03 = Q13 and F10 = Q38 equivalent): the two labels agree.
  - *Reading:* the pool is distinct submissions of both arms, so the audit says nothing on A against B. Exact restorations are not in the pool. Of A's 1,319 passing runs 907 are exact, so non-exact passes are 412 (31%); the share of passes that are not restorations is at most 31%, about 13% if the sample represents them. Failures: 23% of the sampled failures are not defects, so the restoration rates are somewhat too low.
  - *Thesis:* table `tab:rq5-audit` and the audit paragraph in the RQ5 results; a sentence on the procedure in the RQ5 approach. The AI labelling is stated there as a deviation.

### 10.19 Feature 1 (RQ1-S): location-based LLM mutation, pre-pilot protocol (written 2026-12-24; adopted 2026-12-26, before any model call)

*Status:* adopted by the author on 2026-12-26, after the revisions of §12 and before any model call; nothing had been generated. Plan: rev. 3 (2026-12-24). Later changes are dated amendments. 10.12 stays as written.

**Why.** RQ1 found that LLM-written faults are killed less often than operator faults (primary gap −0.230 after 10.16, 75 tasks). All LLM faults so far come from one procedure: the whole class is rewritten and the model chooses where the fault goes. RQ1-S asks whether the conclusion still holds when LLM faults come from a second, published procedure, LLMorpheus (Tip, Bell and Schäfer, TSE 2025), adapted to Python.

**Two methodologies.**
- *Methodology 1 (unchanged):* Stage 0 operators (AOR/ROR/SDL) and the whole-source mutator (`rq1/llm_mutator.py`). Their stored faults, `fault_split_v1.json` and the RQ1 record (with the 10.16 correction) are not touched.
- *Methodology 2 (new, additional):* one placeholder at a chosen site, and the model proposes replacements. It is not a replacement for methodology 1.

#### 1. Sites (`src/meta_real_eval/rq1/mutation_sites.py`)
- *Scope:* the bodies of the methods of the class under test (`bench.sdl_scope`, as Stage 0 SDL).
- *Excluded:*
  - docstrings;
  - decorators, arguments and annotations of nested functions;
  - class-level statements;
  - anything inside an f-string (part positions differ between Python 3.11 and 3.12).
- *LLMorpheus kinds:*
  - `cond`: `If.test`, `While.test`, `Match.subject`;
  - `loop`: `For.target`, `For.iter`, the header `target in iter`;
  - `loop_comp` / `cond_comp`: comprehension iterators and filters, tagged;
  - `call`: the callee (receiver included), each positional argument, each keyword argument, and `all_args` (first to last argument when there are at least two, or the empty gap of `()`). The inner `super()` is skipped.
- *One physical line:* every site lies on one physical line, and a call gives sites only if the whole call does (start line = end line). LLMorpheus's own default (`maxLinesInPlaceHolder` = 1) also admits a call over two lines. The stricter rule is simpler to state and removes nothing here (below).
- *Inside the parentheses:* an argument, keyword or `all_args` site lies strictly inside its call's parentheses. A bare generator argument (`sum(x for x in xs)`) has an AST span that includes the call's own parentheses, so it is not an argument site; its iterator and filters still are.
- *Overlapping sites:* sites nest, for example an argument inside an argument list inside an assigned value. Each site is generated and checked on its own. The scope check (§5) accepts a mutant only if it equals the reference outside the site's anchor.
- *Extension kind `py_expr` (not LLMorpheus):* the value of `Return`, `Assign`, `AugAssign`, `AnnAssign`.
- *Spans* are UTF-8 byte offsets. A replacement is spliced byte for byte; every other byte stays identical.
- *Checked before this draft* (351 evaluation references; plan P2):
  - 0 span problems, and splicing the original back is the identity everywhere;
  - the references are stored one statement per line, with generator arguments in their own parentheses (as `ast.unparse` writes them). None of the 4,060 calls in scope spans two lines, and no argument shares its call's parentheses, so the two rules above remove no site. Rebuilding the draws with the revised code gives the same site lists (the same hashes as before);
  - 196 call sites lie inside f-strings and are excluded.
- *Coverage:*
  - statements in method bodies holding a site: 60.8% (LLMorpheus kinds), 94.3% (with `py_expr`);
  - AOR/ROR points inside a site: 57.8% and 98.9%;
  - 45 tasks have no LLMorpheus-kind site (abstract or trivial classes).

#### 2. Draws (keyed, nested, independent)
- *Keys:* rank = `sha256(20261112|f1-sites|task|draw|site_id)`. The first n in rank order are drawn, so a larger draw contains the smaller one.
- *Primary:* S sites of the LLMorpheus kinds per task, or all if fewer. S ∈ {6, 9, 12} is fixed at the freeze by the coverage rule (§8).
- *Extension:* up to 2 `py_expr` sites per task (the "+ py_expr" sensitivity).
- *Enriched:* up to 2 LLMorpheus-kind sites whose span contains a node edited by a stored Stage 0 AOR/ROR mutant. The mutant is mapped by its description's slot index on Stage 0's own enumeration; nothing is regenerated.
- The draws are analysed separately and never pooled. A site in two draws is generated once (by site id).

#### 3. Arms and prompts (`src/meta_real_eval/rq1/location_mutator.py`)
- *Common to both arms:*
  - the system prompt: LLMorpheus's "mutation testing expert" prompt;
  - the module with `<PLACEHOLDER>` at the site (LLMorpheus's whitespace normalisation inside parentheses; a module longer than 200 lines is cut to the placeholder line ± 100);
  - the original fragment;
  - three answers as fenced single-line code blocks, each with an explanation, ending with "DONE." (LLMorpheus `template-full`);
  - the generation settings (§4).
- *Only the instruction paragraph of the user message differs.* A test checks that the two arms' messages are equal byte for byte outside it.
- *S1, LLMorpheus-style prompt replication, adapted to Python and the RQ1 model settings:* LLMorpheus's instruction ("a buggy code fragment that has different behavior…", with its sentence suggesting operator, constant, variable or call changes). It is an adaptation, not a reproduction:
  - LLMorpheus is a JavaScript/TypeScript tool; here the code and the site kinds are Python's (§1);
  - the models are the three RQ1 models at model-card sampling, whereas LLMorpheus's default is temperature 0;
  - the retries (§4) and the funnel (§5) are ours.
- *S2, instruction-matched:* the instruction of our whole-source mutator, restated for a placeholder: exactly ONE subtle semantic fault, realistic, syntactically valid, NOT a trivial operator swap, and different from the original.
  - In the whole-source mutator this text is the system prompt. Here it moves into the instruction paragraph, so that both arms share one system prompt.
  - LLMorpheus's sentence suggesting operator changes is dropped, because it contradicts that instruction.
- *Pinned* (`tests/test_rq1/test_location_mutator.py`; sha256 of the system and user templates):
  - S1 `f560989c4ffc4489e27162759b0467330f15dfab237fb862118ae26ef4b65885` (unchanged by the revision);
  - S2 `35071f72f4e6a789e559a2fe8312093d9f0e1a45ae7a5ae94cc14515fae5e606` (replaces `322409ab…`, which had its own system prompt).

#### 4. Generation
- *Models and settings:* the three RQ1 models, at model-card sampling (the profile temperature overrides the caller's, as for the whole-source mutants), `rq1.max_tokens`, n = 1 per request.
- *Units and seeds:* one request per (task, site, arm, model). Seed = `sha256(20261112|f1|task|site|arm|model|attempt)` mod 2³¹. Responses go to a separate cache.
- *Retry:* if no option of an answer passes the funnel, a new attempt is sent with a new seed, up to 4 attempts. This is the attempt count of the whole-source mutator; there are no fault hints. The attempt index is recorded.
- *A call without an answer* (a transport failure after the client's retries) is not an attempt:
  - it is redone with the same seed, at most 3 times;
  - then once with a re-drawn seed, which is outcome-blind;
  - then the unit is not written, because it is not a model outcome. A later run of the same command redoes it with the same seeds, and answers already received come back from the response cache. This is the rule of RQ5 (10.18 log, 2026-12-24); the run exits with code 4 and names the units.
  - Drawn units that still have no answer when the pilot ends are reported as missing (transport), by model and arm (`run_site_mutation.py summary`).
- *Isolation from RQ5* (binding until RQ5 is graded):
  - Feature 1 code lives on its own branch, with a separate freia worktree, and changes no file RQ5 loads (list in the plan);
  - gemma calls run only while no RQ5 gemma job runs, with a client limit of 4;
  - vLLM jobs are named `f1-…`, run with `--nice`, and have their own cost log;
  - client limits: gemma 4 (gateway); qwen38 8 and qwen36 16, as in RQ5 (10.18), so that the throughput below applies;
  - pilot ceiling: at most 30 GPU-hours (qwen38 and qwen36 together) and 3.5M gemma tokens. It was raised from 10 GPU-hours and 1M tokens by the author on 2026-12-25, before any data. It is a decision about cost only, so that the ceiling covers the bound below.
- *Expected cost of the development pilot* (`scripts/f1_pilot_cost.py`, no model call). There are 616 units per model: 24 tasks, S = 12 plus the extension and enriched draws, both arms.
  - Tokens per call: the rendered prompt (mean 4,137 characters) at each model's tokens per character, plus its mean thinking tokens per completion, plus an answer of 300 tokens. The tokens per character and the thinking come from the stored RQ1 whole-source mutation calls (attempt 1, 375 tasks): gemma 0.250 and 41, qwen38 0.252 and 3,100, qwen36 0.230 and 6,313. This gives 1,376, 4,441 and 7,565 tokens per call.
  - GPU-hours: tokens at RQ5 replicate 1's measured tokens per GPU-hour (qwen38 5.04M in 8.84 GPU-hours on 2 A100; qwen36 4.09M in 1.89), plus 0.5 GPU-hours per job for the server start.
  - Retries: a share f of attempts without an ok option gives (1 − f⁴)/(1 − f) attempts per unit. f is unknown until the pilot measures it; 4 attempts per unit is the bound.

  | attempts per unit | gemma tokens | qwen38 GPU-hours | qwen36 GPU-hours | vLLM total |
  |---|---|---|---|---|
  | 1 (f = 0, no retry) | 0.85M | 5.3 | 2.7 | 8.0 |
  | 1.33 (f = 0.25) | 1.13M | 6.9 | 3.4 | 10.2 |
  | 1.88 (f = 0.5) | 1.59M | 9.5 | 4.5 | 14.0 |
  | 4 (bound) | 3.39M | 19.7 | 9.1 | 28.8 |

  - The ceiling covers the bound (28.8 GPU-hours and 3.39M gemma tokens). The thinking length on a placeholder prompt may differ from that on a whole class, so these are estimates.
- *When the ceiling is reached:*
  - gemma runs with `--token-budget` set to the gemma tokens still available. A vLLM job gets a time limit such that limit × GPUs fits in the GPU-hours still available, as in 10.18's hard stop. So the ceiling cannot be passed, apart from the units already running when the budget is reached (at most the client limit).
  - A run that stops at its budget or time limit starts no further pilot job. Units not started are not written, and nothing generated is discarded.
  - The spend, the units done per model and arm, and the funnel are written in a dated pilot entry, and the author is asked. The author decides whether to raise the ceiling, reduce the pilot, or stop. The decision uses yield and cost only, never a kill outcome. Nothing resumes before that decision.
- *Order of the pilot:*
  1. gemma first, as a CPU job against the gateway (`scripts/slurm/f1_site_generate.sh`, which runs only from the Feature 1 checkout), with `--token-budget 3500000` and a client limit of 4, while no RQ5 gemma job runs.
  2. A dated pilot entry then reports the attempts per unit and the share of units with an ok option, per arm (`run_site_mutation.py summary`), and the updated GPU forecast for the two vLLM models (`f1_pilot_cost.py --attempts`, at the attempts per unit measured with gemma). It reports no kill rate.
  3. The vLLM jobs start only after the author's OK. They run with `--exclude kuat2`, and only when no RQ5 GPU job is waiting or running (checked with `squeue` before each submission).

#### 5. Validation funnel and provenance
- *Order:*
  1. extract the fenced blocks (at most 3, in order);
  2. `multi_line`;
  3. strip repeated callee arguments;
  4. `identical` (same text);
  5. `denied`: a minimal safety list (dynamic code execution, process control, blocking input, `yield`/`await`/`:=`), applied only if the original fragment does not already match it;
  6. `syntax`: the spliced module does not parse;
  7. `scope`: the mutant differs from the reference outside the site's anchor;
  8. `identical` (same AST);
  9. `ok`.
- *Static flags* (unbound name, unknown `self` attribute) are computed with the same function on every source (for operator and whole-source mutants, on their edited nodes). They feed a sensitivity and never filter.
- *Provenance per mutant:* arm, site id, kind and subkind, draws, model, attempt, option index, prompt and answer hashes, request metadata.

#### 6. Groups and the joint evaluation (one environment for every source)
- *Groups:* every ok site mutant joins `fault_groups.build_groups` with source `llm_site`, together with the stored operator and whole-source records of its task.
  - A group with several sources (or both arms) counts for each.
  - The overlap shares are reported: site ∩ operator (the analogue of LLMorpheus's "mutants StrykerJS cannot produce"), S1 ∩ S2, site ∩ whole-source.
- *P verdict for every group, whatever its equivalence verdict:* killed = P does not pass on the group's representative program, with the RQ1 rule of 10.16, under which a single timed-out test is a kill. A run in which every test timed out is re-run once alone. If it stays so, it is recorded with its reason ("missing"), never as a kill.
- *Historical equivalence filter:* re-run for all sources and reported. No confirmatory population depends on it (10.16).
- *Witnesses:* on the 98 supported evaluation tasks, with the G2 settings and frozen, stored Hypothesis pools, all sources in one job.
- *How kills fail (descriptive, never a filter):* P is run afresh on every group, so each failing test is recorded with its failure type:
  - assertion (an `AssertionError`, or a pytest failure such as "DID NOT RAISE");
  - another exception escaping, with its type;
  - unexpected pass, timeout, or error.
  - Two shares are reported per source over the killed groups: groups that fail every P test (the *universal-test-failure proxy*), and groups with at least one failing test that ended with another exception.
  - Neither is a crash rate. A program can fail every test through wrong outputs without crashing, and an exception in a test can come from a wrong value passed on. The words "crash" and "crash kill" are not used for either.
- *Reference check per task:* P is first run on the reference. A runner error stops the task with `error.txt` (an environment problem, never a row of missing verdicts; RQ5 Phase 3 lesson, 10.17 §15). A reference that does not pass P is recorded, and the analysis leaves that task out and lists it.

#### 7. Endpoints
- *Unit:* the fault group; per-task kill rates per source; equal task weights; task-cluster bootstrap, B = 2,000, seed 20261224.
- *Primary:* the change in the operator gap between S2 and whole-source (W) on primary confirmed (D3) groups. Per task the operator rate cancels, so this is the paired per-task S2 − W difference in kill rate.
  - It is computed on the *evaluable paired tasks*: the tasks that pass the reference check and where S2, W and operators each have at least one group with a P verdict in the population.
  - A task without an LLMorpheus-kind site (45 of the 351 evaluation tasks) can never be one, nor can a task where no S2 option passed the funnel. The conclusions are stated for the evaluable tasks, never for all 351.
- *Secondary (Holm over the four):* each is computed in the same population as the primary, on its own tasks, in every rung. The headline secondary results are those of the confirmed population, with Holm applied within it.
  - *S1 − S2, paired by site.* Unit: a primary-draw site at which both arms have at least one group with a P verdict in the population.
    - Per site: the S1 kill rate minus the S2 kill rate, each over that arm's groups at the site (groups from all three models). A group with members of both arms counts in both.
    - The site differences are averaged within the task (equal site weights), then over tasks (equal task weights).
    - The bootstrap resamples tasks, so the sites of a task stay together. Tasks: those with at least one such site; W and operator groups are not needed.
  - *S1 − operators, S2 − operators, S1 − W.* Unit: the task. The per-task difference in kill rate between the two sources, on the tasks where both have at least one group with a P verdict in the population; equal task weights; task-cluster bootstrap.
  - The W − operator gap on the primary's tasks is reported as the reference. The enriched draw is reported separately (LLM vs operator at the same site).
- *Sensitivities:*
  - whole-source first-attempt mutants only (no fault hint);
  - kind-matched: whole-source groups whose edit lies inside a cond / loop / call site (`mutation_sites.edit_kind`);
  - "+ py_expr";
  - without comprehension sites;
  - without statically flagged mutants;
  - pooled group-level rates next to the equal-weight estimand;
  - site first-attempt only.
- *Population ladder:*
  - confirmed (D3);
  - all groups, re-run filter + explicit P verdicts (a filter check that errored is no verdict: the group is then only in the next rung);
  - all groups without an equivalence filter.
  - Each rung has its own evaluable paired tasks, and their number is reported. "All groups" means all groups on those tasks; it does not mean all 351 tasks.
- *Headline and agreement across rungs:*
  - The confirmed rung is always the headline. Its reading is the result of RQ1-S.
  - If it is inconclusive, a reading on another rung, *practically equivalent* included, is reported as secondary and never replaces it.
  - *Direction:* a rung shows a direction only if its 95% CI excludes 0 (the sign of its estimate). An inconclusive rung, or a practically equivalent one whose CI contains 0, shows none: it neither supports nor contradicts.
  - *Agree in direction:* no two rungs show opposite directions.
  - A directional conclusion ("S2's gap is larger" or "smaller") is drawn only if the confirmed rung shows a direction and the rungs agree. If two rungs show opposite directions, the result is reported as population-dependent.
- *Selection check (per rung):* the W − operator gap on the rung's evaluable tasks, on all tasks with W and operator groups, and on the tasks left out. A larger rung has more tasks, but it is still a selection, and this check is reported next to its result.
  - *Correction of an earlier figure.* The plan (P1) gave −0.101 for the historical paired tasks without a site and −0.201 for those with one. That check decided "has a site" with a rough count (any `if`, `while`, `for`, comprehension or call in a method), which found 31 tasks without a site. The enumerator of §1 finds 33.
  - Recomputed on the same stored data with the enumerator's site sets, the values are −0.129 (33 tasks) and −0.197 (170), both on all 203 historical paired tasks, before the exclusion of §8. The freia run over `witness/full` gives the same −0.129. 10.16 does not change these rows, so the difference came from the site count alone.
  - The first revision of this draft attributed −0.129 to the explicit P verdicts of 10.16. That was wrong and is withdrawn.
- *Reading,* checked in this order, as in 10.17 §20 (comparisons with ±δ are strict):
  1. *materially different:* the 95% CI excludes 0 and the estimate lies outside ±δ;
  2. *practically equivalent:* the 90% CI lies inside ±δ, so the estimate must lie within δ − (half-width) of 0;
  3. *different but small:* the 95% CI excludes 0 and the estimate lies inside ±δ;
  4. *inconclusive:* otherwise.
  - A result that meets both 2 and 3 is reported as practically equivalent, and both intervals are shown.
- *δ = 0.0575, a quarter of the corrected gap −0.230.*
  - δ is a pre-specified threshold for the practical interpretation of the result. It is not derived statistically, and it is not the only defensible margin.
  - Its reason: a difference smaller than a quarter of the gap leaves the RQ1 statement unchanged in substance. Under procedure 2 the pooled operator gap would still lie between about −0.17 and −0.29, so LLM faults would still be killed clearly less often. This range refers to the pooled gap of −0.230.
  - The first draft called δ "in line with the 20% rule of 10.12". That was wrong and is withdrawn: 10.12's 20% applies to headline counts, not to the size of a gap, so it does not fix δ. 10.12 is unchanged.
  - The CIs are always printed, and the reading at 0.046 (20% of the gap) is printed next to the main one. The main reading uses 0.0575.
  - *Scale:* −0.230 is RQ1's pooled group-level gap (10.16: 128/294 LLM against 294/442 operator kills). The primary here is an equal-task-weight mean of per-task differences.
    - On the 75 confirmed paired tasks, the mean per-task W − O gap is −0.240.
    - On the primary tasks with a site (at most 51), where S2 − W is measured, it is −0.293 (§8).
    - δ stays 0.0575 as pre-specified. These scales are stated with the result.

#### 8. Precision, accepted outcomes and the site count
- *Projection* (plan P1, from the stored historical RQ1 data):
  - the per-task W − O difference has SD 0.334, with between-task variance 0.076 against within-task 0.035;
  - whole-source has a median of 3 groups per task;
  - so the 90% half-width of S2 − W is about 0.05–0.08 at 75 tasks and 0.03–0.05 at about 200, and the number of sites barely changes it.
- *Accepted outcomes:*
  - On the confirmed population, a *practically equivalent* reading is not expected. On its tasks with a site (at most 51), a difference must be about 0.10 for its CI to exclude 0 (table below). *Inconclusive* is an accepted, reported outcome.
  - Equivalence can be read only on the all-groups rungs, and only if the estimate lies within δ − (half-width) of 0. That is about ±0.016 on the filtered rung and about ±0.032 on the no-filter rung (table below). Those rungs cover the evaluable paired tasks with a site, not all 351 tasks.
  - Such a reading is always secondary to the confirmed rung (§7). On the no-filter rung this has a second reason: it may contain equivalent mutants, which can never be killed and so lower kill rates.
  - The number of sites is not raised to buy precision: the between-task variance dominates, and more sites per task barely move the half-width.
- *Measured on freia (2026-12-24;* `scripts/f1_precision_input.py` over `witness/full` with the explicit P verdicts of 10.16, `results_tier2_ext/sites/precision/precision_input.json`*):* per-task W − O differences and the projected 90% half-width of S2 − W at heterogeneity 1× and 12 S2 groups per task:

  | population | paired tasks | SD | between | within | half-width | ≤ δ? |
  |---|---|---|---|---|---|---|
  | historical (`precision_r4`, without the 3 tasks whose reference fails P; 203 before) | 202 | 0.334 | 0.076 | 0.035 | 0.039 | yes |
  | supported, historical | 73 | 0.335 | 0.080 | 0.032 | 0.066 | no |
  | primary confirmed | 75 | 0.365 | 0.096 | 0.038 | 0.070 | no (at 6, 12 or 24 groups) |
  | full trace | 82 | 0.321 | 0.065 | 0.038 | 0.059 | only at 24 groups |
  | unresolved counted as survived | 97 | 0.362 | 0.098 | 0.034 | 0.061 | no |
  | all groups, no filter (`precision_r4`, 2026-12-25) | 345 | 0.283 | 0.048 | 0.032 | 0.025 | yes |

  So on the confirmed population a difference must be about 0.08 for its 95% CI to exclude 0, and *practically equivalent* is out of reach. These rows count every paired task, so they overstate the S2 − W task set: tasks without a site drop out. The rows restricted to the tasks with a site follow.
- *Restricted to the evaluation tasks with an LLMorpheus-kind site* (measured on freia 2026-12-25; `f1_precision_input.py --draft` on the revised draft `draft_eval_freia_py311_r2.json`, output `results_tier2_ext/sites/precision_r2/precision_input.json`; review point 8). The draft has 306 of the 351 evaluation tasks with a site. Heterogeneity 1× and 12 S2 groups per task, as above:

  | population | paired tasks with a site (of all paired) | SD | half-width | largest \|estimate\| that can read as equivalent | paired tasks without a site (their W − O mean) |
  |---|---|---|---|---|---|
  | historical (`precision_r4`) | 169 (of 202) | 0.329 | 0.042 | 0.016 | 33 (−0.129) |
  | supported, historical | 52 (of 73) | 0.308 | 0.070 | none | 21 (−0.107) |
  | primary confirmed | 51 (of 75) | 0.377 | 0.086 | none | 24 (−0.127) |
  | full trace | 58 (of 82) | 0.318 | 0.068 | none | 24 (−0.168) |
  | unresolved counted as survived | 73 (of 97) | 0.377 | 0.072 | none | 24 (−0.244) |
  | all groups, no filter (`all_unfiltered`; `precision_r4`, 2026-12-25) | 303 (of 345) | 0.268 | 0.025 | 0.032 | 42 (−0.272) |

  - These task counts are upper bounds: tasks where no S2 option passes the funnel, or no S2 group is confirmed, drop out as well (expected count below).
  - *Tasks whose reference fails P.* In the coupling run, the reference fails P on csn_263, csn_36 and post_358. §6 leaves such tasks out of the analysis, so `f1_precision_input.py` now leaves out every task whose reference row fails P. The rerun (`precision_r4`, freia 2026-12-25) left out exactly these three.
    - Before that (`precision_r2`, `precision_r3`), post_358 was a paired task of the historical population, and two of the three were paired tasks of the no-filter population, where their groups took the coupling run's P verdicts.
    - The historical and no-filter rows in these tables are from `precision_r4`. The other four populations are unchanged, because all three tasks are unsupported.
  - *Confirmed rung* (`primary`): at most 51 tasks. A difference must be about 0.10 for its 95% CI to exclude 0 (0.086 × 1.96 / 1.645). *Practically equivalent* is out of reach; *inconclusive* is the likely reading unless the procedures differ by about 0.10 or more.
  - *Filtered all-groups rung* (`historical`): at most 169 tasks. *Practically equivalent* needs the estimate within ±0.016 of 0.
  - *No-filter all-groups rung* (`all_unfiltered`, every group with a verdict, whatever its historical equivalence verdict): at most 303 tasks, half-width 0.025. *Practically equivalent* needs the estimate within ±0.032 of 0. The rung may contain equivalent mutants, so it stays secondary.
- *Selection, within each population* (review point 7; freia 2026-12-25, `results_tier2_ext/sites/precision_r4/precision_input.json`, tasks whose reference fails P left out): the equal-task-weight W − O mean of the paired tasks with a site and of those without one, and their difference with a 95% bootstrap CI (tasks resampled within each set, B = 2,000, seed 20261224). Each population is compared with itself, never with −0.230.

  | population | all paired: tasks, W − O | with a site: tasks, W − O | without a site: tasks, W − O | with − without (95% CI) |
  |---|---|---|---|---|
  | historical | 202, −0.188 | 169, −0.200 | 33, −0.129 | −0.071 (−0.197, 0.061) |
  | supported, historical | 73, −0.192 | 52, −0.226 | 21, −0.107 | −0.120 (−0.300, 0.062) |
  | primary confirmed | 75, −0.240 | 51, −0.293 | 24, −0.127 | **−0.166 (−0.319, −0.010)** |
  | full trace | 82, −0.246 | 58, −0.278 | 24, −0.168 | −0.110 (−0.260, 0.041) |
  | unresolved counted as survived | 97, −0.287 | 73, −0.300 | 24, −0.244 | −0.056 (−0.201, 0.098) |
  | all groups, no filter | 345, −0.246 | 303, −0.243 | 42, −0.272 | 0.029 (−0.088, 0.151) |

  - The laptop recomputation from the stored RQ1 data, without post_358, gives the same historical row.
  - *What the table shows:* in five of the six populations, the W − O gap is larger on the tasks with a site. Only in the confirmed population does the 95% CI of the difference exclude 0: −0.293 with a site against −0.127 without, a difference of −0.166 (−0.319, −0.010). In the no-filter population the sign is reversed (+0.029), and the CI contains 0.
  - The populations overlap, and the six intervals are not corrected for multiple comparisons.
  - So the primary S2 − W is measured on tasks where the historical W − O gap is larger than on the 75 confirmed paired tasks as a whole (−0.240 there). The primary result is not generalised to tasks without a site.
  - The earlier claims are withdrawn: plan P1's "selection effect" (it rested on the rough site count, §7) and the first revision's "the selection does not run in one direction".
- *Expected primary task count (after the pilot, before the freeze):*
  - Inputs from the pilot: per model, the share q_m of S2 units with an ok option; and the share c of S2 groups confirmed on the supported development tasks. If there are fewer than 20 such groups, c is the historical whole-source share, and this is stated.
  - Expected primary tasks: Σ_t [1 − Π_m (1 − q_m·c)^k_t] over the paired confirmed tasks with a site, where k_t = min(S, primary sites of t). The script also gives the projected half-width at that number (`f1_precision_input.py --site-yield … --confirm-share … --s …`).
  - Both go into the freeze entry, with the decision to run. They use yield and confirmation only, no kill outcome, and they never choose S (the coverage rule does).
  - The full run does not stand or fall with the primary alone. S1 − S2 paired by site and the all-groups rungs carry information of their own. Pairing within sites is expected to reduce the between-task variance in S1 − S2, but the precision of S1 − S2 is not projected here. The projection fixes in advance how precise the primary can be.
- *Coverage rule for S* (yield only; no kill rate is looked at): the smallest S ∈ {6, 9, 12} such that, in the pilot, at least 90% of the development tasks with a site have ≥2 distinct ok S2 groups for every model.
  - If no S in {6, 9, 12} meets the rule, S = 12, and the coverage reached at S = 12 is reported in the freeze entry (`run_site_mutation.py summary`: `coverage_rule_met`, `coverage_at_chosen_S`).

#### 9. Wording
- S2 − W is reported as "the gap under procedure 2 against procedure 1". The procedures differ in:
  - where the fault goes;
  - which code can be touched;
  - output form (a class vs a fragment);
  - prompt frame (W: our instruction is the system prompt; S2: the same instruction in the user message, under LLMorpheus's system prompt);
  - sampling structure (5 completions per request with 3 kept, vs 1 answer with 3 options);
  - generation date and serving.
- No sentence attributes a difference to location-based prompting alone.
- The only isolated contrast is S1 − S2: same sites, system prompt, context, answer format and settings; only the instruction paragraph differs. It compares two instructions, not "LLMorpheus" with "our method".
- S1 is called an LLMorpheus-style prompt replication, adapted to Python and the RQ1 model settings. It is never presented as LLMorpheus itself.
- Conclusions are stated for the evaluable tasks (§7). The 45 evaluation tasks without an LLMorpheus-kind site are named as a limitation of the method's reach.
- Temperature is not a difference (model-card sampling in both). Fault hints occurred only for gemma on 5 of 375 tasks.

#### 10. Gates and order
1. *G3a* (laptop and freia):
   - span and round-trip checks on all references;
   - identical site lists under Python 3.11 and 3.12;
   - planted scope violations caught;
   - nested and overlapping sites: each site of a test class with nested calls, empty `()` gaps and generator arguments is replaced on its own; the module parses, the scope check accepts it, every edit lies in the site's anchor, and every site that does not overlap it is still found unchanged; answers that spill into a neighbouring site are rejected;
   - prompt hashes pinned, and the two arms' messages equal outside the instruction paragraph;
   - fake-model generation tests (success, format error, no answer, resume);
   - analysis tested on fake data; the P-verdict reader tested on the benchmark's real result types;
   - architecture test;
   - isolation diff check.
   - After the revision of §12, the freia drafts were rebuilt with the revised code (2026-12-25): eval 351 tasks `be533845…cef48`, dev 24 tasks `bfa05176…84b99e6`, the same hashes as the laptop (Python 3.12) and as before the revision. 68 Feature 1 tests pass on freia. *G3a passed.*
2. *Adoption of this section by the author.*
3. *Development pilot* (24 tasks; draws with S = 12): gemma first; the two vLLM models only after the author's OK on the gemma report (§4).
   - *G3b:*
     - 0 scope violations among ok mutants (re-checked on the stored code);
     - every drawn unit has a unit file after the reruns, or is reported as missing (transport) by `summary`;
     - complete funnel per model and arm;
     - 30 seeded ok mutants checked by hand by the author (a single-site edit, as intended). The sample is drawn by `scripts/f1_hand_check.py`: one ok option per unit, 30 units spread evenly over model and arm, seed 20261224. The sheet shows no test outcome;
     - joint-evaluation dry run: a P verdict or reason for every group, witness replays on the 5 supported development tasks, and two runs giving identical results;
     - cost per model.
4. *Freeze* (a dated entry): the evaluation draw `sites_v1.json` (sha256), S with the coverage reached (§8), prompt hashes, the confirmed SD and n, the expected primary task count and its half-width (§8), the decision to run, and the cost ceiling of the full run. The full run starts only after RQ5 is graded and the RQ1–RQ4 results are drafted.

#### 11. What may change after the pilot
Only parsing and format (extraction, encoding, the runner), the choice of S by §8, and the pilot ceiling by the author's decision when it is reached (§4). The prompts, kinds, draws, funnel, endpoints and δ are fixed now.

#### 12. Revisions before adoption (no model call had been made)

**12.1 After the review of 2026-12-24**
1. *S1 vs S2:* the arms had different system prompts, so S1 − S2 compared two prompt packages. Now both use LLMorpheus's system prompt and only the instruction paragraph differs (§3). S2's prompt hash changed; S1's did not.
2. *Line rule:* "end line − start line ≤ 1" admitted a call over two lines while the text said "one line". Now one physical line for the site and its call (§1). On this corpus no site changes.
3. *Populations:* "all-task population" is replaced by the evaluable paired tasks of each rung (§7). Rows restricted to the tasks with a site are added to §8.
4. *Crash proxy:* renamed the universal-test-failure proxy; descriptive only. The failure type of each failing test is now recorded from the fresh P run (§6).
5. *δ:* the link to 10.12's 20% rule was wrong and is withdrawn; δ stays 0.0575 with its own reason, and the reading at 0.046 is printed next to it (§7).
6. *Overlapping sites:* argument sites must lie inside their call's parentheses, and the nested-site tests are part of G3a (§1, §10).
7. *Wording:* S1 is an LLMorpheus-style prompt replication, adapted to Python and the RQ1 model settings (§3, §9).
8. *Expected task count:* the restricted precision rows (before adoption) and the expected primary task count from the pilot yield (before the freeze) are added (§8).
- Found while checking these points: the joint-evaluation script read a test-outcome field that the benchmark's result objects do not have, so every P verdict would have failed on freia. Its test used a fake with the same wrong field. It also treated a single timed-out test as missing, against 10.16. Both are fixed, and the test now uses the real result types.

**12.2 After the review of 2026-12-25** (δ = 0.0575 confirmed by the author, with the reading at 0.046 printed beside it)
1. *S fallback:* if no S in {6, 9, 12} meets the coverage rule, S = 12 and the coverage reached is reported (§8; `run_site_mutation.py summary`).
2. *Reading:* "different but small" is added, and the readings are checked in the order of 10.17 §20 (§7; `analyze_rq1_sites.reading`, as `analyze_rq5.reading`).
3. *Headline and ladder:* the confirmed rung is always the headline, and another rung's reading never replaces it. A rung shows a direction only if its 95% CI excludes 0; "agree in direction" means no two rungs show opposite directions (§7; `analyze_rq1_sites.ladder`).
4. *Secondary comparisons:* the population and the unit of each of the four are stated, S1 − S2 paired by site in full (§7).
5. *Pilot ceiling:* the expected cost of the development pilot is stated (§4; `scripts/f1_pilot_cost.py`). It reaches the ceiling if about a quarter of attempts need a retry. What happens at the ceiling is fixed: hard limits, stop, a pilot entry, and the author decides (§4; `run_site_mutation.py --token-budget`).
6. *−0.101 vs −0.129:* the difference came from the rough site count of the planning check (31 tasks without a site, against 33 from the enumerator), not from 10.16, which leaves the historical rows unchanged. The wrong attribution of 12.1 is withdrawn (§7).
7. *Selection:* each population now compares its tasks with and without a site, with a CI for the difference (§8). Only in the confirmed population does the CI exclude 0: −0.293 with a site against −0.127 without, a difference of −0.166 (CI −0.319 to −0.010). The claim that the selection "does not run in one direction" is withdrawn.
8. *S1 − S2 precision:* within-site pairing "is expected to reduce" the between-task variance; the precision of S1 − S2 is not projected (§8).
9. *No-filter rung:* the bound of 170 tasks holds for the filtered rung only. The no-filter rung is now measured: at most 305 tasks (303 after the exclusion of 12.3), half-width 0.025, equivalence only within ±0.032 (§8; `f1_precision_input.py`, population `all_unfiltered`).
10. *δ:* described as a pre-specified threshold for practical interpretation, not a statistically derived or uniquely correct margin; its only stated reason is the one in §7.
11. *Found while checking:* −0.230 is a pooled gap, while the primary is task-weighted (−0.240 on the same 75 tasks). δ is unchanged; the difference in scale is stated (§7).

**12.3 After the author's decisions of 2026-12-25** (on the `precision_r3` numbers)
1. *Pilot ceiling:* raised to at most 30 GPU-hours and 3.5M gemma tokens, a decision about cost only, made before any data. It covers the bound (§4).
2. *Pilot order:* gemma first. Then a report of the attempts per unit and the updated GPU forecast, with no kill rate. The vLLM jobs start only after the author's OK, with `--exclude kuat2`, and only when no RQ5 GPU job is waiting or running (§4, §10; `f1_pilot_cost.py --attempts`).
3. *Selection claim:* in five of six populations the gap is larger on tasks with a site; only in the confirmed one does the CI exclude 0. The populations overlap, and the intervals are not corrected for multiple comparisons. The primary is not generalised to tasks without a site (§8).
4. *No-filter rung:* equivalence is possible only within ±0.032, and the rung stays secondary because it may contain equivalent mutants (§8).
5. *Tasks whose reference fails P:* csn_263, csn_36 and post_358 were still in the historical and no-filter populations of `precision_r3`. The precision script now leaves them out, as §6 does. The rerun (`precision_r4`) changed only those two rows: historical 202 paired tasks (169 with a site), no filter 345 (303), with the same readings (§8).
6. *δ:* stays 0.0575. The −0.17 to −0.29 range refers to the pooled gap of −0.230; on the primary tasks with a site, the mean per-task gap is −0.293 (§7).

**12.4 After a review of the whole workflow (2026-12-25)**
1. *A call without an answer:* the unit is no longer written as "missing". It is not written, and a rerun redoes it with the same seeds, as in RQ5 (10.18). A unit written as missing would have been skipped by every later run, the problem RQ5 had with gemma's gateway timeouts (§4).
2. *Mixed groups:* a whole-source or operator mutant that is the same program as a site mutant shares its group. Such a group now also gets the kind and spans of its edit; without them, the kind-matched W sensitivity and the enriched comparison would have left it out (§7; `evaluate_fault_populations.group_meta`).
3. *Job script for gemma:* `scripts/slurm/f1_site_generate.sh`, a CPU job that refuses to run outside the Feature 1 checkout (§4).
4. *The gemma report:* `run_site_mutation.py summary` gives the attempts per unit and the share of units with an ok option, per model and arm, and the units still missing (§4).
5. *Hand check:* the seeded sample of G3b is drawn by `scripts/f1_hand_check.py` (§10).

#### 13. Pilot log (after adoption; dated entries)

**2026-12-26: gemma, first submission (job 5757159). No model call was made.**
- The job ran 2 h 34 min (16:40 to 19:14) and exited with code 4. All 616 units were reported as "no answer, not written". No tokens were used and no unit file was written.
- *Cause:* `run_site_mutation.py` did not load the gateway credentials from `.env`, which `run_repair.py` does (`load_dotenv`). Every call therefore failed inside the client before any request was sent ("Missing credentials"). The redo rule of §4 counted each failure as a call without an answer, so each unit was tried five times. This is why the job ran for 2.5 hours.
- *RQ5:* at submission, no queued job's script named gemma. No RQ5 job started during the run, and the two RQ5 jobs already running (5755136 and 5755137, qwen) use their own vLLM servers, not the gateway. Since no request was sent, the gateway got no load from this job.
- *Runner fixes* (§11 allows changes to the runner; prompts, draws, funnel and endpoints are unchanged):
  1. The run loads `.env` as `run_repair.py` does. It refuses to start without `INNKUBE_API_KEY` and `INNKUBE_BASE_URL`. A vLLM job exports its own.
  2. Only a call without an answer is redone: a timeout, a connection error, HTTP 408, 409, 429 or 5xx, or the client's transport failure after its own retries. This is the definition in §4. The code had redone every error. A request that the client or the gateway refuses (missing credentials, HTTP 400, 401, 403, 404) now stops the run with exit code 5, and the units already written are kept.
  - Tests: refused and transport errors are told apart; a refused request is not redone and stops the run with nothing written; the run does not start without credentials.
- The pilot is then resubmitted with the same command, seeds and token budget.

**2026-12-26: gemma development pilot (job 5760467, code 336e993).** Step 2 of the pilot order (§4). No test was run, and no kill rate was computed or looked at.
- *Run:* a CPU job of 34 min with exit code 0. All 616 units were written (308 per arm), none is missing, and none of the 644 calls needed a redo. No RQ5 gemma job was queued at submission.
- *Tokens:* 849,936, which is 24% of the 3.5M budget. Per call: 1,049 prompt and 271 completion tokens, 1,320 in all. §4 estimated 1,034 + 341 = 1,376.
- *Attempts per unit and units with an ok option:*

  | arm | units | attempts per unit | units with an ok option |
  |---|---|---|---|
  | S1 | 308 | 1.019 | 307 (99.7%) |
  | S2 | 308 | 1.071 | 303 (98.4%) |
  | both | 616 | 1.045 | 610 (99.0%) |

- *Funnel* (every option of every attempt; three options per attempt in both arms; no option spanned two lines):

  | arm | options | ok | scope | syntax | identical | denied |
  |---|---|---|---|---|---|---|
  | S1 | 942 | 824 (87.5%) | 89 (9.4%) | 25 (2.7%) | 3 | 1 |
  | S2 | 990 | 817 (82.5%) | 111 (11.2%) | 47 (4.7%) | 15 | 0 |

- *Updated forecast* (`f1_pilot_cost.py --attempts 1.045`): qwen38 2.86M tokens and 5.5 GPU-hours, qwen36 4.87M tokens and 2.8 GPU-hours. Together 8.3 of the 30 GPU-hours. This assumes that the qwens need as many attempts per unit as gemma, and that they think as long per call as on the whole-class RQ1 prompts. The bound of 4 attempts per unit (28.8 GPU-hours) is still within the ceiling.
- *Coverage* (yield only; gemma only, so provisional): 23 of the 24 development tasks have a primary site. At S = 6, each of them has at least two distinct ok S2 programs. The rule of §8 needs all three models and is applied at the freeze.
- *Rejected options, inspected before the qwen jobs* (read-only: the original fragment and the answer only, no test outcome):
  - by site subkind: scope 200 (callee 169, loop target 21, keyword 9, `all_args` 1); syntax 72 (callee 51, `all_args` 13, loop target 4, keyword 3, loop header 1); denied 1 (`os.chmod` → `os.remove`).
  - In a seeded sample of 12 per status, every rejection came from the answer itself. At a callee site the model wrote a lambda, a negation or a statement instead of a callee (`lambda c, v: isinstance(v, c)`, `not isinstance`, `pass`), or a fragment that was cut off (`enumerate(list(reversed(`). At a loop target it wrote the whole loop header (`path in self.temp_files`). Spliced byte for byte (§1), such an answer either does not parse or changes code outside the site.
  - None of the sampled rejections came from extraction, encoding or whitespace, so nothing is changed (§11). Wrapping a callee answer in parentheses would accept some of the lambdas, but it is not done: §1 splices byte for byte, and it would change the funnel after the pilot.
- *Next:* the qwen38 and qwen36 jobs start only after the author's OK (§4, step 3).

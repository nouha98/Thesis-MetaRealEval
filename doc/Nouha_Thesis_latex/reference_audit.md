# Reference audit (2026-12-12)

All 38 entries of `thesis_references.bib` were checked: that the paper exists; authors, title, venue, year,
volume/issue/pages; and every sentence of the thesis that cites the paper (claims and quoted numbers). Every
entry is cited; no key is missing.

Sources:
- **PDF:** the paper itself. Local PDFs are in `archive/papers/`; others were read from arXiv, JOSS or
  ACL Anthology.
- **Abstract / HTML:** the publisher or arXiv page.
- **Index:** a bibliographic index, i.e. Crossref, DBLP, PubMed, ACL Anthology, Project Euclid or the
  author's own publication page.

Statuses:
- **OK:** checked, nothing changed.
- **Fixed:** an error was found and corrected.
- **Added:** missing information (DOI, pages, venue) was filled in.

## Changes made

| key | change | evidence |
|---|---|---|
| asgari2025metamorphic | arXiv entry → journal article: ACM TOSEM 35(9), 1–54, 2026, DOI 10.1145/3766552 | Crossref record; TU Delft portal |
| li2024mct | arXiv entry → CAIN 2024 (IEEE/ACM 3rd Int. Conf. on AI Engineering) | conference programme page (researchr) |
| tip2025llmorpheus | added DOI 10.1109/TSE.2025.3562025 (IEEE TSE, accepted 2025; no volume assigned yet) | author's bibliography page; IEEE accepted-manuscript PDF |
| demillo1978hints | added DOI 10.1109/C-M.1978.218136 | IEEE record |
| madeyski2014equivalent | added DOI 10.1109/TSE.2013.44 | author's BibTeX; IEEE index |
| wang2023recode | added pages 13818–13843 | ACL Anthology |
| papadakis2019advances | **removed pages 275–378** (not confirmed by any source); added chapter 6 | O'Reilly / Elsevier volume listing |

## Entries and claims checked

| key | bibliographic data | claims in the thesis | source |
|---|---|---|---|
| chen2021codex | OK | 164 hand-written problems; 7.7 tests per problem; pass@k estimator | PDF (arXiv v2) |
| austin2021mbpp | OK | MBPP: short Python tasks with a few tests | Abstract |
| liu2023evalplus | OK (NeurIPS 2023) | 80× tests; 26 models; pass@k down 19.3–28.9%; order changes (WizardCoder- and Phind-CodeLlama beat ChatGPT only on HumanEval+); input contracts for 83 of 164 tasks, invalid inputs filtered | HTML (arXiv v3, §2.1, §2.3, §3). Note: v1 says 81× and 14 models; the thesis quotes v3 |
| du2023classeval | OK | 100 manually written class-level tasks; tests written by hand from the class skeleton; models much worse than on HumanEval | HTML (§3.2.3) |
| rahman2025realclasseval | OK | pre-cutoff classes from CodeSearchNet, post-cutoff repositories (after 31 Mar 2025); tests generated with Pynguin (DynaMOSA) | HTML (v2, §3.1.1, §3.3) |
| demillo1978hints | Added DOI | mutation testing assesses a suite with inserted faults | Index; secondary descriptions |
| jia2011analysis | OK | survey of mutation testing | Crossref |
| papadakis2019advances | Fixed (pages removed) | survey of mutation-testing progress; equivalence only approximated | Volume listing |
| madeyski2014equivalent | Added DOI | review of techniques for equivalent mutants; equivalence undecidable | Author preprint |
| just2014mutants | OK | 357 real faults, 5 projects; significant correlation, also when coverage is controlled | PDF (local) |
| petrovic2021mutation | OK | almost 15 million mutants at Google; developers wrote more tests; coupling with real high-priority faults | PDF (local) |
| chen2020revisiting | OK (pp. 237–249) | test set size neither a confounder nor to be manipulated; probabilistic coupling | PDF (local) |
| inozemtseva2014coverage | OK | low-to-moderate correlation between coverage and effectiveness when suite size is controlled | Abstract; author PDF |
| tip2025llmorpheus | Added DOI | placeholders at chosen locations; JavaScript; mutants resembling real bugs that StrykerJS cannot produce | Abstract; IEEE accepted manuscript |
| wang2024llmmutation | OK (arXiv only; v5, 22 Jan 2026; year 2026) | 7 LLMs, BugFarm, LLMorpheus, PIT, Major; 851 bugs from Defects4J and ConDefects; body numbers (checked 2026-12-05 against the full text) | arXiv v5 |
| li2024mct | Fixed (venue) | mutate HumanEval-X code, pair with original description, model must detect mismatch | Abstract |
| barr2015oracle | OK | definition of a test oracle | DBLP; UCL record |
| segura2016survey | OK | metamorphic testing survey | White Rose record |
| chen2018metamorphic | OK (CSUR 51(1), article 4) | metamorphic testing review | HKU record; ACM |
| asgari2025metamorphic | Fixed (now TOSEM) | survey of metamorphic testing of deep code models | Crossref |
| mckeeman1998differential | OK | differential testing compares implementations on the same inputs | Index (two independent listings) |
| wang2023recode | Added pages | >30 transformations of docstrings, names, syntax, format; HumanEval and MBPP; >90% judged meaning-preserving by human annotators (body, not abstract) | ACL Anthology; paper |
| sclar2024quantifying | OK | large variation over formats; weak correlation of format performance across models | Abstract (ICLR 2024) |
| mizrahi2024state | OK | 20 LLMs, 39 tasks; wording changes absolute and relative results; multi-prompt evaluation | ACL Anthology |
| alzahrani2024benchmarks | OK (pp. 13787–13805) | ranking changes up to 8 positions | ACL Anthology abstract |
| miller2024errorbars | OK | error bars; clustered standard errors | arXiv |
| lukasczyk2022pynguin | OK (DOI on the paper) | coverage-oriented regression tests; uses type annotations when present, random values otherwise; original return values as expected results | PDF (arXiv) |
| maciver2019hypothesis | OK (JOSS 4(43) 1891) | property-based testing; generates and shrinks inputs; test-case validity problem | PDF (JOSS) |
| chen2023codet | OK | dual execution agreement between generated solutions and tests | ICLR page; arXiv |
| ponnusamy2025sbc | OK | SBC = semantic + BLEU + completeness on reverse-generated requirements | arXiv |
| kendall1945ties | OK | τ_b for ties | Crossref |
| page1963ordered | OK | ordered alternatives across treatments (Page's L) | Index |
| wilcoxon1945individual | OK | signed-rank test for paired data | Index |
| cliff1993dominance | OK | dominance statistic (Cliff's δ) | Index |
| youden1950index | OK (one index says 1949; most say 1950) | J = sensitivity + specificity − 1 | Index |
| cochran1950comparison | OK | Q test for matched binary outcomes | Index |
| efron1979bootstrap | OK | the bootstrap | Project Euclid |
| hanley1982meaning | OK | AUC = probability that a random positive scores above a random negative | PubMed abstract |

## Not done

- Statements of the form "X found Y" in the statistics entries were checked against indexes and
  abstracts, not the full original papers. They are textbook definitions.
- Uncited background knowledge in the chapters is outside this audit.
- New citations must be added only after the same check.

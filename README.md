# Governed Production Rescheduling Under Disruption: Reproducibility Package

Code, data and results for the paper

> O. V. Patil and O. Fatahi Valilai, *A Hybrid Declarative-Heuristic Architecture for Governed Production Rescheduling Under Disruption*, International Journal of Production Research (under review).

The architecture decides, after a disruption, whether the current job-shop schedule is **kept** (continue), **repaired** (local search on the current schedule) or **rebuilt** (new ASP solve plus search), and whether the result may be applied **autonomously** or needs **human approval**. These decisions are made by declarative governance rules in Answer Set Programming (clingo). An RPA orchestrator calls the rules and branches on their outcome.

Every number in Sections 3.7.1, 4 and 5 of the paper can be regenerated from this repository.

## Installation

```bash
pip install -r requirements.txt          # clingo 5.8.3, numpy, pandas, scipy
bash scripts/fetch_jsplib.sh             # benchmark instances -> external/jsplib
```

The experiments were run with Python 3.13 and clingo 5.8.3 on a two-core Linux machine. The benchmark instances (FT, LA, TA) come from the JSPLIB collection (https://github.com/tamy0612/JSPLIB). They are fetched at a fixed commit and are not redistributed here.

## Repository layout

| Path | Contents |
|---|---|
| `asp/scheduling_model.lp` | Scheduling Model (A3): pairwise `before/2` choice with a cycle-freeness constraint. Only the first stable model is used (`-n 1`); there is no optimisation. |
| `asp/governance_rules_v3.lp` | **Governance rules used in the paper** (Listing 1): severity Eq. (S); continue/repair/rebuild; autonomous/human approval; exactly one decision per stage. |
| `asp/governance_rules_v2.lp`, `asp/governance_rules.lp` | Earlier versions (v2: rush orders rebuilt; original V0 rules), kept for the comparisons reported in the paper. |
| `data/` | FT06, FT10 and TA01 as ASP facts (case study and Sections 5.2–5.5), plus rush-order variants. |
| `python/engine.py` | Fast schedule evaluation (longest path with windows, release times and frozen operations); greedy N1 refinement; VNS. |
| `python/decode.py`, `python/refinement.py` | Decode stage and the original greedy refinement (unchanged from V1.0). |
| `python/scenarios.py` | Generates the 3,600 development and (with `HOLDOUT=1`) 1,260 held-out disruption scenarios from fixed seeds. |
| `python/run_revised.py` | Disruption experiments: five responses (right-shift; repair greedy/VNS; rebuild greedy/VNS) at a matched budget of 5,000 evaluations, mid-execution state, independent schedule validation, governance decision. |
| `python/run_approval.py`, `run_refresh.py`, `run_control.py` | Cost of waiting for approval; re-planning at approval time; a control with twice the budget. |
| `python/analyse_*.py`, `python/paired_stats.py` | Paired statistics: wins/ties/losses, median difference with a bootstrap 95% CI, Wilcoxon signed-rank test with Holm correction, rank-biserial effect size. |
| `python/run_case_study.py`, `run_experiments.py`, `run_rush_order_comparison.py` | Original V1.0 scripts (case study; Sections 5.2–5.5). |
| `poc/orchestrator.py`, `poc/mock_erp.py` | Proof of concept of the RPA orchestration (activities A1–A7) against a simulated ERP system; writes `audit_log.json` and `erp_postings.json`. |
| `diag/` | Checks and small studies: engine equivalence, VNS settings, the four worked events, the exhaustive governance check. |
| `results/` | All raw results and analysis outputs reported in the paper (see below). |
| `scripts/reproduce.sh` | Runs everything from scratch into `out/`. |

## Where each result in the paper comes from

| Paper | Script | Output in `results/` |
|---|---|---|
| Sec. 3.7.1, RPA proof of concept (6 notifications, 42 audit records) | `cd poc && python3 orchestrator.py` | `poc/audit_log.json`, `poc/erp_postings.json` |
| Sec. 4, case study (baseline 79, right-shift 90, greedy repair 80) | `cd python && python3 run_case_study.py` | console |
| Sec. 4.5, four events (Table "four events", repair with VNS 71) | `cd python && python3 ../diag/case_examples.py` | console |
| Secs. 5.2–5.5, structural validation, grounding, refinement, literature comparison | `cd python && python3 run_experiments.py`; VNS rows: `python3 ../diag/vns_table.py` | console |
| Sec. 5.6, disruption experiments (3,600 scenarios) | `run_revised.py` (rules v2) + `analyse_revised.py` | `results_revised.csv`, `analysis/summary.txt`, `analysis/paired_vs_*.csv`, `analysis/summary_by_*.csv` |
| Sec. 5.6, held-out test (1,260 scenarios, rules v3) | `run_revised.py` (rules v3) + `analyse_holdout.py` | `results_holdout.csv`, `analysis/summary_holdout.txt`, `analysis/holdout_*.csv`, `analysis/dev_*.csv` |
| Sec. 5.7, rush orders during execution | rush-order rows of the two runs above | as above (by event type) |
| Sec. 5.8, cost of waiting for approval | `run_approval.py`, `run_refresh.py`, `run_control.py` + analysis scripts | `results_approval.csv`, `results_refresh.csv`, `results_control.csv`, `analysis/summary_approval.txt`, `summary_refresh.txt`, `summary_control.txt` |
| Sec. 5.9, governance correctness (84 combinations) | `python3 diag/check_governance.py` | console |

Pre-disruption baselines (the ASP first model followed by VNS with 20,000 evaluations, seed 42) are cached in `results/baselines/` and recomputed if deleted. The development run recorded the decisions of rules v2. The v3 policy on the development set is derived in `analyse_holdout.py`; the only difference is that rush orders are repaired instead of rebuilt. Rules v3 were committed before the held-out run.

## Reproducing

```bash
WORKERS=2 bash scripts/reproduce.sh      # several hours on two cores
```

Single steps can be run as in the script, for example on a few scenarios only:

```bash
python3 python/scenarios.py external/jsplib out/scenarios.csv
GOV_RULES=asp/governance_rules_v3.lp python3 python/run_revised.py out/scenarios.csv external/jsplib out/test.csv --limit 10
```

Scenario generation is deterministic: `out/scenarios.csv` is byte-identical to `results/scenarios.csv`. Each response uses a fixed seed and an evaluation budget rather than a time limit, so makespans reproduce exactly. Only CPU times vary.

## Licence

MIT (see `LICENSE`). The benchmark instances are subject to the terms of their original sources (Fisher and Thompson 1963; Lawrence 1984; Taillard 1993; via OR-Library and JSPLIB).

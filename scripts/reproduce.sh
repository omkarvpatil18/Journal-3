#!/usr/bin/env bash
# Reproduce every result of the revised experiments from scratch.
# Run from the repository root. Total run time on a 2-core machine:
# several hours (the disruption runs dominate). Use --workers to scale.
set -euo pipefail
J=external/jsplib
W="${WORKERS:-2}"
[ -d "$J" ] || bash scripts/fetch_jsplib.sh "$J"
mkdir -p out out/analysis

# 1. Scenarios (fixed seeds): 3,600 development and 1,260 held-out
python3 python/scenarios.py "$J" out/scenarios.csv
HOLDOUT=1 python3 python/scenarios.py "$J" out/scenarios_holdout.csv

# 2. Disruption experiments (Sections 5.6-5.7). Baselines are cached in results/baselines.
GOV_RULES=asp/governance_rules_v2.lp python3 python/run_revised.py out/scenarios.csv "$J" out/results_revised.csv --workers "$W"
GOV_RULES=asp/governance_rules_v3.lp python3 python/run_revised.py out/scenarios_holdout.csv "$J" out/results_holdout.csv --workers "$W"
python3 python/analyse_revised.py out/scenarios.csv out/results_revised.csv out/analysis
python3 python/analyse_holdout.py out/scenarios.csv out/results_revised.csv out/scenarios_holdout.csv out/results_holdout.csv out/analysis

# 3. Approval experiments (Section 5.8)
python3 python/run_approval.py out/scenarios.csv "$J" out/results_revised.csv out/results_approval.csv --workers "$W"
python3 python/analyse_approval.py out/scenarios.csv out/results_approval.csv out/analysis
python3 python/run_refresh.py out/scenarios.csv "$J" out/results_revised.csv out/results_refresh.csv --workers "$W"
python3 python/analyse_refresh.py out/scenarios.csv out/results_refresh.csv out/analysis
python3 python/run_control.py out/scenarios.csv "$J" out/results_revised.csv out/results_control.csv --workers "$W"
python3 python/analyse_control.py out/results_refresh.csv out/results_control.csv out/analysis

# 4. Case study, four worked events and RPA proof of concept (Sections 3.7.1, 4)
(cd python && python3 run_case_study.py)
(cd python && python3 ../diag/case_examples.py)
python3 diag/check_governance.py
(cd poc && python3 orchestrator.py)
echo "Done. Compare out/ with results/."

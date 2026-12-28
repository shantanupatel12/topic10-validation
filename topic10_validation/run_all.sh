#!/usr/bin/env bash
set -euo pipefail
PY=${PY:-python}
mkdir -p outputs
$PY -m unittest discover -s tests -t . -v 2>&1 | tee outputs/tests.txt
for m in task1_chain.demo task2_rules.demo task3_safety.demo task4_quarantine.demo \
         task5_metrics.metrics stretch_agent.agent guardrail_demo; do
  $PY -m "src.$m" 2>&1 | tee "outputs/${m%%.*}.txt"
done
(grep -rnE "sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}" src tests --include=*.py || echo "no keys found in source") | tee outputs/secret_scan.txt

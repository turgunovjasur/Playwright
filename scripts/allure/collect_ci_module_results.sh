#!/usr/bin/env bash
# A hosted runner has a clean checkout and one module run per workflow attempt.
set -euo pipefail
shopt -s nullglob
runs=(test-results/runs/*/run.json)
if (( ${#runs[@]} > 1 )); then
  echo "Multiple module runs in the same CI checkout" >&2
  exit 1
fi
# The parent pytest hooks may have written to the default results path.
# Build the published report exclusively from the prerequisite and selected module.
dest=test-results/module-allure-results
mkdir -p "$dest"
if [[ -d test-results/api/allure-results ]]; then
  cp -a test-results/api/allure-results/. "$dest/"
fi
if (( ${#runs[@]} )); then
  directory=${runs[0]%/run.json}
  source="$directory/allure-presentation-results"
  presented=("$source"/*-result.json "$source"/*-globals.json)
  if (( ! ${#presented[@]} )); then source="$directory/allure-results"; fi
  if [[ -d "$source" ]]; then cp -a "$source/." "$dest/"; fi
fi

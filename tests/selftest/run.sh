#!/usr/bin/env bash
# Offline self-test: renders every test through promptfoo with scripted agents. No API keys, no cost.
set -euo pipefail
cd "$(dirname "$0")"
export PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1 PROMPTFOO_DISABLE_SHARING=1
npx --yes promptfoo@0.128.0 eval -c promptfooconfig.yaml -o /tmp/prd-to-evals-selftest.json --no-cache --no-write >/dev/null || true
python3 check.py /tmp/prd-to-evals-selftest.json

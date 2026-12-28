#!/usr/bin/env bash
# Rebuilds dist/prd-to-evals.zip: one folder that works as a skill upload and as a plugin upload.
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
mkdir -p "$tmp/prd-to-evals/.claude-plugin"
cp -r skills/prd-to-evals/. "$tmp/prd-to-evals/"
cp .claude-plugin/plugin.json "$tmp/prd-to-evals/.claude-plugin/"
find "$tmp" -name __pycache__ -prune -exec rm -r {} +
rm -f dist/prd-to-evals.zip
mkdir -p dist
(cd "$tmp" && zip -qr -X "$OLDPWD/dist/prd-to-evals.zip" prd-to-evals)
rm -r "$tmp"
unzip -l dist/prd-to-evals.zip | tail -1

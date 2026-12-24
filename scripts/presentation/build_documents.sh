#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
make -C latex check
python3 scripts/presentation/validate_documents.py

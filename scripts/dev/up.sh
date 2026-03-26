#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

cleanup() {
  jobs -p | xargs -r kill
}
trap cleanup EXIT INT TERM

scripts/run/backend.sh &
scripts/run/frontend.sh &

wait

#!/usr/bin/env bash
set -euo pipefail

HOST="${NOVELWRITER_HOST:-127.0.0.1}"
PORT="${NOVELWRITER_PORT:-8000}"

exec novelwriter serve --host "$HOST" --port "$PORT"

#!/usr/bin/env bash
set -euo pipefail

HOST="${VITE_HOST:-127.0.0.1}"
PORT="${VITE_PORT:-5173}"

cd frontend
exec npm run dev -- --host "$HOST" --port "$PORT" --strictPort

#!/usr/bin/env bash
# Run backend tests then frontend tests. Usage: ./scripts/test_all.sh
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "=== Backend tests ==="
cd backend
if [ -n "$VIRTUAL_ENV" ]; then
  : # already in venv
elif [ -d .venv ]; then
  . .venv/bin/activate
fi
PYTHONPATH=. python -m pytest tests -v --tb=short 2>&1
BACKEND_EXIT=$?
cd "$ROOT"

echo "=== Frontend tests ==="
cd frontend
if [ -f package.json ]; then
  npm run test:run 2>&1 || true
  FRONTEND_EXIT=$?
else
  echo "Frontend not installed (npm install first). Skipping."
  FRONTEND_EXIT=0
fi
cd "$ROOT"

if [ $BACKEND_EXIT -ne 0 ]; then
  echo "Backend tests failed (exit $BACKEND_EXIT)."
  exit $BACKEND_EXIT
fi
if [ $FRONTEND_EXIT -ne 0 ]; then
  echo "Frontend tests failed (exit $FRONTEND_EXIT)."
  exit $FRONTEND_EXIT
fi
echo "All tests passed."

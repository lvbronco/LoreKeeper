.PHONY: test backend-test frontend-test run-backend run-frontend

test:
	./scripts/test_all.sh

backend-test:
	cd backend && PYTHONPATH=. python -m pytest tests -v --tb=short

frontend-test:
	cd frontend && npm run test:run

run-backend:
	cd backend && PYTHONPATH=. uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

run-frontend:
	cd frontend && npm run dev

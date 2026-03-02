.PHONY: setup dev-api dev-web data docker test clean

setup:
	@echo "Setting up MedicaidLens dependencies..."
	pip install -e ".[dev]"
	cd frontend && npm install

data:
	@echo "Generating synthetic dataset..."
	python pipeline/generate_synthetic_data.py

dev-api:
	@echo "Starting FastAPI backend..."
	uvicorn api.main:app --reload --port 8000

dev-web:
	@echo "Starting React frontend..."
	cd frontend && npm run dev -- --port 5173

dev:
	@echo "Run 'make dev-api' and 'make dev-web' in separate terminal windows."

docker:
	@echo "Building and starting Docker containers..."
	docker-compose up --build

test:
	@echo "Running backend tests..."
	pytest tests/ -v

clean:
	@echo "Cleaning cache files..."
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +

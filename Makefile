setup:
	conda env create -f environment.yml || true

run:
	docker compose up -d

test:
	pytest

lint:
	ruff check .

format:
	black .

audit:
	pip-audit
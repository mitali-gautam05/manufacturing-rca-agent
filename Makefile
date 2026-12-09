up:
	docker compose up -d

down:
	docker compose down

lint:
	ruff check .

test:
	pytest -q

eval:
	python eval/run_eval.py
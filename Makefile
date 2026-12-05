.PHONY: run test samples benchmark
run:
	uvicorn voiceguard.main:app --app-dir src --host 127.0.0.1 --port 8000
test:
	pytest -q
samples:
	python scripts/send_samples.py
benchmark:
	python scripts/benchmark.py

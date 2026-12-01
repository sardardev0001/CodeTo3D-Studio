.PHONY: test run
run:
	PYTHONPATH=src python -m codeto3d.cli --no-browser
test:
	python -m pytest -q

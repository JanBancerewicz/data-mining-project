TOKEN ?= dev

.PHONY: install lab notebook kernel clean

install:
	uv sync

lab:
	uv run jupyter lab --IdentityProvider.token=$(TOKEN)

notebook:
	uv run jupyter notebook --IdentityProvider.token=$(TOKEN)

kernel:
	uv run python -m ipykernel install --user --name eksploracja-danych --display-name "eksploracja-danych"

strip-outputs:
	uv run python scripts/strip_notebook_outputs.py

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	find . -name ".ipynb_checkpoints" -exec rm -rf {} + 2>/dev/null || true

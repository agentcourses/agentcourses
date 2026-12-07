.PHONY: check check-python check-package check-site

# The whole gate: Python tests, the installable package and the documentation site.
check: check-python check-package check-site

# Tests cover the validator rules, the examples, their fixtures, conformance and the size budget.
check-python:
	uv lock --check
	uv sync --locked
	uv run --locked pytest -q

# Both distributions must install and carry the resources read at run time.
check-package:
	rm -rf .runtime/dist
	uv build --out-dir .runtime/dist
	uv run --locked python scripts/smoke_distribution.py .runtime/dist
	uv run --locked python scripts/check_release.py

check-site:
	pnpm --dir site install --frozen-lockfile --config.confirmModulesPurge=false
	pnpm --dir site run check
	pnpm --dir site run build
	uv run --locked python site/scripts/check_links.py

.PHONY: check full pages site

PYTHON ?= python
OUT ?= _site

# Fast checks: lint and the tests of the page builder (offline, with a fixture registry).
check:
	$(PYTHON) -m ruff check scripts tests
	$(PYTHON) -m pytest -q

# The pages, filled from CoreForge's registry at the pinned commit (needs the network).
pages:
	$(PYTHON) scripts/build_pages.py

# The whole site: pages, the DesignForge theme and CoreForge's docs-site generator.
site: pages
	$(PYTHON) -m designforge.sitetheme export _theme
	coreforge-docsite site.toml --theme-dir _theme --out $(OUT)

full: check site

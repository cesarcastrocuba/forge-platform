.PHONY: check full stack pages site

PYTHON ?= python
OUT ?= _site

# Fast checks: lint and the tests of the page builder (offline, with a fixture registry).
check:
	$(PYTHON) -m ruff check scripts tests
	$(PYTHON) -m pytest -q

# The stack of every active repository, from shallow clones (needs the network).
stack:
	$(PYTHON) scripts/collect_stack.py

# The pages, filled from CoreForge's registry at the pinned commit (needs the network).
pages: stack
	$(PYTHON) scripts/build_pages.py --stack build/stack.json

# The whole site: pages, the DesignForge theme plus the platform's own layout (assets/platform.css)
# and CoreForge's docs-site generator; then the search index, the 404 page and the releases feed.
site: pages
	$(PYTHON) -m designforge.sitetheme export _theme
	cat assets/platform.css >> _theme/site.css
	cp assets/search.js _theme/search.js
	coreforge-docsite site.toml --theme-dir _theme --out $(OUT)
	$(PYTHON) scripts/finish_site.py $(OUT)

full: check site

.PHONY: check full stack pages site

PYTHON ?= python

# Fast checks: lint and the tests of the page builder (offline, with a fixture registry).
check:
	$(PYTHON) -m ruff check scripts tests docsite
	$(PYTHON) -m pytest -q

# The stack of every active repository, from shallow clones (needs the network).
stack:
	$(PYTHON) scripts/collect_stack.py

# The pages, filled from CoreForge's registry at the pinned commit (needs the network).
pages: stack
	$(PYTHON) scripts/build_pages.py --stack build/stack.json

# The whole site on the common template of the forge sites (PLAT-DEC-013): the Quarto project in
# _docsite from the gathered facts, its link check, then Quarto (its post-render step adds the
# page chrome). The site is _docsite/_site.
site: pages
	$(PYTHON) -m docsite build
	$(PYTHON) -m docsite check
	quarto render _docsite

full: check site

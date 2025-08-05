# Makefile for Sphinx documentation

# You can set these variables from the command line, and also
# from the environment for the first two.
SPHINXOPTS    ?=
SPHINXBUILD  ?= sphinx-build
SOURCEDIR    = .
BUILDDIR     = _build

# Put it first so that "make" without argument is like "make help".
help:
	@$(SPHINXBUILD) -M help "$(SOURCEDIR)" "$(BUILDDIR)" $(SPHINXOPTS) $(O)

.PHONY: help Makefile

# Custom targets for Excel Power Query Extractor documentation

# Install documentation dependencies
install:
	pip install -r requirements.txt

# Clean build directory
clean:
	rm -rf $(BUILDDIR)/*
	rm -rf _static/generated/*

# Build HTML documentation
html:
	@$(SPHINXBUILD) -b html "$(SOURCEDIR)" "$(BUILDDIR)/html" $(SPHINXOPTS) $(O)
	@echo
	@echo "Build finished. The HTML pages are in $(BUILDDIR)/html."

# Build HTML documentation with live reload for development
livehtml:
	sphinx-autobuild "$(SOURCEDIR)" "$(BUILDDIR)/html" $(SPHINXOPTS) $(O) \
		--host 0.0.0.0 \
		--port 8000 \
		--open-browser \
		--delay 1 \
		--ignore "*.tmp" \
		--ignore "*.swp" \
		--ignore "*~"

# Build PDF documentation
pdf: latex
	@make -C $(BUILDDIR)/latex all-pdf
	@echo
	@echo "Build finished. The PDF files are in $(BUILDDIR)/latex."

# Build EPUB documentation
epub:
	@$(SPHINXBUILD) -b epub "$(SOURCEDIR)" "$(BUILDDIR)/epub" $(SPHINXOPTS) $(O)
	@echo
	@echo "Build finished. The epub file is in $(BUILDDIR)/epub."

# Build all formats
all: html pdf epub
	@echo
	@echo "All documentation formats built successfully."

# Check documentation for issues
check:
	@echo "Checking documentation for issues..."
	@$(SPHINXBUILD) -b linkcheck "$(SOURCEDIR)" "$(BUILDDIR)/linkcheck" $(SPHINXOPTS) $(O)
	@doc8 --max-line-length 100 $(SOURCEDIR)
	@rstcheck -r $(SOURCEDIR)

# Generate API documentation from source code
apidoc:
	@echo "Generating API documentation..."
	@sphinx-apidoc -o developer/api ../src/excel_pq_extractor --force --module-first
	@echo "API documentation generated in developer/api/"

# Update translations
i18n-update:
	@$(SPHINXBUILD) -b gettext "$(SOURCEDIR)" "$(BUILDDIR)/gettext" $(SPHINXOPTS) $(O)
	@sphinx-intl update -p $(BUILDDIR)/gettext -l en -l pt_BR

# Build translated documentation
i18n-build:
	@$(SPHINXBUILD) -b html -D language=pt_BR "$(SOURCEDIR)" "$(BUILDDIR)/html/pt_BR" $(SPHINXOPTS) $(O)

# Serve documentation locally
serve:
	@cd $(BUILDDIR)/html && python -m http.server 8080
	@echo "Documentation served at http://localhost:8080"

# Deploy to GitHub Pages
deploy-github:
	@echo "Deploying to GitHub Pages..."
	@ghp-import -n -p -f $(BUILDDIR)/html

# Deploy to Read the Docs (prepare)
deploy-rtd:
	@echo "Preparing for Read the Docs deployment..."
	@cp requirements.txt $(BUILDDIR)/
	@echo "Requirements copied. Push to trigger RTD build."

# Generate coverage report
coverage:
	@$(SPHINXBUILD) -b coverage "$(SOURCEDIR)" "$(BUILDDIR)/coverage" $(SPHINXOPTS) $(O)
	@echo
	@echo "Coverage report generated in $(BUILDDIR)/coverage."

# Validate all documentation
validate: check coverage
	@echo "Documentation validation complete."

# Development setup
dev-setup: install
	@echo "Setting up development environment..."
	@pre-commit install
	@echo "Development environment ready."

# Quick build for development
dev: clean html
	@echo "Development build complete."

# Production build with all checks
prod: clean validate apidoc all
	@echo "Production build complete with validation."

# Generate sample configuration files
generate-configs:
	@echo "Generating sample configuration files..."
	@mkdir -p _static/generated
	@python scripts/generate_config_samples.py
	@echo "Configuration samples generated in _static/generated/"

# Generate performance benchmarks
generate-benchmarks:
	@echo "Generating performance benchmarks..."
	@mkdir -p _static/generated
	@python scripts/generate_benchmarks.py
	@echo "Benchmarks generated in _static/generated/"

# Generate compatibility matrix
generate-compatibility:
	@echo "Generating compatibility matrix..."
	@mkdir -p _static/generated
	@python scripts/generate_compatibility.py
	@echo "Compatibility matrix generated in _static/generated/"

# Generate all dynamic content
generate-all: generate-configs generate-benchmarks generate-compatibility
	@echo "All dynamic content generated."

# Full documentation build with all content
full: clean generate-all apidoc prod
	@echo "Full documentation build complete."

# Watch for changes and rebuild
watch:
	@echo "Watching for changes..."
	@while inotifywait -r -e modify,create,delete $(SOURCEDIR); do \
		make html; \
	done

# Spell check documentation
spellcheck:
	@echo "Checking spelling..."
	@aspell --mode=sgml --check $(SOURCEDIR)/**/*.rst
	@aspell --mode=sgml --check $(SOURCEDIR)/**/*.md

# Statistics about documentation
stats:
	@echo "Documentation statistics:"
	@find $(SOURCEDIR) -name "*.rst" -o -name "*.md" | wc -l | xargs echo "Total files:"
	@find $(SOURCEDIR) -name "*.rst" -exec wc -w {} + | tail -1 | awk '{print "Total words: " $$1}'
	@find $(SOURCEDIR) -name "*.rst" -exec wc -l {} + | tail -1 | awk '{print "Total lines: " $$1}'

# Catch-all target: route all unknown targets to Sphinx using the new
# "make mode" option.  $(O) is meant as a shortcut for $(SPHINXOPTS).
%: Makefile
	@$(SPHINXBUILD) -M $@ "$(SOURCEDIR)" "$(BUILDDIR)" $(SPHINXOPTS) $(O)
# Excel Power Query Extractor Documentation

This directory contains the complete documentation for Excel Power Query Extractor, built using Sphinx with MyST Markdown support.

## Documentation Structure

```
docs/
├── index.rst                 # Main documentation index
├── conf.py                   # Sphinx configuration
├── requirements.txt          # Documentation dependencies
├── Makefile                  # Build automation
├── _static/                  # Static assets (CSS, JS, images)
├── _templates/               # Custom templates
├── scripts/                  # Documentation generation scripts
├── user/                     # User documentation
├── developer/                # Developer documentation
├── administrator/            # Administrator documentation
├── tutorials/                # Step-by-step tutorials
├── reference/                # Reference materials
└── changelog.md              # Version history
```

## Building Documentation

### Prerequisites

1. **Python 3.9+** with pip
2. **Sphinx and extensions** (install from requirements.txt)
3. **System dependencies** (for PDF generation):
   - LaTeX distribution (TeX Live, MiKTeX, or MacTeX)
   - Graphviz (for diagrams)
   - Pandoc (for format conversion)

### Quick Start

```bash
# Install documentation dependencies
cd docs
pip install -r requirements.txt

# Build HTML documentation
make html

# View documentation
open _build/html/index.html
```

### Available Build Targets

| Target | Description | Output |
|--------|-------------|--------|
| `html` | HTML documentation | `_build/html/` |
| `pdf` | PDF documentation | `_build/latex/*.pdf` |
| `epub` | EPUB e-book | `_build/epub/*.epub` |
| `livehtml` | Live-reload development server | `http://localhost:8000` |
| `check` | Link checking and validation | `_build/linkcheck/` |
| `clean` | Clean build directory | - |

### Development Workflow

```bash
# Start live-reload server for development
make livehtml

# Generate API documentation from source
make apidoc

# Generate dynamic content (configs, benchmarks, etc.)
make generate-all

# Full production build with validation
make prod

# Check for issues
make check
```

## Documentation Sections

### 📚 User Documentation

Complete guides for end users:

- **[Getting Started](user/getting-started.md)** - Installation and first analysis
- **[User Manual](user/user-manual.md)** - Complete feature guide
- **[CLI Reference](user/cli-reference.md)** - Command-line interface
- **[GUI Guide](user/gui-guide.md)** - Graphical interface
- **[Reports](user/reports.md)** - Understanding and customizing reports
- **[Troubleshooting](user/troubleshooting.md)** - Common issues and solutions
- **[FAQ](user/faq.md)** - Frequently asked questions

### 🔧 Developer Documentation

Technical documentation for developers:

- **[API Reference](developer/api-reference.rst)** - Complete API documentation
- **[Architecture](developer/architecture.md)** - System design and components
- **[Development Guide](developer/development-guide.md)** - Setup and contribution
- **[Extensions](developer/extensions.md)** - Plugin development
- **[Code Examples](developer/code-examples.md)** - Practical examples
- **[Performance](developer/performance.md)** - Optimization guidelines

### ⚙️ Administrator Documentation

Deployment and administration guides:

- **[Installation](administrator/installation.md)** - System installation
- **[Configuration](administrator/configuration.md)** - Configuration reference
- **[Security](administrator/security.md)** - Security best practices
- **[Deployment](administrator/deployment.md)** - Production deployment
- **[Monitoring](administrator/monitoring.md)** - System monitoring
- **[Backup & Recovery](administrator/backup-recovery.md)** - Data protection

### 🎓 Tutorials

Step-by-step learning materials:

- **[Basic Analysis](tutorials/basic-analysis.md)** - Your first analysis
- **[Advanced Features](tutorials/advanced-features.md)** - Complex scenarios
- **[Batch Processing](tutorials/batch-processing.md)** - Multiple files
- **[Security Scanning](tutorials/security-scanning.md)** - Security analysis
- **[Report Customization](tutorials/report-customization.md)** - Custom reports
- **[Integration](tutorials/integration.md)** - System integration

### 📖 Reference

Comprehensive reference materials:

- **[M Language](reference/m-language.md)** - Power Query M language
- **[Security Patterns](reference/security-patterns.md)** - Security rules
- **[Configuration Schema](reference/configuration-schema.md)** - Config options
- **[Error Codes](reference/error-codes.md)** - Error reference
- **[Performance Benchmarks](reference/performance-benchmarks.md)** - Performance data
- **[Compatibility](reference/compatibility.md)** - Version compatibility

## Documentation Features

### 🎨 Enhanced Presentation

- **Responsive Design** - Works on desktop, tablet, and mobile
- **Dark/Light Themes** - Automatic theme detection
- **Syntax Highlighting** - Code blocks with proper highlighting
- **Interactive Elements** - Collapsible sections, tabs, and tooltips
- **Search Functionality** - Full-text search across all documentation

### 🔧 Developer Tools

- **Copy Buttons** - One-click code copying
- **API Documentation** - Auto-generated from docstrings
- **Cross-References** - Automatic linking between sections
- **Version Badges** - Version-specific information
- **Performance Metrics** - Build time and size tracking

### 🌐 Multi-Format Output

- **HTML** - Interactive web documentation
- **PDF** - Printable documentation
- **EPUB** - E-book format
- **JSON** - Machine-readable content

### 🔍 Quality Assurance

- **Link Checking** - Automated broken link detection
- **Spell Checking** - Content validation
- **Style Checking** - Consistent formatting
- **Coverage Reports** - Documentation completeness

## Customization

### Themes and Styling

The documentation uses a custom theme based on Read the Docs with:

- **Brand Colors** - Consistent with application branding
- **Custom CSS** - Enhanced styling in `_static/custom.css`
- **Interactive JavaScript** - Enhanced functionality in `_static/custom.js`
- **Responsive Design** - Mobile-friendly layouts

### Configuration

Key configuration options in `conf.py`:

```python
# Project information
project = 'Excel Power Query Extractor'
version = '1.0.0'
release = '1.0.0'

# Extensions
extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.napoleon',
    'myst_parser',
    'sphinx_rtd_theme',
    'sphinx_copybutton',
    'sphinxcontrib.mermaid',
]

# Theme options
html_theme_options = {
    'navigation_depth': 4,
    'collapse_navigation': True,
    'sticky_navigation': True,
}
```

## Contributing to Documentation

### Writing Guidelines

1. **Use Clear Headings** - Hierarchical structure with descriptive titles
2. **Include Examples** - Practical code examples for all features
3. **Cross-Reference** - Link related sections and concepts
4. **Keep Updated** - Maintain accuracy with code changes
5. **Test Instructions** - Verify all examples work correctly

### Markdown Standards

- Use **MyST Markdown** for enhanced features
- Include **code blocks** with language specification
- Add **admonitions** for important information
- Use **tables** for structured data
- Include **diagrams** using Mermaid syntax

### Review Process

1. **Local Testing** - Build and review locally
2. **Link Checking** - Verify all links work
3. **Spell Checking** - Check for typos and grammar
4. **Technical Review** - Verify technical accuracy
5. **User Testing** - Test with actual users

## Deployment

### Automated Deployment

Documentation is automatically built and deployed via GitHub Actions:

- **Pull Requests** - Build preview for review
- **Main Branch** - Deploy to GitHub Pages
- **Releases** - Generate versioned documentation
- **Multi-language** - Support for multiple languages

### Manual Deployment

```bash
# Build for production
make prod

# Deploy to GitHub Pages
make deploy-github

# Deploy to Read the Docs
make deploy-rtd
```

## Maintenance

### Regular Tasks

- **Update Dependencies** - Keep Sphinx and extensions current
- **Check Links** - Regular link validation
- **Update Screenshots** - Keep GUI images current
- **Review Content** - Ensure accuracy with new releases
- **Performance Monitoring** - Track build times and sizes

### Monitoring

- **Build Status** - Monitor CI/CD pipeline
- **User Feedback** - Collect and address user feedback
- **Analytics** - Track documentation usage patterns
- **Error Reporting** - Monitor for broken functionality

## Support

### Getting Help

- **GitHub Issues** - Report documentation bugs
- **Discussions** - Ask questions and get help
- **Wiki** - Community-maintained content
- **Email** - Direct support for complex issues

### Contributing

We welcome contributions to improve the documentation:

1. **Fork** the repository
2. **Create** a feature branch
3. **Make** your changes
4. **Test** the build locally
5. **Submit** a pull request

---

## Quick Reference

### Common Commands

```bash
# Development
make livehtml          # Start development server
make html             # Build HTML documentation
make clean            # Clean build directory

# Quality Assurance
make check            # Check links and validation
make spellcheck       # Check spelling
make stats            # Show documentation statistics

# Production
make prod             # Full production build
make all              # Build all formats
make deploy-github    # Deploy to GitHub Pages
```

### File Locations

- **Configuration**: `conf.py`
- **Main Index**: `index.rst`
- **Styles**: `_static/custom.css`
- **Scripts**: `_static/custom.js`
- **Templates**: `_templates/`
- **Generated**: `_static/generated/`

### Build Outputs

- **HTML**: `_build/html/index.html`
- **PDF**: `_build/latex/*.pdf`
- **EPUB**: `_build/epub/*.epub`
- **Coverage**: `_build/coverage/`

---

**Excel Power Query Extractor Documentation** - Comprehensive, accurate, and user-friendly documentation for all users, developers, and administrators.
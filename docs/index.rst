Excel Power Query Extractor Documentation
=========================================

Welcome to the comprehensive documentation for Excel Power Query Extractor, a powerful tool designed to analyze Excel files (.xlsx, .xlsm, .xlsb) and extract, organize, and document all Power Query connections and their associated M code.

.. toctree::
   :maxdepth: 2
   :caption: User Documentation
   :hidden:

   user/getting-started
   user/cli-reference
   user/user-manual
   user/report-generator-guide
   user/troubleshooting
   user/faq

.. toctree::
   :maxdepth: 2
   :caption: Developer Documentation
   :hidden:

   developer/api-reference
   developer/architecture
   developer/development-guide
   developer/extensions
   developer/code-examples
   developer/performance-optimization
   developer/testing_guide

.. toctree::
   :maxdepth: 2
   :caption: Administrator Documentation
   :hidden:

   administrator/installation
   administrator/configuration
   administrator/security
   administrator/deployment
   administrator/monitoring
   administrator/backup-recovery

.. toctree::
   :maxdepth: 2
   :caption: Tutorials
   :hidden:

   tutorials/basic-analysis
   tutorials/advanced-features
   tutorials/batch-processing
   tutorials/security-scanning
   tutorials/report-customization
   tutorials/integration

.. toctree::
   :maxdepth: 2
   :caption: Reference
   :hidden:

   reference/m-language
   reference/security-patterns
   reference/configuration-schema
   reference/error-codes
   reference/performance
   reference/compatibility

.. toctree::
   :maxdepth: 2
   :caption: Visual Documentation
   :hidden:

   visual/architecture-diagrams

.. toctree::
   :maxdepth: 2
   :caption: Interactive Features
   :hidden:

   interactive/config-generator
   interactive/search

Features
--------

Excel Power Query Extractor provides a comprehensive set of features for analyzing and documenting Excel Power Query connections:

- **Multi-Format Support**: Analyze .xlsx, .xlsm, and .xlsb Excel files
- **Power Query Extraction**: Extract all Power Query connections and M code
- **Dependency Analysis**: Build dependency graphs with cycle detection
- **Security Scanning**: Detect embedded credentials and security vulnerabilities
- **Multiple Interfaces**: CLI, GUI, and REST API interfaces
- **Multi-Format Reports**: Generate reports in JSON, HTML, Excel, and CSV formats
- **Cross-Platform**: Supports Windows, macOS, and Linux
- **Performance Optimized**: Handle large files efficiently with memory management

Quick Start
-----------

Getting started with Excel Power Query Extractor is simple:

.. code-block:: bash

   # Install from PyPI
   pip install excel-pq-extractor

   # Analyze a single Excel file
   excel-pq-extractor analyze myfile.xlsx

   # Analyze with specific output formats
   excel-pq-extractor analyze myfile.xlsx --format json --format html

   # Batch analyze all Excel files in a directory
   excel-pq-extractor batch /path/to/excel/files --recursive

Documentation Sections
----------------------

User Documentation
~~~~~~~~~~~~~~~~~~

Complete guides for end users of Excel Power Query Extractor:

- **Getting Started**: Installation and first analysis
- **User Manual**: Complete feature guide
- **CLI Reference**: Command-line interface documentation
- **Reports**: Understanding and customizing reports
- **Troubleshooting**: Common issues and solutions
- **FAQ**: Frequently asked questions

Developer Documentation
~~~~~~~~~~~~~~~~~~~~~~~

Technical documentation for developers working with Excel Power Query Extractor:

- **API Reference**: Complete API documentation
- **Architecture**: System design and components
- **Development Guide**: Setup and contribution guidelines
- **Extensions**: Plugin development and customization
- **Code Examples**: Practical implementation patterns
- **Performance**: Optimization guidelines and best practices

Administrator Documentation
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Deployment and administration guides for system administrators:

- **Installation**: System installation procedures
- **Configuration**: Configuration reference and best practices
- **Security**: Security best practices and compliance
- **Deployment**: Production deployment strategies
- **Monitoring**: System monitoring and maintenance
- **Backup & Recovery**: Data protection procedures

Tutorials
~~~~~~~~~

Step-by-step learning materials for all skill levels:

- **Basic Analysis**: Your first analysis tutorial
- **Advanced Features**: Complex scenarios and use cases
- **Batch Processing**: Processing multiple files
- **Security Scanning**: Security analysis workflows
- **Report Customization**: Creating branded reports
- **Integration**: Embedding in existing workflows

Reference
~~~~~~~~~

Comprehensive reference materials:

- **M Language**: Power Query M language reference
- **Security Patterns**: Security rules and patterns
- **Configuration Schema**: Configuration options reference
- **Error Codes**: Error reference and solutions
- **Performance Benchmarks**: Performance data and system requirements
- **Compatibility**: Version compatibility matrix

Support and Community
---------------------

Need help with Excel Power Query Extractor?

- **Documentation**: You are here - comprehensive documentation
- **GitHub Issues**: Report bugs and request features at https://github.com/excel-pq-extractor/excel-pq-extractor/issues
- **Discussions**: Community support and questions at https://github.com/excel-pq-extractor/excel-pq-extractor/discussions
- **Email**: Direct support for enterprise customers

Contributing
------------

We welcome contributions to Excel Power Query Extractor! Please see our `Contributing Guide <developer/development-guide.html>`_ for details on:

1. Forking the repository
2. Creating feature branches
3. Making changes
4. Adding tests
5. Submitting pull requests

License
-------

This project is licensed under the MIT License - see the `LICENSE <https://github.com/excel-pq-extractor/excel-pq-extractor/blob/main/LICENSE>`_ file for details.

Indices and Tables
------------------

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
"""
Setup script for Excel Power Query Extractor.

This file provides backward compatibility for systems that don't support pyproject.toml.
The primary build configuration is in pyproject.toml.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the contents of README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

# Read requirements from requirements.txt
requirements = []
with open("requirements.txt", "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#"):
            requirements.append(line)

setup(
    name="excel-pq-extractor",
    version="1.0.0",
    author="Excel PQ Extractor Team",
    author_email="support@excel-pq-extractor.com",
    description="Excel Power Query Extractor and Analyzer - Extract, analyze, and document Power Query connections from Excel files",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/excel-pq-extractor/excel-pq-extractor",
    project_urls={
        "Bug Tracker": "https://github.com/excel-pq-extractor/excel-pq-extractor/issues",
        "Documentation": "https://excel-pq-extractor.readthedocs.io",
        "Source Code": "https://github.com/excel-pq-extractor/excel-pq-extractor",
    },
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Office/Business :: Financial :: Spreadsheet",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Utilities",
    ],
    python_requires=">=3.9",
    install_requires=requirements,
    extras_require={
        "gui": ["customtkinter>=5.2.0"],
        "api": ["fastapi>=0.100.0", "uvicorn>=0.23.0", "httpx>=0.24.0"],
        "visualization": ["plotly>=5.15.0"],
        "windows": ["xlwings>=0.30.0", "pythonnet>=3.0.0"],
        "all": [
            "customtkinter>=5.2.0",
            "fastapi>=0.100.0",
            "uvicorn>=0.23.0",
            "httpx>=0.24.0",
            "plotly>=5.15.0",
            "xlwings>=0.30.0",
            "pythonnet>=3.0.0",
        ],
        "dev": [
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.1.0",
            "pytest-benchmark>=4.0.0",
            "pytest-mock>=3.11.0",
            "black>=23.7.0",
            "ruff>=0.0.280",
            "mypy>=1.5.0",
            "pre-commit>=3.3.0",
            "sphinx>=7.1.0",
            "sphinx-rtd-theme>=1.3.0",
            "myst-parser>=2.0.0",
            "pyinstaller>=5.13.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "excel-pq-extractor=excel_pq_extractor.main:main",
            "epqe=excel_pq_extractor.main:main",
        ],
    },
    keywords="excel power-query m-language data-analysis etl",
    include_package_data=True,
    zip_safe=False,
)
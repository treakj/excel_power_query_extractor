#!/usr/bin/env python3
"""
Build script for Excel Power Query Extractor.

This script provides automated building, testing, and packaging
for the Excel Power Query Extractor application.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path


def run_command(command: str, cwd: Path = None) -> int:
    """Run a shell command and return the exit code."""
    print(f"Running: {command}")
    result = subprocess.run(command, shell=True, cwd=cwd)
    return result.returncode


def clean_build():
    """Clean build artifacts."""
    print("Cleaning build artifacts...")
    
    # Directories to clean
    clean_dirs = [
        "build",
        "dist", 
        "*.egg-info",
        "__pycache__",
        ".pytest_cache",
        "htmlcov",
        ".coverage",
        ".mypy_cache",
        ".ruff_cache"
    ]
    
    for pattern in clean_dirs:
        if run_command(f"rm -rf {pattern}") != 0:
            # Try Windows command if Unix fails
            run_command(f"rmdir /s /q {pattern} 2>nul || del /q {pattern} 2>nul || echo Cleaned {pattern}")


def install_dependencies():
    """Install project dependencies."""
    print("Installing dependencies...")
    
    # Install with Poetry if available, otherwise use pip
    if run_command("poetry --version") == 0:
        return run_command("poetry install --extras all")
    else:
        return run_command("pip install -e .[all]")


def run_tests():
    """Run the test suite."""
    print("Running tests...")
    return run_command("pytest --cov=src/excel_pq_extractor --cov-report=html --cov-report=term")


def run_linting():
    """Run code quality checks."""
    print("Running code quality checks...")
    
    commands = [
        "black --check src tests",
        "ruff check src tests", 
        "mypy src"
    ]
    
    for command in commands:
        if run_command(command) != 0:
            return 1
    
    return 0


def build_package():
    """Build the Python package."""
    print("Building package...")
    
    if run_command("poetry --version") == 0:
        return run_command("poetry build")
    else:
        return run_command("python -m build")


def build_binary():
    """Build standalone binary with PyInstaller."""
    print("Building standalone binary...")
    
    # Create PyInstaller spec if it doesn't exist
    spec_file = Path("excel_pq_extractor.spec")
    if not spec_file.exists():
        print("Creating PyInstaller spec file...")
        run_command("pyi-makespec --onefile --name excel-pq-extractor src/excel_pq_extractor/main.py")
    
    return run_command("pyinstaller excel_pq_extractor.spec")


def run_benchmarks():
    """Run performance benchmarks."""
    print("Running benchmarks...")
    return run_command("pytest tests/benchmarks/ --benchmark-only")


def generate_docs():
    """Generate documentation."""
    print("Generating documentation...")
    
    docs_dir = Path("docs")
    if docs_dir.exists():
        return run_command("sphinx-build -b html docs docs/_build/html")
    else:
        print("Documentation directory not found, skipping...")
        return 0


def main():
    """Main build script entry point."""
    parser = argparse.ArgumentParser(description="Build script for Excel Power Query Extractor")
    
    parser.add_argument("--clean", action="store_true", help="Clean build artifacts")
    parser.add_argument("--install", action="store_true", help="Install dependencies")
    parser.add_argument("--test", action="store_true", help="Run tests")
    parser.add_argument("--lint", action="store_true", help="Run linting")
    parser.add_argument("--package", action="store_true", help="Build Python package")
    parser.add_argument("--binary", action="store_true", help="Build standalone binary")
    parser.add_argument("--benchmark", action="store_true", help="Run benchmarks")
    parser.add_argument("--docs", action="store_true", help="Generate documentation")
    parser.add_argument("--all", action="store_true", help="Run all build steps")
    
    args = parser.parse_args()
    
    # If no specific arguments, show help
    if not any(vars(args).values()):
        parser.print_help()
        return 0
    
    # Change to project root directory
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    exit_code = 0
    
    try:
        if args.clean or args.all:
            clean_build()
        
        if args.install or args.all:
            if install_dependencies() != 0:
                print("Failed to install dependencies")
                exit_code = 1
        
        if args.lint or args.all:
            if run_linting() != 0:
                print("Linting failed")
                exit_code = 1
        
        if args.test or args.all:
            if run_tests() != 0:
                print("Tests failed")
                exit_code = 1
        
        if args.benchmark:
            if run_benchmarks() != 0:
                print("Benchmarks failed")
                exit_code = 1
        
        if args.package or args.all:
            if build_package() != 0:
                print("Package build failed")
                exit_code = 1
        
        if args.binary:
            if build_binary() != 0:
                print("Binary build failed")
                exit_code = 1
        
        if args.docs or args.all:
            if generate_docs() != 0:
                print("Documentation generation failed")
                exit_code = 1
        
        if exit_code == 0:
            print("Build completed successfully!")
        else:
            print("Build completed with errors!")
    
    except KeyboardInterrupt:
        print("\nBuild interrupted by user")
        exit_code = 130
    
    except Exception as e:
        print(f"Build failed with error: {e}")
        exit_code = 1
    
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
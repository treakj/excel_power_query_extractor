#!/usr/bin/env python3
"""
CLI Examples for Excel Power Query Analyzer

This script demonstrates various CLI usage patterns and automation scenarios.
"""

import subprocess
import sys
from pathlib import Path


def run_command(command: str, description: str = None) -> bool:
    """Run a CLI command and display results."""
    if description:
        print(f"\n{'='*60}")
        print(f"Example: {description}")
        print(f"Command: {command}")
        print(f"{'='*60}")
    
    try:
        result = subprocess.run(
            command.split(),
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode == 0:
            print("✓ Success")
            if result.stdout:
                print("Output:")
                print(result.stdout)
        else:
            print("✗ Failed")
            if result.stderr:
                print("Error:")
                print(result.stderr)
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("✗ Command timed out")
        return False
    except Exception as e:
        print(f"✗ Error running command: {e}")
        return False


def main():
    """Run CLI examples."""
    print("Excel Power Query Analyzer - CLI Examples")
    print("=" * 50)
    
    # Check if CLI is available
    try:
        result = subprocess.run(
            ["excel-pq-analyzer", "--version"],
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            print("Error: excel-pq-analyzer CLI not found or not working")
            print("Please install the package first: pip install excel-pq-extractor")
            sys.exit(1)
        
        print(f"CLI Version: {result.stdout.strip()}")
        
    except FileNotFoundError:
        print("Error: excel-pq-analyzer command not found")
        print("Please install the package first: pip install excel-pq-extractor")
        sys.exit(1)
    
    # Example commands
    examples = [
        # Basic analysis
        {
            "command": "excel-pq-analyzer analyze sample.xlsx",
            "description": "Basic file analysis"
        },
        
        # Multiple formats
        {
            "command": "excel-pq-analyzer analyze sample.xlsx --format html,json,pdf",
            "description": "Generate multiple report formats"
        },
        
        # Batch processing
        {
            "command": "excel-pq-analyzer batch ./sample-files/ --recursive",
            "description": "Batch process files recursively"
        },
        
        # File comparison
        {
            "command": "excel-pq-analyzer compare old.xlsx new.xlsx --format html",
            "description": "Compare two Excel files"
        },
        
        # File validation
        {
            "command": "excel-pq-analyzer validate sample.xlsx --check-security",
            "description": "Validate file with security checks"
        },
        
        # File information
        {
            "command": "excel-pq-analyzer info sample.xlsx --detailed",
            "description": "Show detailed file information"
        },
        
        # Configuration management
        {
            "command": "excel-pq-analyzer config show",
            "description": "Show current configuration"
        },
        
        # Report templates
        {
            "command": "excel-pq-analyzer report list",
            "description": "List available report formats"
        },
        
        # JSON output
        {
            "command": "excel-pq-analyzer analyze sample.xlsx --json --quiet",
            "description": "JSON output for scripting"
        },
        
        # Performance benchmark
        {
            "command": "excel-pq-analyzer benchmark sample.xlsx --iterations 3",
            "description": "Benchmark file processing performance"
        },
        
        # Shell completion
        {
            "command": "excel-pq-analyzer completion bash",
            "description": "Generate bash completion script"
        }
    ]
    
    # Run examples (but skip if sample files don't exist)
    sample_file = Path("sample.xlsx")
    if not sample_file.exists():
        print("\nNote: Sample files not found. Creating mock examples...")
        print("To run actual examples, place Excel files in the current directory.")
        
        # Show command examples without running them
        for example in examples:
            print(f"\n{'='*60}")
            print(f"Example: {example['description']}")
            print(f"Command: {example['command']}")
            print(f"{'='*60}")
            print("(Skipped - sample files not available)")
    else:
        # Run actual examples
        successful = 0
        total = len(examples)
        
        for example in examples:
            if run_command(example["command"], example["description"]):
                successful += 1
        
        print(f"\n{'='*60}")
        print(f"Examples completed: {successful}/{total} successful")
        print(f"{'='*60}")


def automation_examples():
    """Show automation script examples."""
    print("\nAutomation Examples:")
    print("=" * 30)
    
    # Bash script example
    bash_script = '''#!/bin/bash
# Batch process Excel files and generate reports

echo "Processing Excel files..."
for file in *.xlsx; do
    if [ -f "$file" ]; then
        echo "Analyzing: $file"
        excel-pq-analyzer analyze "$file" --format html,json --quiet
        
        if [ $? -eq 0 ]; then
            echo "✓ Success: $file"
        else
            echo "✗ Failed: $file"
        fi
    fi
done

echo "Generating summary report..."
excel-pq-analyzer batch . --format html --output ./reports/
'''
    
    print("Bash Automation Script:")
    print(bash_script)
    
    # Python automation example
    python_script = '''#!/usr/bin/env python3
import subprocess
import json
from pathlib import Path

def analyze_excel_files(directory):
    """Analyze all Excel files in directory."""
    results = []
    
    for excel_file in Path(directory).glob("*.xlsx"):
        print(f"Analyzing: {excel_file}")
        
        # Run analysis with JSON output
        result = subprocess.run([
            "excel-pq-analyzer", "analyze", str(excel_file),
            "--json", "--quiet"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            data = json.loads(result.stdout)
            results.append(data)
            print(f"✓ Success: {data['summary']['queries_count']} queries found")
        else:
            print(f"✗ Failed: {excel_file}")
    
    return results

# Usage
if __name__ == "__main__":
    results = analyze_excel_files("./excel-files/")
    print(f"Processed {len(results)} files successfully")
'''
    
    print("\nPython Automation Script:")
    print(python_script)
    
    # CI/CD example
    cicd_example = '''# GitHub Actions Workflow
name: Excel Analysis
on: [push, pull_request]

jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Setup Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install excel-pq-extractor
    
    - name: Validate configuration
      run: |
        excel-pq-analyzer config validate
    
    - name: Analyze Excel files
      run: |
        excel-pq-analyzer batch ./excel-files/ --format json --no-dependencies
    
    - name: Upload reports
      uses: actions/upload-artifact@v2
      with:
        name: analysis-reports
        path: output/
'''
    
    print("\nCI/CD Integration (GitHub Actions):")
    print(cicd_example)


if __name__ == "__main__":
    main()
    automation_examples()
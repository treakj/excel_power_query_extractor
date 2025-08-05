# Advanced Features Tutorial

This tutorial explores the advanced features of Excel Power Query Extractor, including dependency analysis, performance optimization, and custom configurations. You'll learn how to leverage these features for complex analysis scenarios.

## Prerequisites

Before starting this tutorial, ensure you have:

- Excel Power Query Extractor installed ([Installation Guide](../user/getting-started.md))
- Completed the [Basic Analysis Tutorial](basic-analysis.md)
- An Excel file with complex Power Query connections
- Basic familiarity with command-line interfaces

## Tutorial Overview

In this tutorial, you will:

1. Analyze complex dependency relationships
2. Optimize performance for large files
3. Configure custom analysis settings
4. Use advanced CLI features
5. Implement custom security patterns
6. Generate specialized reports

## Step 1: Complex Dependency Analysis

### Creating Complex Dependencies

Let's create an Excel file with complex dependency relationships:

1. **Open Excel** and create a new workbook
2. **Add sample data** in Sheet1:
   ```
   A1: Product    B1: Category    C1: Sales    D1: Date
   A2: Widget A   B2: Electronics C2: 1000     D2: 2025-01-01
   A3: Widget B   B3: Clothing    C3: 1500     D3: 2025-01-02
   A4: Widget C   B4: Electronics C4: 2000     D4: 2025-01-03
   ```

3. **Create multiple Power Query connections**:

   **Query 1 - RawData**:
   ```text
   let
       Source = Excel.CurrentWorkbook(){[Name="Table1"]}[Content],
       #"Changed Type" = Table.TransformColumnTypes(Source,{{"Product", type text}, {"Category", type text}, {"Sales", Int64.Type}, {"Date", type date}})
   in
       #"Changed Type"
   ```

   **Query 2 - ElectronicsData**:
   ```text
   let
       Source = RawData,
       #"Filtered Rows" = Table.SelectRows(Source, each [Category] = "Electronics")
   in
       #"Filtered Rows"
   ```

   **Query 3 - ClothingData**:
   ```text
   let
       Source = RawData,
       #"Filtered Rows" = Table.SelectRows(Source, each [Category] = "Clothing")
   in
       #"Filtered Rows"
   ```

   **Query 4 - SummaryData**:
   ```text
   let
       Source = ElectronicsData,
       #"Grouped Rows" = Table.Group(Source, {"Category"}, {{"Total Sales", each List.Sum([Sales]), type nullable number}})
   in
       #"Grouped Rows"
   ```

   **Query 5 - CombinedAnalysis**:
   ```text
   let
       Source = Table.Combine({ElectronicsData, ClothingData}),
       #"Grouped Rows" = Table.Group(Source, {"Category"}, {{"Total Sales", each List.Sum([Sales]), type nullable number}})
   in
       #"Grouped Rows"
   ```

4. **Save the file** as `complex-dependencies.xlsx`

### Analyzing Dependencies

```bash
# Analyze with detailed dependency information
excel-pq-extractor analyze complex-dependencies.xlsx --format html,json --save-analysis dependencies-analysis.json
```

### Understanding Complex Dependencies

The analysis will reveal:

- **Multiple dependency levels**: RawData → ElectronicsData → SummaryData
- **Shared dependencies**: Both ElectronicsData and ClothingData depend on RawData
- **Merged dependencies**: CombinedAnalysis depends on both ElectronicsData and ClothingData

### Visualizing Dependency Graphs

The HTML report will show a visual dependency graph:

```
RawData
├── ElectronicsData
│   └── SummaryData
├── ClothingData
└── CombinedAnalysis (also depends on ElectronicsData)
```

## Step 2: Performance Optimization

### Large File Analysis

For large Excel files, use performance optimization options:

```bash
# Optimize for large files
excel-pq-extractor analyze large-file.xlsx \
  --timeout 7200 \
  --format json \
  --no-security \
  --save-analysis large-analysis.json
```

### Memory Management

Configure memory usage for large files:

```bash
# Set environment variables for memory optimization
export EXCEL_PQ_PROCESSING_MAX_MEMORY_MB=8192
export EXCEL_PQ_PROCESSING_CONCURRENT_FILES=2
export EXCEL_PQ_CACHING_ENABLED=true

# Run analysis with optimized settings
excel-pq-extractor analyze large-file.xlsx --format json
```

### Streaming Processing

Enable streaming for very large files:

```bash
# Enable streaming processing
excel-pq-extractor analyze huge-file.xlsx \
  --config config/streaming.yaml \
  --format json
```

Create `config/streaming.yaml`:
```yaml
processing:
  enable_streaming: true
  chunk_size_mb: 50
  max_memory_mb: 4096

caching:
  enabled: true
  max_size_mb: 2000
```

## Step 3: Custom Configuration

### Environment-Specific Settings

Create custom configuration files for different environments:

**Production Configuration (`config/production.yaml`)**:
```yaml
processing:
  max_file_size_mb: 200
  timeout_seconds: 7200
  concurrent_files: 10

security:
  scan_enabled: true
  risk_thresholds:
    low: 0.2
    medium: 0.5
    high: 0.8

logging:
  level: "WARNING"
  file_enabled: true
```

**Development Configuration (`config/development.yaml`)**:
```yaml
processing:
  max_file_size_mb: 50
  timeout_seconds: 300
  concurrent_files: 2

security:
  scan_enabled: true
  risk_thresholds:
    low: 0.3
    medium: 0.6
    high: 0.8

logging:
  level: "DEBUG"
  file_enabled: true
  console_enabled: true
```

### Using Custom Configuration

```bash
# Use production configuration
excel-pq-extractor analyze file.xlsx --config config/production.yaml

# Use development configuration
excel-pq-extractor analyze file.xlsx --config config/development.yaml
```

## Step 4: Advanced CLI Features

### Custom Output Formats

Generate reports in multiple formats simultaneously:

```bash
# Generate all supported formats
excel-pq-extractor analyze file.xlsx \
  --format json,html,excel,csv,pdf,markdown \
  --output ./reports/
```

### Batch Processing with Advanced Options

Process multiple files with custom settings:

```bash
# Batch process with advanced options
excel-pq-extractor batch ./excel-files/ \
  --recursive \
  --pattern "*.xlsx" \
  --format json,html \
  --parallel 10 \
  --max-files 100 \
  --timeout 1800 \
  --output ./batch-reports/
```

### File Validation and Preprocessing

Validate files before analysis:

```bash
# Validate file integrity
excel-pq-extractor validate complex-file.xlsx \
  --check-security \
  --check-performance

# Show detailed file information
excel-pq-extractor info complex-file.xlsx --detailed
```

## Step 5: Custom Security Patterns

### Creating Custom Security Patterns

Create custom security patterns for organization-specific requirements:

**Custom Patterns (`config/security/custom-patterns.yaml`)**:
```yaml
patterns:
  - pattern_id: "internal_api_key"
    name: "Internal API Key Pattern"
    regex_pattern: '["\'](?:internal[_-]?api[_-]?key)["\']\s*[:=]\s*["\'][A-Za-z0-9]{32}["\']'
    severity: "high"
    category: "credentials"
    description: "Detects internal API key patterns"
    recommendation: "Remove hardcoded internal API keys from M code"

  - pattern_id: "database_connection"
    name: "Database Connection String"
    regex_pattern: '["\'](?:connection[_-]?string)["\']\s*[:=]\s*["\'][^"\']*["\']'
    severity: "medium"
    category: "security"
    description: "Detects database connection strings"
    recommendation: "Use secure credential management for database connections"
```

### Using Custom Security Patterns

```bash
# Validate custom security patterns
excel-pq-extractor security validate-config --config-file config/security/custom-patterns.yaml

# Scan with custom patterns
excel-pq-extractor security scan file.xlsx \
  --config-file config/security/custom-patterns.yaml \
  --format html,json \
  --output ./security-reports/
```

## Step 6: Specialized Reporting

### Custom Report Templates

Create custom report templates for specific needs:

**Executive Summary Template (`templates/executive-summary.html`)**:
```html
<!DOCTYPE html>
<html>
<head>
    <title>Executive Summary - {{ file_name }}</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .header { background-color: #f0f0f0; padding: 20px; border-radius: 5px; }
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }
        .metric { background-color: #e8f4f8; padding: 15px; border-radius: 5px; text-align: center; }
        .risk-high { color: #d32f2f; }
        .risk-medium { color: #f57c00; }
        .risk-low { color: #388e3c; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Executive Summary</h1>
        <p>File: {{ file_name }}</p>
        <p>Analysis Date: {{ analysis_date }}</p>
    </div>
    
    <div class="metrics">
        <div class="metric">
            <h3>Queries Found</h3>
            <p>{{ query_count }}</p>
        </div>
        <div class="metric">
            <h3>Security Risk</h3>
            <p class="risk-{{ risk_level }}">{{ risk_score }}/10.0</p>
        </div>
        <div class="metric">
            <h3>Dependencies</h3>
            <p>{{ dependency_count }}</p>
        </div>
        <div class="metric">
            <h3>Processing Time</h3>
            <p>{{ processing_time }}s</p>
        </div>
    </div>
    
    <h2>Key Findings</h2>
    <ul>
        {% for finding in security_findings %}
        <li class="risk-{{ finding.severity }}">{{ finding.description }}</li>
        {% endfor %}
    </ul>
</body>
</html>
```

### Using Custom Templates

```bash
# Generate report with custom template
excel-pq-extractor report generate analysis-data.json \
  --template executive-summary \
  --format html \
  --output executive-report.html
```

## Step 7: Integration with External Tools

### API Integration

Use the REST API for programmatic access:

```python
import requests
import json

# Upload file for analysis
with open('file.xlsx', 'rb') as f:
    files = {'file': f}
    data = {
        'include_security_scan': 'true',
        'include_dependency_analysis': 'true'
    }
    
    response = requests.post(
        'http://localhost:8000/analyze',
        files=files,
        data=data
    )
    
    if response.status_code == 200:
        results = response.json()
        print(f"Analysis completed: {results['query_count']} queries found")
    else:
        print(f"Analysis failed: {response.text}")
```

### Database Integration

Store analysis results in a database:

```python
import sqlite3
import json

def store_analysis_results(analysis_file, db_path):
    """Store analysis results in database."""
    # Load analysis data
    with open(analysis_file, 'r') as f:
        data = json.load(f)
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create table if not exists
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_results (
            id INTEGER PRIMARY KEY,
            filename TEXT,
            timestamp DATETIME,
            query_count INTEGER,
            security_score REAL,
            has_dependencies BOOLEAN,
            raw_data TEXT
        )
    ''')
    
    # Insert data
    cursor.execute('''
        INSERT INTO analysis_results 
        (filename, timestamp, query_count, security_score, has_dependencies, raw_data)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        data['metadata']['file_info']['path'],
        data['generation_timestamp'],
        len(data['queries']),
        data['security']['risk_score'],
        len(data['dependencies']['edges']) > 0 if data['dependencies'] else False,
        json.dumps(data)
    ))
    
    conn.commit()
    conn.close()

# Store results
store_analysis_results('analysis-data.json', 'analysis.db')
```

## Common Advanced Scenarios

### Scenario 1: Enterprise Security Compliance

For enterprise environments requiring compliance reporting:

```bash
# Comprehensive security analysis for compliance
excel-pq-extractor security scan enterprise-file.xlsx \
  --include-credentials \
  --include-vulnerabilities \
  --include-compliance \
  --include-privacy \
  --severity HIGH \
  --format pdf,html,json \
  --output ./compliance-reports/ \
  --executive-summary
```

### Scenario 2: Performance Benchmarking

Benchmark processing performance:

```bash
# Run performance benchmark
excel-pq-extractor benchmark complex-file.xlsx \
  --iterations 10 \
  --profile \
  --output benchmark-results.json
```

### Scenario 3: Continuous Integration

Integrate with CI/CD pipelines:

```bash
# CI/CD integration script
#!/bin/bash

# Analyze Excel files in repository
excel-pq-extractor batch ./src/excel/ \
  --pattern "*.xlsx" \
  --format json \
  --output ./artifacts/

# Check for security issues
if excel-pq-extractor security scan ./src/excel/*.xlsx --severity HIGH; then
    echo "Security check passed"
else
    echo "Security issues found"
    exit 1
fi
```

## Troubleshooting Advanced Issues

### Issue: Memory Exhaustion

**Symptoms**: Process crashes with memory errors

**Solutions**:
```bash
# Reduce memory usage
export EXCEL_PQ_PROCESSING_MAX_MEMORY_MB=2048
export EXCEL_PQ_PROCESSING_CONCURRENT_FILES=1

# Enable streaming
excel-pq-extractor analyze large-file.xlsx \
  --config config/streaming.yaml \
  --no-security
```

### Issue: Complex Dependency Cycles

**Symptoms**: Circular dependency warnings

**Solutions**:
```bash
# Analyze with detailed dependency information
excel-pq-extractor analyze file.xlsx --format html --save-analysis detailed-analysis.json

# Review dependency graph in HTML report to identify cycles
```

### Issue: Custom Pattern Validation

**Symptoms**: Custom security patterns not detected

**Solutions**:
```bash
# Validate custom patterns
excel-pq-extractor security validate-config --config-file custom-patterns.yaml

# List available patterns to verify loading
excel-pq-extractor security list-patterns --category credentials
```

## Best Practices for Advanced Usage

### Performance Optimization

1. **Use appropriate file formats**: Process .xlsx files for better performance
2. **Enable caching**: Use disk caching for repeated analyses
3. **Limit concurrent processing**: Adjust based on system resources
4. **Use streaming**: Enable for very large files

### Security Best Practices

1. **Regular pattern updates**: Keep security patterns current
2. **Custom organization patterns**: Implement organization-specific patterns
3. **Severity thresholds**: Set appropriate risk thresholds
4. **Audit logging**: Enable comprehensive audit logging

### Configuration Management

1. **Environment-specific configs**: Use different configs for dev/prod
2. **Version control**: Track configuration changes
3. **Backup configurations**: Regularly backup config files
4. **Validate changes**: Always validate after configuration changes

## Next Steps

Now that you've completed the advanced features tutorial, explore these specialized topics:

### 🎯 **Specialized Analysis**
- [Security Scanning Tutorial](security-scanning.md) - Deep dive into security analysis
- [Batch Processing Tutorial](batch-processing.md) - Analyze multiple files efficiently
- [Report Customization Tutorial](report-customization.md) - Create branded reports

### 🔧 **Integration & Automation**
- [Integration Tutorial](integration.md) - Integrate with other systems
- [Python API Tutorial](../developer/code-examples.md) - Use the Python API
- [Automation Scripts](../administrator/monitoring.md) - Automate analysis workflows

### 📊 **Specialized Reporting**
- [Report Generator Guide](../user/report-generator-guide.md) - Advanced reporting features
- [Template Customization](../user/report-generator-guide.md#custom-template-creation) - Create custom templates
- [Dashboard Integration](../developer/code-examples.md#dashboard-integration) - Build dashboards

## Summary

In this tutorial, you learned how to:

✅ **Analyze complex dependencies** between Power Query connections  
✅ **Optimize performance** for large files and complex workloads  
✅ **Configure custom settings** for different environments  
✅ **Use advanced CLI features** for specialized analysis  
✅ **Implement custom security patterns** for organization needs  
✅ **Generate specialized reports** with custom templates  
✅ **Integrate with external tools** and systems  

You're now ready to tackle complex analysis scenarios and leverage the full power of Excel Power Query Extractor!

## Practice Exercises

Try these exercises to reinforce your learning:

### Exercise 1: Dependency Complexity
Create an Excel file with circular dependencies and analyze how the tool handles them. Document the findings and suggest refactoring approaches.

### Exercise 2: Performance Tuning
Benchmark the same file with different configuration settings. Document performance differences and recommend optimal settings.

### Exercise 3: Custom Security Patterns
Create custom security patterns for your organization's specific requirements. Test them with sample files containing those patterns.

### Exercise 4: Integration Workflow
Create a complete workflow that analyzes Excel files, stores results in a database, and generates custom reports based on the findings.

---

**Congratulations!** 🎉 You've successfully completed the Advanced Features Tutorial. You now have the skills to handle complex analysis scenarios and optimize Excel Power Query Extractor for your specific needs.
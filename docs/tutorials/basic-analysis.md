# Basic Analysis Tutorial

This tutorial will guide you through performing your first Excel Power Query analysis using Excel Power Query Extractor. You'll learn how to analyze Excel files, understand the results, and generate reports.

## Prerequisites

Before starting this tutorial, ensure you have:

- Excel Power Query Extractor installed ([Installation Guide](../user/getting-started.md#installation))
- An Excel file with Power Query connections (we'll create one if needed)
- Basic familiarity with Excel and Power Query

## Tutorial Overview

In this tutorial, you will:

1. Create a sample Excel file with Power Query connections
2. Perform basic analysis using the CLI
3. Understand the analysis results
4. Generate and interpret reports
5. Explore advanced analysis options

## Step 1: Prepare Sample Data

### Option A: Use Your Own Excel File

If you already have an Excel file with Power Query connections, you can use it for this tutorial. Make sure it contains at least one Power Query connection.

### Option B: Create a Sample Excel File

Let's create a simple Excel file with Power Query connections:

1. **Open Excel** and create a new workbook
2. **Add sample data** in Sheet1:
   ```
   A1: Name     B1: Age    C1: Department
   A2: John     B2: 30     C2: IT
   A3: Jane     B3: 25     C3: HR
   A4: Bob      B4: 35     C4: Finance
   ```

3. **Create a Power Query connection**:
   - Go to **Data** → **Get Data** → **From Other Sources** → **Blank Query**
   - In the Power Query Editor, replace the content with:
     ```text
     let
         Source = Excel.CurrentWorkbook(){[Name="Table1"]}[Content],
         #"Changed Type" = Table.TransformColumnTypes(Source,{{"Name", type text}, {"Age", Int64.Type}, {"Department", type text}})
     in
         #"Changed Type"
     ```
   - Name the query "EmployeeData"
   - Click **Close & Load**

4. **Create another Power Query connection**:
   - Go to **Data** → **Get Data** → **From Other Sources** → **Blank Query**
   - In the Power Query Editor, enter:
     ```text
     let
         Source = EmployeeData,
         #"Filtered Rows" = Table.SelectRows(Source, each [Age] > 28)
     in
         #"Filtered Rows"
     ```
   - Name the query "SeniorEmployees"
   - Click **Close & Load**

5. **Save the file** as `sample-analysis.xlsx`

## Step 2: Basic Analysis

Now let's analyze our Excel file using Excel Power Query Extractor.

### Command Line Analysis

Open a terminal or command prompt and navigate to the directory containing your Excel file:

```bash
# Basic analysis
excel-pq-extractor analyze sample-analysis.xlsx
```

You should see output similar to:
```
Analyzing: sample-analysis.xlsx
Processing file...
✓ Analysis completed successfully

Analysis Summary:
File: sample-analysis.xlsx
Processing Time: 2.34s
Queries Found: 2
Security Risk Score: 1.2/10.0
Dependencies: 1
Circular Dependencies: 0

Generated Reports:
  JSON: output/analysis_sample-analysis.json
```

### Understanding the Output

The analysis provides several key metrics:

- **Queries Found**: Number of Power Query connections detected (2 in our example)
- **Security Risk Score**: Overall security risk assessment (1.2/10.0 is low risk)
- **Dependencies**: Number of dependency relationships between queries
- **Circular Dependencies**: Number of circular reference loops (0 is good)

## Step 3: Generate Enhanced Reports

Let's generate more detailed reports in different formats:

```bash
# Generate HTML and JSON reports
excel-pq-extractor analyze sample-analysis.xlsx --format html,json
```

This creates:
- `output/analysis_sample-analysis.json` - Machine-readable data
- `output/analysis_sample-analysis.html` - Interactive web report

### Exploring the HTML Report

Open the HTML report in your web browser. You'll see several sections:

#### Executive Summary
- File information and processing statistics
- Quick overview of findings
- Risk assessment summary

#### Query Inventory
A detailed list of all Power Query connections:

| Query Name | Type | Status | Last Refresh |
|------------|------|--------|--------------|
| EmployeeData | table | Ready | 2025-01-15 10:30:00 |
| SeniorEmployees | table | Ready | 2025-01-15 10:30:00 |

#### M Code Analysis
Syntax-highlighted M language code for each query:

**EmployeeData Query:**
```text
let
    Source = Excel.CurrentWorkbook(){[Name="Table1"]}[Content],
    #"Changed Type" = Table.TransformColumnTypes(Source,{{"Name", type text}, {"Age", Int64.Type}, {"Department", type text}})
in
    #"Changed Type"
```

**SeniorEmployees Query:**
```text
let
    Source = EmployeeData,
    #"Filtered Rows" = Table.SelectRows(Source, each [Age] > 28)
in
    #"Filtered Rows"
```

#### Dependency Graph
Visual representation showing that `SeniorEmployees` depends on `EmployeeData`:

```
EmployeeData → SeniorEmployees
```

#### Security Analysis
Security findings and risk assessment (should show low risk for our sample).

## Step 4: Understanding the JSON Report

The JSON report contains structured data that can be processed programmatically. Here's the key structure:

```json
{
  "metadata": {
    "file_info": {
      "path": "sample-analysis.xlsx",
      "size_mb": 0.02,
      "file_type": ".xlsx"
    },
    "worksheet_count": 3,
    "has_macros": false,
    "has_external_connections": true
  },
  "queries": [
    {
      "connection_id": "Query_EmployeeData",
      "name": "EmployeeData",
      "connection_type": "table",
      "m_code_raw": "let\n    Source = Excel.CurrentWorkbook()...",
      "last_refresh": "2025-01-15T10:30:00Z",
      "refresh_status": "Ready"
    },
    {
      "connection_id": "Query_SeniorEmployees", 
      "name": "SeniorEmployees",
      "connection_type": "table",
      "m_code_raw": "let\n    Source = EmployeeData...",
      "last_refresh": "2025-01-15T10:30:00Z",
      "refresh_status": "Ready"
    }
  ],
  "dependencies": {
    "nodes": ["EmployeeData", "SeniorEmployees"],
    "edges": [
      {
        "source_query": "EmployeeData",
        "target_query": "SeniorEmployees",
        "dependency_type": "reference"
      }
    ],
    "cycles": [],
    "root_queries": ["EmployeeData"],
    "leaf_queries": ["SeniorEmployees"]
  },
  "security": {
    "risk_score": 1.2,
    "findings": []
  }
}
```

### Key JSON Sections

- **metadata**: File information and properties
- **queries**: Detailed information about each Power Query connection
- **dependencies**: Relationship mapping between queries
- **security**: Security analysis results and risk assessment

## Step 5: Advanced Analysis Options

### Include Security Scanning

```bash
# Perform comprehensive security analysis
excel-pq-extractor analyze sample-analysis.xlsx --format html,json
```

The security scan checks for:
- Embedded credentials in M code
- Hardcoded file paths
- Potential security vulnerabilities
- Compliance issues

### Skip Certain Analysis Types

```bash
# Skip security scanning for faster processing
excel-pq-extractor analyze sample-analysis.xlsx --no-security

# Skip dependency analysis
excel-pq-extractor analyze sample-analysis.xlsx --no-dependencies

# Skip both for minimal analysis
excel-pq-extractor analyze sample-analysis.xlsx --no-security --no-dependencies
```

### Custom Output Directory

```bash
# Specify custom output directory
excel-pq-extractor analyze sample-analysis.xlsx --output ./my-reports/
```

### Save Analysis Data

```bash
# Save analysis data for later use
excel-pq-extractor analyze sample-analysis.xlsx --save-analysis analysis-data.json
```

## Step 6: Interpreting Results

### Understanding Dependencies

In our example:
- **Root Query**: `EmployeeData` (doesn't depend on other queries)
- **Dependent Query**: `SeniorEmployees` (depends on `EmployeeData`)
- **Dependency Chain**: `EmployeeData` → `SeniorEmployees`

This means:
- If `EmployeeData` fails to refresh, `SeniorEmployees` will also fail
- Changes to `EmployeeData` structure may break `SeniorEmployees`
- For migration, `EmployeeData` must be processed before `SeniorEmployees`

### Security Risk Assessment

Risk scores are calculated based on:
- **0.0-2.0**: Low risk (our example: 1.2)
- **2.1-4.0**: Medium risk
- **4.1-7.0**: High risk  
- **7.1-10.0**: Critical risk

Common security findings include:
- Hardcoded passwords in connection strings
- Embedded API keys
- Unencrypted database connections
- Hardcoded file paths that may expose system structure

### Performance Indicators

The analysis provides performance insights:
- **Processing Time**: How long the analysis took
- **Memory Usage**: Peak memory consumption during analysis
- **File Size**: Size of the Excel file being analyzed

## Step 7: Working with Results

### Using Analysis Data Programmatically

You can load and process the JSON results in your own applications:

```python
import json

# Load analysis results
with open('output/analysis_sample-analysis.json', 'r') as f:
    analysis = json.load(f)

# Extract key information
queries = analysis['queries']
dependencies = analysis['dependencies']
security_score = analysis['security']['risk_score']

print(f"Found {len(queries)} queries")
print(f"Security risk score: {security_score}")

# List all query names
for query in queries:
    print(f"- {query['name']} ({query['connection_type']})")
```

### Generating Additional Reports

```bash
# Generate reports from saved analysis data
excel-pq-extractor report generate analysis-data.json --format pdf,excel
```

## Common Scenarios

### Scenario 1: Documentation

Use Excel Power Query Extractor to document existing Excel files:

```bash
# Generate comprehensive documentation
excel-pq-extractor analyze financial-model.xlsx --format html,excel --save-analysis financial-model-docs.json
```

### Scenario 2: Migration Planning

Before migrating Excel files to a new environment:

```bash
# Analyze dependencies and security
excel-pq-extractor analyze legacy-reports.xlsx --format json
```

Review the dependency graph to understand migration order and security findings to address before migration.

### Scenario 3: Security Audit

Perform security audits on Excel files:

```bash
# Focus on security analysis
excel-pq-extractor security scan sensitive-data.xlsx --include-credentials --include-vulnerabilities --format html
```

### Scenario 4: Quality Assessment

Assess the quality and complexity of Power Query implementations:

```bash
# Comprehensive analysis with performance metrics
excel-pq-extractor analyze complex-model.xlsx --format html --save-analysis quality-assessment.json
```

## Troubleshooting Common Issues

### Issue: "No Power Query connections found"

**Possible causes:**
- File doesn't contain Power Query connections
- File is corrupted or password-protected
- Unsupported Excel format

**Solutions:**
```bash
# Verify file information first
excel-pq-extractor info your-file.xlsx

# Try validation
excel-pq-extractor validate your-file.xlsx
```

### Issue: "Processing timeout"

**Possible causes:**
- Very large Excel file
- Complex Power Query connections
- System resource constraints

**Solutions:**
```bash
# Increase timeout
excel-pq-extractor analyze large-file.xlsx --timeout 3600

# Skip resource-intensive analysis
excel-pq-extractor analyze large-file.xlsx --no-security --no-dependencies
```

### Issue: "Permission denied"

**Possible causes:**
- File is open in Excel
- Insufficient file permissions
- Output directory is read-only

**Solutions:**
- Close the Excel file
- Check file and directory permissions
- Use a different output directory

## Next Steps

Now that you've completed the basic analysis tutorial, explore these advanced topics:

### 🔍 **Advanced Analysis**
- [Security Scanning Tutorial](security-scanning.md) - Deep dive into security analysis
- [Batch Processing Tutorial](batch-processing.md) - Analyze multiple files
- [Report Customization Tutorial](report-customization.md) - Create custom reports

### 🛠️ **Integration**
- [Python API Tutorial](../developer/code-examples.md) - Use the Python API
- [Integration Tutorial](integration.md) - Integrate with other tools
- [Automation Scripts](../administrator/monitoring.md) - Automate analysis workflows

### 📚 **Reference**
- [CLI Reference](../user/cli-reference.md) - Complete command documentation
- [Configuration Guide](../administrator/configuration.md) - Customize behavior
- [Troubleshooting Guide](../user/troubleshooting.md) - Solve common issues

## Summary

In this tutorial, you learned how to:

✅ **Prepare Excel files** with Power Query connections  
✅ **Perform basic analysis** using the command line  
✅ **Generate and interpret reports** in multiple formats  
✅ **Understand dependencies** between queries  
✅ **Assess security risks** in your Excel files  
✅ **Use analysis results** for documentation and planning  

You're now ready to analyze your own Excel files and explore the advanced features of Excel Power Query Extractor!

## Practice Exercises

Try these exercises to reinforce your learning:

### Exercise 1: Complex Dependencies
Create an Excel file with 4-5 Power Query connections that have multiple dependency levels. Analyze the file and draw the dependency graph.

### Exercise 2: Security Analysis
Create a Power Query connection with a hardcoded password or API key. Run a security scan and observe the findings.

### Exercise 3: Batch Analysis
Create multiple Excel files with different Power Query patterns. Use batch processing to analyze them all at once.

### Exercise 4: Report Comparison
Analyze the same file with different options (with/without security, with/without dependencies) and compare the results.

---

**Congratulations!** 🎉 You've successfully completed the Basic Analysis Tutorial. You now have the foundation to effectively use Excel Power Query Extractor for your analysis needs.
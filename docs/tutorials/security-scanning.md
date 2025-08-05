# Security Scanning Tutorial

This tutorial provides comprehensive guidance on performing security scanning with Excel Power Query Extractor. You'll learn how to identify security vulnerabilities, assess risk, and implement security best practices for Power Query connections.

## Prerequisites

Before starting this tutorial, ensure you have:

- Excel Power Query Extractor installed ([Installation Guide](../user/getting-started.md))
- Completed the [Basic Analysis Tutorial](basic-analysis.md)
- Excel files with Power Query connections
- Understanding of basic security concepts

## Tutorial Overview

In this tutorial, you will:

1. Perform basic security scanning
2. Understand security findings and risk assessment
3. Customize security scanning rules
4. Implement security best practices
5. Generate security reports
6. Integrate security scanning into workflows

## Step 1: Basic Security Scanning

### Single File Security Scan

Perform a basic security scan on a single Excel file:

```bash
# Basic security scan
excel-pq-extractor security scan sample-file.xlsx

# Scan with detailed output
excel-pq-extractor security scan sample-file.xlsx \
  --format html,json \
  --output ./security-reports/
```

### Understanding Security Scan Output

The security scan produces several types of output:

#### Security Findings

```json
{
  "findings": [
    {
      "finding_id": "cred_001",
      "severity": "HIGH",
      "category": "credentials",
      "description": "Hardcoded API key detected in M code",
      "location": "Query1.m_code_raw:42",
      "recommendation": "Remove hardcoded API key and use secure credential management",
      "pattern_matched": "\"api_key\": \"sk-AbCdEfGhIjKlMnOpQrStUvWxYz1234567890\"",
      "confidence": 0.95
    },
    {
      "finding_id": "vuln_002",
      "severity": "MEDIUM",
      "category": "vulnerabilities",
      "description": "M code accesses filesystem directly",
      "location": "DataImport.m_code_raw:15",
      "recommendation": "Review file system access patterns and restrict access if possible",
      "pattern_matched": "File.Contents(\"C:\\data\\source.csv\")",
      "confidence": 0.85
    }
  ],
  "risk_score": 7.2,
  "scan_timestamp": "2025-01-15T10:30:00Z",
  "file_info": {
    "path": "sample-file.xlsx",
    "size_mb": 2.5
  }
}
```

#### Security Risk Score

Risk scores are calculated on a scale of 0.0-10.0:

- **0.0-2.0**: Low risk - Minimal security concerns
- **2.1-4.0**: Medium risk - Some security issues to address
- **4.1-7.0**: High risk - Significant security concerns
- **7.1-10.0**: Critical risk - Immediate action required

### Security Scan Options

#### Scan Types

```bash
# Scan for credentials only
excel-pq-extractor security scan sample-file.xlsx \
  --include-credentials

# Scan for vulnerabilities only
excel-pq-extractor security scan sample-file.xlsx \
  --include-vulnerabilities

# Scan for compliance issues only
excel-pq-extractor security scan sample-file.xlsx \
  --include-compliance

# Scan for privacy concerns only
excel-pq-extractor security scan sample-file.xlsx \
  --include-privacy

# Scan for anomalies only
excel-pq-extractor security scan sample-file.xlsx \
  --include-anomalies
```

#### Severity Filtering

```bash
# Report only high and critical findings
excel-pq-extractor security scan sample-file.xlsx \
  --severity HIGH

# Report medium and above findings
excel-pq-extractor security scan sample-file.xlsx \
  --severity MEDIUM

# Report all findings (default)
excel-pq-extractor security scan sample-file.xlsx \
  --severity LOW
```

#### Format Options

```bash
# Generate HTML security report
excel-pq-extractor security scan sample-file.xlsx \
  --format html \
  --output ./reports/

# Generate multiple formats
excel-pq-extractor security scan sample-file.xlsx \
  --format json,html,pdf \
  --output ./reports/

# Generate executive summary
excel-pq-extractor security scan sample-file.xlsx \
  --executive-summary \
  --format pdf
```

## Step 2: Advanced Security Scanning

### Custom Security Configuration

Create a custom security configuration file:

```yaml
# config/security/custom-security.yaml
security:
  # Enable/disable security features
  scan_enabled: true
  credential_patterns_file: "patterns/credentials.yaml"
  vulnerability_patterns_file: "patterns/vulnerabilities.yaml"
  compliance_patterns_file: "patterns/compliance.yaml"
  
  # Risk thresholds
  risk_thresholds:
    low: 0.3
    medium: 0.6
    high: 0.8
  
  # Security features
  enable_audit_logging: true
  encrypt_sensitive_data: true
  sanitize_output: true
  
  # Compliance frameworks
  compliance_standards:
    - "GDPR"
    - "SOX"
    - "HIPAA"
  
  # Custom patterns
  custom_patterns:
    - pattern_id: "internal_api_key"
      name: "Internal API Key Pattern"
      regex_pattern: '["\'](?:internal[_-]?api[_-]?key)["\']\s*[:=]\s*["\'][A-Za-z0-9_\-]{20,}["\']'
      severity: "HIGH"
      category: "credentials"
      description: "Detects internal API key patterns"
      recommendation: "Remove hardcoded internal API keys from M code"
    
    - pattern_id: "hardcoded_path"
      name: "Hardcoded Path Pattern"
      regex_pattern: '["\'][A-Z]:\\[^"\']*["\']'
      severity: "MEDIUM"
      category: "security"
      description: "Detects hardcoded Windows file paths"
      recommendation: "Use relative paths or parameterized paths"
```

### Using Custom Security Configuration

```bash
# Use custom security configuration
excel-pq-extractor security scan sample-file.xlsx \
  --config-file config/security/custom-security.yaml \
  --format html,json \
  --output ./custom-security-reports/
```

### Multi-File Security Scanning

Scan multiple files for security issues:

```bash
# Scan multiple files
excel-pq-extractor security batch-scan ./excel-files/ \
  --pattern "*.xlsx" \
  --recursive \
  --format html,json \
  --output ./security-reports/

# Scan with specific severity level
excel-pq-extractor security batch-scan ./excel-files/ \
  --severity HIGH \
  --format html \
  --output ./high-risk-reports/

# Generate summary report only
excel-pq-extractor security batch-scan ./excel-files/ \
  --summary-only \
  --format html \
  --output ./security-summary.html
```

### Focused Security Scanning

Perform focused security scans on specific areas:

```bash
# Focus on credentials
excel-pq-extractor security focused-scan sample-file.xlsx \
  --scan-type credentials \
  --detailed \
  --output ./credentials-scan.json

# Focus on vulnerabilities
excel-pq-extractor security focused-scan sample-file.xlsx \
  --scan-type vulnerabilities \
  --format html \
  --output ./vulnerabilities-scan.html

# Focus on compliance
excel-pq-extractor security focused-scan sample-file.xlsx \
  --scan-type compliance \
  --include-recommendations \
  --format pdf \
  --output ./compliance-scan.pdf
```

## Step 3: Understanding Security Findings

### Credential Detection

Common credential patterns detected:

```m
// API Keys
let
    Source = Json.Document(Web.Contents("https://api.example.com/data", 
        [Headers=[Authorization="Bearer sk-AbCdEfGhIjKlMnOpQrStUvWxYz1234567890"]]))

// Database Connection Strings
let
    Source = Sql.Database("server.database.windows.net", "mydb", 
        [Username="user", Password="secret-password-123"])

// File Paths with Credentials
let
    Source = Csv.Document(File.Contents("\\server\share\data.csv?username=admin&password=supersecret"))

// Hardcoded Tokens
let
    token = "ya29.AHES6Zk234kjl234lkj234lkj234lkj234lkj234="
```

### Vulnerability Detection

Common vulnerabilities detected:

```m
// Direct File System Access
let
    Source = Folder.Files("C:\Users\Administrator\Documents\Data\")

// Unencrypted External Connections
let
    Source = Web.Contents("http://insecure-api.example.com/data")

// Suspicious Function Usage
let
    Source = Excel.Workbook(File.Contents("C:\shared\secret-data.xlsx"))

// Circular Dependencies
let
    Query1 = Query2,
    Query2 = Query1
```

### Compliance Violations

Common compliance issues detected:

```m
// GDPR Violations - Personal Data Exposure
let
    Source = Table.FromRows({{"John Doe", "123-45-6789", "john@email.com"}}, {"Name", "SSN", "Email"})

// SOX Violations - Financial Data Exposure
let
    Source = Table.FromRows({{"Revenue", 1000000, "SecretAccount123"}}, {"Metric", "Value", "Account"})

// HIPAA Violations - Healthcare Data Exposure
let
    Source = Table.FromRows({{"Patient1", "DiagnosisX", "123456789"}}, {"Patient", "Diagnosis", "MRN"})
```

### Privacy Concerns

Common privacy issues detected:

```m
// Embedded Device Identifiers
let
    Source = Table.FromRows({{"Device1", "MAC:00:11:22:33:44:55"}}, {"Device", "Identifier"})

// Network Information Exposure
let
    Source = Web.Contents("http://192.168.1.100/internal-api/data")

// Location Data Exposure
let
    Source = Table.FromRows({{"Employee1", "Building A, Floor 3, Room 301"}}, {"Employee", "Location"})
```

## Step 4: Custom Security Patterns

### Creating Custom Patterns

Create custom security patterns for organization-specific needs:

```yaml
# config/security/patterns/custom.yaml
patterns:
  # Organization-specific API key pattern
  - pattern_id: "org_api_key"
    name: "Organization API Key Pattern"
    regex_pattern: '["\'](?:org[_-]?api[_-]?key)["\']\s*[:=]\s*["\'][A-Za-z0-9_\-]{20,}["\']'
    severity: "HIGH"
    category: "credentials"
    description: "Detects organization-specific API key patterns"
    recommendation: "Remove hardcoded organization API keys and use secure credential management"

  # Custom database connection pattern
  - pattern_id: "custom_db_connection"
    name: "Custom DB Connection Pattern"
    regex_pattern: '["\'](?:custom[_-]?db)["\']\s*[:=]\s*["\'][^"\']*["\']'
    severity: "MEDIUM"
    category: "security"
    description: "Detects custom database connection patterns"
    recommendation: "Review custom database connections for security compliance"

  # Legacy system access pattern
  - pattern_id: "legacy_system"
    name: "Legacy System Access Pattern"
    regex_pattern: '(?:\\\\legacy-server\\|http://legacy-app\.)'
    severity: "HIGH"
    category: "security"
    description: "Detects access to deprecated legacy systems"
    recommendation: "Migrate from legacy systems to modern alternatives"
```

### Managing Security Patterns

```bash
# List available security patterns
excel-pq-extractor security list-patterns

# List patterns by category
excel-pq-extractor security list-patterns --category credentials

# List patterns by severity
excel-pq-extractor security list-patterns --severity HIGH

# Validate custom patterns
excel-pq-extractor security validate-config --patterns-only

# Add custom patterns
excel-pq-extractor security add-patterns config/security/patterns/custom.yaml
```

### Pattern Testing

Test security patterns with sample M code:

```python
# test_patterns.py
import re
import yaml
from pathlib import Path

def test_security_patterns(pattern_file: Path, test_code_file: Path):
    """Test security patterns against sample M code."""
    
    # Load patterns
    with open(pattern_file, 'r') as f:
        patterns = yaml.safe_load(f)
    
    # Load test code
    with open(test_code_file, 'r') as f:
        test_code = f.read()
    
    # Test each pattern
    for pattern in patterns.get('patterns', []):
        matches = re.findall(pattern['regex_pattern'], test_code, re.IGNORECASE)
        if matches:
            print(f"Pattern '{pattern['name']}' matched:")
            for match in matches:
                print(f"  - {match}")
        else:
            print(f"Pattern '{pattern['name']}' - No matches found")

# Run pattern testing
# test_security_patterns(
#     Path("config/security/patterns/custom.yaml"),
#     Path("samples/test-m-code.m")
# )
```

## Step 5: Security Reporting

### Custom Security Reports

Generate specialized security reports:

```bash
# Generate executive summary
excel-pq-extractor security report security-scan.json \
  --executive-summary \
  --format pdf \
  --output executive-security-report.pdf

# Generate detailed technical report
excel-pq-extractor security report security-scan.json \
  --detailed \
  --format html \
  --output technical-security-report.html

# Generate compliance report
excel-pq-extractor security report security-scan.json \
  --include-compliance \
  --format pdf,excel \
  --output compliance-report.pdf
```

### Report Customization

Customize security reports with templates:

```html
<!-- templates/security/executive-summary.html -->
<!DOCTYPE html>
<html>
<head>
    <title>Security Executive Summary</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .header { background-color: #2c3e50; color: white; padding: 20px; border-radius: 5px; }
        .risk-score { font-size: 2em; font-weight: bold; }
        .risk-high { color: #e74c3c; }
        .risk-medium { color: #f39c12; }
        .risk-low { color: #27ae60; }
        .findings-table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        .findings-table th, .findings-table td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        .findings-table th { background-color: #f2f2f2; }
        .high { background-color: #fadbd8; }
        .medium { background-color: #fdebd0; }
        .low { background-color: #d5f5e3; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Security Executive Summary</h1>
        <p>File: {{ file_info.path }}</p>
        <p>Date: {{ scan_timestamp }}</p>
    </div>
    
    <div class="risk-overview">
        <h2>Risk Assessment</h2>
        <p class="risk-score risk-{{ risk_level }}">Overall Risk Score: {{ risk_score }}/10.0</p>
        <p>Total Findings: {{ findings|length }}</p>
    </div>
    
    <div class="findings-summary">
        <h2>Key Findings</h2>
        <table class="findings-table">
            <thead>
                <tr>
                    <th>Severity</th>
                    <th>Category</th>
                    <th>Description</th>
                    <th>Recommendation</th>
                </tr>
            </thead>
            <tbody>
                {% for finding in findings[:10] %}
                <tr class="{{ finding.severity|lower }}">
                    <td>{{ finding.severity }}</td>
                    <td>{{ finding.category }}</td>
                    <td>{{ finding.description }}</td>
                    <td>{{ finding.recommendation }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    
    <div class="recommendations">
        <h2>Immediate Actions</h2>
        <ul>
            {% for recommendation in recommendations %}
            <li>{{ recommendation }}</li>
            {% endfor %}
        </ul>
    </div>
</body>
</html>
```

### Security Dashboard

Create interactive security dashboards:

```python
# security_dashboard.py
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import json

def create_security_dashboard(scan_results_file: str, output_file: str):
    """Create interactive security dashboard."""
    
    # Load scan results
    with open(scan_results_file, 'r') as f:
        scan_results = json.load(f)
    
    # Create dashboard
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            "Risk Score Distribution",
            "Finding Categories",
            "Severity Breakdown",
            "Compliance Status"
        )
    )
    
    # Risk score gauge
    fig.add_trace(
        go.Indicator(
            mode="gauge+number",
            value=scan_results["risk_score"],
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Overall Risk Score"},
            gauge={
                'axis': {'range': [0, 10]},
                'bar': {'color': "red" if scan_results["risk_score"] > 7 else "orange" if scan_results["risk_score"] > 4 else "green"},
                'steps': [
                    {'range': [0, 3], 'color': "lightgreen"},
                    {'range': [3, 7], 'color': "orange"},
                    {'range': [7, 10], 'color': "red"}
                ]
            }
        ),
        row=1, col=1
    )
    
    # Finding categories
    categories = {}
    for finding in scan_results["findings"]:
        category = finding["category"]
        categories[category] = categories.get(category, 0) + 1
    
    fig.add_trace(
        go.Bar(
            x=list(categories.keys()),
            y=list(categories.values()),
            name="Categories"
        ),
        row=1, col=2
    )
    
    # Severity breakdown
    severities = {}
    for finding in scan_results["findings"]:
        severity = finding["severity"]
        severities[severity] = severities.get(severity, 0) + 1
    
    fig.add_trace(
        go.Pie(
            labels=list(severities.keys()),
            values=list(severities.values()),
            name="Severities"
        ),
        row=2, col=1
    )
    
    # Compliance status (mock data)
    compliance_data = {
        "GDPR": "Compliant" if scan_results["risk_score"] < 5 else "Non-Compliant",
        "SOX": "Compliant" if scan_results["risk_score"] < 6 else "Non-Compliant",
        "HIPAA": "Compliant" if scan_results["risk_score"] < 4 else "Non-Compliant"
    }
    
    fig.add_trace(
        go.Table(
            header=dict(values=["Standard", "Status"]),
            cells=dict(values=[
                list(compliance_data.keys()),
                list(compliance_data.values())
            ])
        ),
        row=2, col=2
    )
    
    fig.update_layout(
        title_text="Security Analysis Dashboard",
        height=800
    )
    
    # Save dashboard
    fig.write_html(output_file)
    print(f"Dashboard saved to {output_file}")

# Create dashboard
# create_security_dashboard("security-scan.json", "security-dashboard.html")
```

## Step 6: Integration with Security Workflows

### CI
# Report Generator Guide

This guide provides comprehensive information about the report generation capabilities of Excel Power Query Extractor. It covers all supported report formats, customization options, template management, and advanced reporting features.

## Table of Contents

1. [Overview](#overview)
2. [Supported Report Formats](#supported-report-formats)
3. [Report Generation Commands](#report-generation-commands)
4. [Report Customization](#report-customization)
5. [Template Management](#template-management)
6. [Advanced Reporting Features](#advanced-reporting-features)
7. [Report Distribution](#report-distribution)
8. [Automation](#automation)
9. [Best Practices](#best-practices)
10. [Troubleshooting](#troubleshooting)

## Overview

Excel Power Query Extractor provides powerful reporting capabilities that allow you to generate detailed, customizable reports in multiple formats. The reporting system is designed to present analysis results in ways that are appropriate for different audiences and use cases.

### Key Features

- **Multi-Format Support**: Generate reports in JSON, HTML, Excel, CSV, PDF, and Markdown formats
- **Template System**: Customize report appearance and content using templates
- **Interactive Reports**: HTML reports with interactive visualizations and filtering
- **Export Capabilities**: Export reports for sharing and presentation
- **Automation Support**: Integrate report generation into automated workflows
- **Custom Branding**: Apply organization-specific branding to reports

### Report Types

1. **Analysis Reports**: Comprehensive reports from file analysis
2. **Security Reports**: Detailed security findings and recommendations
3. **Comparison Reports**: Side-by-side file comparison results
4. **Summary Reports**: High-level overviews for executives
5. **Detailed Reports**: In-depth technical analysis

## Supported Report Formats

### JSON Format

JSON reports provide structured, machine-readable data that can be easily processed by other tools and applications.

```bash
# Generate JSON report
excel-pq-extractor analyze myfile.xlsx --format json

# Generate JSON report with custom output
excel-pq-extractor analyze myfile.xlsx --format json --output ./reports/
```

**Features**:
- Structured data format
- Easy to parse programmatically
- Contains all analysis details
- Suitable for integration with other systems

**Use Cases**:
- Integration with other tools
- Automated processing
- Data analysis and visualization
- API responses

### HTML Format

HTML reports provide interactive, web-based presentations with visualizations and detailed information.

```bash
# Generate HTML report
excel-pq-extractor analyze myfile.xlsx --format html

# Generate HTML report with custom output
excel-pq-extractor analyze myfile.xlsx --format html --output ./reports/
```

**Features**:
- Interactive dashboard interface
- Syntax highlighting for M code
- Visual dependency graphs
- Searchable content
- Export options
- Responsive design

**Use Cases**:
- Interactive analysis
- Presentations to stakeholders
- Technical documentation
- Web-based reporting

### Excel Format

Excel reports present data in familiar spreadsheet format with multiple worksheets.

```bash
# Generate Excel report
excel-pq-extractor analyze myfile.xlsx --format excel

# Generate Excel report with custom output
excel-pq-extractor analyze myfile.xlsx --format excel --output ./reports/
```

**Features**:
- Multiple worksheets for different data types
- Formatted tables with styling
- Charts and visualizations
- Filterable data
- Familiar interface for Excel users

**Use Cases**:
- Sharing with non-technical stakeholders
- Further analysis in Excel
- Integration with existing Excel workflows
- Data validation and verification

### CSV Format

CSV reports provide simple, tabular data that can be easily imported into other applications.

```bash
# Generate CSV report
excel-pq-extractor analyze myfile.xlsx --format csv

# Generate CSV report with custom output
excel-pq-extractor analyze myfile.xlsx --format csv --output ./reports/
```

**Features**:
- Simple tabular format
- Easy to import into databases
- Compatible with most data analysis tools
- Lightweight file size

**Use Cases**:
- Data import into databases
- Statistical analysis
- Integration with BI tools
- Batch processing

### PDF Format

PDF reports provide print-ready, portable documents with consistent formatting.

```bash
# Generate PDF report
excel-pq-extractor analyze myfile.xlsx --format pdf

# Generate PDF report with custom output
excel-pq-extractor analyze myfile.xlsx --format pdf --output ./reports/
```

**Features**:
- Print-ready formatting
- Consistent appearance across platforms
- Professional presentation
- Secure document distribution
- Offline viewing

**Use Cases**:
- Formal documentation
- Executive presentations
- Audit trails
- External distribution

### Markdown Format

Markdown reports provide lightweight, text-based documentation that can be easily converted to other formats.

```bash
# Generate Markdown report
excel-pq-extractor analyze myfile.xlsx --format markdown

# Generate Markdown report with custom output
excel-pq-extractor analyze myfile.xlsx --format markdown --output ./reports/
```

**Features**:
- Lightweight text format
- Easy to version control
- Convertible to other formats
- Readable in plain text
- Supports rich text elements

**Use Cases**:
- Technical documentation
- Version-controlled reports
- Wiki integration
- Developer documentation

## Report Generation Commands

### Basic Report Generation

Generate reports from analysis results:

```bash
# Generate report during analysis
excel-pq-extractor analyze myfile.xlsx --format html

# Generate multiple formats
excel-pq-extractor analyze myfile.xlsx --format json --format html --format excel

# Generate report with custom output directory
excel-pq-extractor analyze myfile.xlsx --format html --output ./my-reports/
```

### Report Generation from Saved Data

Generate reports from previously saved analysis data:

```bash
# Generate report from saved analysis
excel-pq-extractor report generate analysis.json --format html

# Generate multiple formats from saved data
excel-pq-extractor report generate analysis.json --format html --format pdf

# Generate report with custom template
excel-pq-extractor report generate analysis.json --format html --template executive
```

### Security Reports

Generate specialized security reports:

```bash
# Generate security report from scan results
excel-pq-extractor security report security_scan.json --format html

# Generate executive summary
excel-pq-extractor security report security_scan.json --executive-summary --format pdf

# Include recommendations
excel-pq-extractor security report security_scan.json --include-recommendations --format html
```

### Comparison Reports

Generate reports from file comparisons:

```bash
# Generate comparison report
excel-pq-extractor compare old.xlsx new.xlsx --output comparison.html --format html

# Generate detailed comparison
excel-pq-extractor compare old.xlsx new.xlsx --detailed --output detailed-comparison.html --format html
```

## Report Customization

### Template Selection

Choose from built-in templates:

```bash
# List available templates
excel-pq-extractor report list

# List templates for specific format
excel-pq-extractor report list --format html

# Generate report with specific template
excel-pq-extractor report generate analysis.json --format html --template executive
```

### Interactive Customization

Customize reports interactively:

```bash
# Interactive customization
excel-pq-extractor report generate analysis.json --format html --customize
```

### Custom Template Creation

Create custom templates for organization-specific branding:

```html
<!-- templates/custom-executive.html -->
<!DOCTYPE html>
<html>
<head>
    <title>{{ report_title }}</title>
    <style>
        /* Custom CSS for organization branding */
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        .header {
            background-color: #003366;
            color: white;
            padding: 20px;
            text-align: center;
        }
        .content {
            background-color: white;
            padding: 20px;
            margin-top: 20px;
            border-radius: 5px;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>{{ organization_name }} - Power Query Analysis Report</h1>
        <p>Generated on: {{ generation_date }}</p>
    </div>
    
    <div class="content">
        <h2>Executive Summary</h2>
        <p>Files analyzed: {{ file_count }}</p>
        <p>Queries found: {{ query_count }}</p>
        <p>Security risk score: {{ risk_score }}/10</p>
        
        <!-- Add more custom content here -->
    </div>
</body>
</html>
```

### Configuration-Based Customization

Customize reports through configuration:

```yaml
# config/reporting.yaml
reporting:
  default_format: "html"
  template_dir: "./templates"
  output_dir: "./reports"
  include_charts: true
  include_visualizations: true
  compress_large_reports: true
  custom_branding:
    logo_path: "./assets/logo.png"
    organization_name: "My Company"
    report_footer: "Confidential - For Internal Use Only"
```

## Template Management

### Built-in Templates

List and use built-in templates:

```bash
# List all available templates
excel-pq-extractor report list

# List HTML templates
excel-pq-extractor report list --format html

# Generate report with built-in template
excel-pq-extractor report generate analysis.json --format html --template detailed
```

### Custom Template Directory

Configure custom template directory:

```bash
# Set custom template directory
excel-pq-extractor config set reporting.template_dir "./my-templates"

# Generate report with custom template
excel-pq-extractor report generate analysis.json --format html --template my-custom-template
```

### Template Development

Develop custom templates using Jinja2 syntax:

```html
<!-- templates/detailed-analysis.html -->
<!DOCTYPE html>
<html>
<head>
    <title>Detailed Analysis Report</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
</head>
<body>
    <h1>Analysis Report for {{ filename }}</h1>
    
    <div id="summary">
        <h2>Summary</h2>
        <ul>
            <li>File Size: {{ metadata.file_size_mb }} MB</li>
            <li>Worksheets: {{ metadata.worksheet_count }}</li>
            <li>Queries: {{ queries|length }}</li>
            <li>Security Risk: {{ security.risk_score }}/10</li>
        </ul>
    </div>
    
    <div id="queries">
        <h2>Power Query Connections</h2>
        {% for query in queries %}
        <div class="query">
            <h3>{{ query.name }}</h3>
            <p><strong>Type:</strong> {{ query.connection_type }}</p>
            <p><strong>Status:</strong> {{ query.refresh_status }}</p>
            <pre><code class="m-code">{{ query.m_code_raw }}</code></pre>
        </div>
        {% endfor %}
    </div>
    
    <div id="security">
        <h2>Security Findings</h2>
        {% if security.findings %}
        <table>
            <thead>
                <tr>
                    <th>Severity</th>
                    <th>Category</th>
                    <th>Description</th>
                    <th>Recommendation</th>
                </tr>
            </thead>
            <tbody>
                {% for finding in security.findings %}
                <tr>
                    <td>{{ finding.severity }}</td>
                    <td>{{ finding.category }}</td>
                    <td>{{ finding.description }}</td>
                    <td>{{ finding.recommendation }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% else %}
        <p>No security findings detected.</p>
        {% endif %}
    </div>
</body>
</html>
```

## Advanced Reporting Features

### Interactive Visualizations

HTML reports include interactive visualizations:

```bash
# Generate HTML report with visualizations
excel-pq-extractor analyze myfile.xlsx --format html
```

Features include:
- Dependency graphs with zoom and pan
- Security risk score visualizations
- Query complexity charts
- Interactive filtering and sorting

### Export Capabilities

Export report data in various formats:

```bash
# Export to multiple formats
excel-pq-extractor analyze myfile.xlsx --format json --format html --format excel --format csv

# Export with custom naming
excel-pq-extractor analyze myfile.xlsx --format html --output ./reports/analysis_{{date}}.html
```

### Conditional Formatting

Apply conditional formatting based on data:

```html
<!-- templates/conditional-formatting.html -->
<div class="risk-score" style="background-color: 
    {% if security.risk_score > 7 %}#ffcccc
    {% elif security.risk_score > 4 %}#fff2cc
    {% else %}#d9ead3{% endif %};
    padding: 10px; border-radius: 5px;">
    <h3>Security Risk Score: {{ security.risk_score }}/10</h3>
</div>
```

### Data Filtering

Filter report data based on criteria:

```bash
# Generate report with filtered data
excel-pq-extractor report generate analysis.json --format html --filter "severity=HIGH"
```

## Report Distribution

### Email Distribution

Distribute reports via email:

```python
# email_report.py
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email.utils import COMMASPACE
from email import encoders
import os

def send_report_email(report_path, recipients, subject="Power Query Analysis Report"):
    """Send report via email."""
    msg = MIMEMultipart()
    msg['From'] = "reports@company.com"
    msg['To'] = COMMASPACE.join(recipients)
    msg['Subject'] = subject
    
    # Email body
    body = "Please find attached the Power Query analysis report."
    msg.attach(MIMEText(body, 'plain'))
    
    # Attach report
    with open(report_path, "rb") as attachment:
        part = MIMEBase('application', 'octet-stream')
        part.set_payload(attachment.read())
    
    encoders.encode_base64(part)
    part.add_header(
        'Content-Disposition',
        f'attachment; filename= {os.path.basename(report_path)}'
    )
    msg.attach(part)
    
    # Send email
    server = smtplib.SMTP('smtp.company.com', 587)
    server.starttls()
    server.login("reports@company.com", "password")
    server.send_message(msg)
    server.quit()

# Usage
send_report_email("./reports/analysis.html", ["manager@company.com", "team@company.com"])
```

### Web Publishing

Publish reports to web servers:

```bash
# Copy reports to web directory
cp ./reports/*.html /var/www/html/reports/

# Or use rsync for synchronization
rsync -av ./reports/ user@webserver:/var/www/html/reports/
```

### Cloud Storage

Upload reports to cloud storage:

```bash
# Upload to AWS S3
aws s3 cp ./reports/ s3://company-reports/power-query/ --recursive

# Upload to Google Cloud Storage
gsutil cp ./reports/* gs://company-reports/power-query/

# Upload to Azure Blob Storage
az storage blob upload-batch \
  --destination reports \
  --source ./reports/ \
  --account-name mystorageaccount
```

## Automation

### Scheduled Reporting

Set up scheduled report generation:

```bash
# Create daily report script
cat > /usr/local/bin/daily-report.sh << 'EOF'
#!/bin/bash

# Generate daily report
excel-pq-extractor batch /data/daily/ \
  --format html \
  --output /reports/daily/$(date +%Y%m%d)/ \
  --recursive

# Send email notification
echo "Daily report generated" | mail -s "Daily Report Complete" team@company.com
EOF

# Schedule daily report generation
echo "0 9 * * * /usr/local/bin/daily-report.sh" | crontab -
```

### Continuous Integration

Integrate reporting into CI/CD pipelines:

```yaml
# .github/workflows/report.yml
name: Generate Reports
on:
  schedule:
    - cron: '0 9 * * 1'  # Weekly on Mondays
  workflow_dispatch:

jobs:
  generate-reports:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install excel-pq-extractor
    
    - name: Generate reports
      run: |
        excel-pq-extractor batch ./test-files/ \
          --format html \
          --format json \
          --output ./reports/
    
    - name: Upload reports
      uses: actions/upload-artifact@v2
      with:
        name: weekly-reports
        path: ./reports/
```

### API Integration

Integrate reporting with external systems via API:

```python
# api_report_integration.py
import requests
import json

def generate_and_upload_report(file_path, api_endpoint):
    """Generate report and upload to external system."""
    # Generate analysis
    result = subprocess.run([
        'excel-pq-extractor', 'analyze', file_path, 
        '--format', 'json',
        '--save-analysis', 'temp_analysis.json'
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        # Read analysis data
        with open('temp_analysis.json', 'r') as f:
            analysis_data = json.load(f)
        
        # Upload to external API
        response = requests.post(
            api_endpoint,
            json=analysis_data,
            headers={'Content-Type': 'application/json'}
        )
        
        return response.status_code == 200
    
    return False
```

## Best Practices

### Report Design

1. **Audience-Appropriate Formats**: Use HTML for technical users, PDF for executives
2. **Consistent Branding**: Apply organization branding consistently
3. **Clear Structure**: Organize information logically with clear headings
4. **Visual Hierarchy**: Use formatting to guide attention to important information
5. **Responsive Design**: Ensure HTML reports work on different devices

### Performance Optimization

1. **Batch Generation**: Generate multiple reports in batch for efficiency
2. **Template Caching**: Cache compiled templates for faster rendering
3. **Compression**: Compress large reports to reduce storage and transfer costs
4. **Selective Data**: Include only necessary data in reports to reduce size
5. **Parallel Processing**: Use parallel processing for multiple report generation

### Security Considerations

1. **Data Sanitization**: Remove sensitive information from reports
2. **Access Control**: Restrict report access to authorized users
3. **Encryption**: Encrypt reports containing sensitive information
4. **Audit Trails**: Log report generation and access
5. **Retention Policies**: Implement report retention and deletion policies

### Automation Best Practices

1. **Error Handling**: Implement robust error handling in automated workflows
2. **Monitoring**: Monitor automated report generation for failures
3. **Notifications**: Send notifications for successful completion or failures
4. **Version Control**: Version control custom templates and scripts
5. **Documentation**: Document automated processes for maintainability

## Troubleshooting

### Common Issues

#### Template Errors

```bash
# Validate template syntax
excel-pq-extractor report generate analysis.json --template my-template --validate

# Check template directory
excel-pq-extractor config show reporting.template_dir
```

#### Format Issues

```bash
# Check supported formats
excel-pq-extractor report list

# Validate format compatibility
excel-pq-extractor report generate analysis.json --format pdf --validate
```

#### Performance Problems

```bash
# Generate smaller reports
excel-pq-extractor report generate analysis.json --format json

# Use compression for large reports
excel-pq-extractor config set reporting.compress_large_reports true
```

### Log Analysis

Analyze report generation logs:

```bash
# Check application logs
tail -f /var/log/excel-pq-extractor/reports.log

# Enable debug logging
excel-pq-extractor report generate analysis.json --log-level DEBUG

# Save logs to file
excel-pq-extractor report generate analysis.json --log-file report-generation.log
```

### Report Validation

Validate generated reports:

```bash
# Check report integrity
excel-pq-extractor report validate generated-report.html

# Validate JSON reports
python -m json.tool generated-report.json

# Validate Excel reports
excel generated-report.xlsx
```

## Conclusion

This report generator guide provides comprehensive information about creating, customizing, and distributing reports with Excel Power Query Extractor. By leveraging these capabilities, you can create professional, informative reports that meet the needs of different stakeholders and use cases.

For more information about specific features, see the related documentation:
- [Getting Started Guide](getting-started.md)
- [User Manual](user-manual.md)
- [CLI Reference](cli-reference.md)
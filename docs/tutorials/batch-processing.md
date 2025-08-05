# Batch Processing Tutorial

This tutorial covers batch processing capabilities of Excel Power Query Extractor, enabling you to analyze multiple Excel files simultaneously. You'll learn how to efficiently process large collections of files, customize batch operations, and manage resources effectively.

## Prerequisites

Before starting this tutorial, ensure you have:

- Excel Power Query Extractor installed ([Installation Guide](../user/getting-started.md))
- Completed the [Basic Analysis Tutorial](basic-analysis.md)
- Multiple Excel files with Power Query connections
- Basic familiarity with command-line interfaces

## Tutorial Overview

In this tutorial, you will:

1. Set up a directory structure for batch processing
2. Process multiple files with basic batch commands
3. Customize batch processing options
4. Handle large-scale batch operations
5. Monitor and manage batch jobs
6. Aggregate and analyze batch results

## Step 1: Directory Setup

### Creating Sample Files

Let's create a directory structure with multiple Excel files:

```bash
# Create directory structure
mkdir -p excel-batch/{department1,department2,department3}

# Create sample files in each directory
# (You can use the sample files from the Basic Analysis Tutorial)
cp sample-analysis.xlsx excel-batch/department1/sales-data.xlsx
cp sample-analysis.xlsx excel-batch/department1/marketing-data.xlsx
cp sample-analysis.xlsx excel-batch/department2/finance-data.xlsx
cp sample-analysis.xlsx excel-batch/department2/hr-data.xlsx
cp sample-analysis.xlsx excel-batch/department3/operations-data.xlsx
cp sample-analysis.xlsx excel-batch/department3/it-data.xlsx
```

### Directory Structure

```
excel-batch/
├── department1/
│   ├── sales-data.xlsx
│   └── marketing-data.xlsx
├── department2/
│   ├── finance-data.xlsx
│   └── hr-data.xlsx
└── department3/
    ├── operations-data.xlsx
    └── it-data.xlsx
```

## Step 2: Basic Batch Processing

### Simple Batch Analysis

Process all Excel files in a directory:

```bash
# Basic batch processing
excel-pq-extractor batch excel-batch/

# With progress tracking
excel-pq-extractor batch excel-batch/ --format json,html
```

### Recursive Directory Processing

Process files in subdirectories:

```bash
# Process recursively
excel-pq-extractor batch excel-batch/ --recursive

# With custom output directory
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --output ./batch-results/
```

### File Pattern Matching

Process specific file types:

```bash
# Process only .xlsx files
excel-pq-extractor batch excel-batch/ --pattern "*.xlsx"

# Process files with specific naming pattern
excel-pq-extractor batch excel-batch/ --pattern "*data*.xlsx"

# Process multiple file types
excel-pq-extractor batch excel-batch/ --pattern "*.{xlsx,xlsm}"
```

## Step 3: Customizing Batch Processing

### Output Format Options

Generate reports in multiple formats:

```bash
# Generate multiple report formats
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --format json,html,excel \
  --output ./reports/
```

### Processing Limits

Control the number of files processed:

```bash
# Limit number of files
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --max-files 10 \
  --format json

# Process with timeout per file
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --timeout 600 \
  --format json
```

### Parallel Processing

Control concurrent file processing:

```bash
# Process 5 files simultaneously
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --parallel 5 \
  --format json

# Process files sequentially
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --parallel 1 \
  --format json
```

## Step 4: Advanced Batch Options

### Security and Dependency Analysis

Control analysis features for batch processing:

```bash
# Include security scanning
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --format json,html \
  --output ./security-reports/

# Skip security scanning for faster processing
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --no-security \
  --format json

# Skip dependency analysis
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --no-dependencies \
  --format json
```

### Custom Configuration

Use custom configuration for batch processing:

```bash
# Use production configuration
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --config config/production.yaml \
  --format json

# Use environment-specific settings
EXCEL_PQ_PROCESSING_CONCURRENT_FILES=20 \
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --format json
```

## Step 5: Large-Scale Batch Processing

### Resource Management

Configure resource usage for large batches:

```bash
# Optimize for large batches
export EXCEL_PQ_PROCESSING_CONCURRENT_FILES=5
export EXCEL_PQ_PROCESSING_MAX_MEMORY_MB=4096
export EXCEL_PQ_CACHING_ENABLED=true

excel-pq-extractor batch large-batch/ \
  --recursive \
  --parallel 5 \
  --format json \
  --output ./large-batch-results/
```

### Progress Monitoring

Monitor batch processing progress:

```bash
# Enable detailed progress tracking
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --format json \
  --output ./results/ \
  --verbose
```

### Error Handling

Handle errors gracefully in batch processing:

```bash
# Continue processing on errors
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --format json \
  --continue-on-error

# Generate error report
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --format json \
  --save-errors error-report.json
```

## Step 6: Batch Results Management

### Consolidated Reporting

Generate consolidated reports from batch results:

```bash
# Generate summary report
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --format json \
  --output ./batch-results/ \
  --generate-summary

# Generate comparison report
excel-pq-extractor batch excel-batch/ \
  --recursive \
  --format json \
  --output ./batch-results/ \
  --generate-comparison
```

### Result Aggregation

Aggregate batch results for analysis:

```python
import json
import os
from pathlib import Path

def aggregate_batch_results(results_dir):
    """Aggregate batch processing results."""
    results = []
    
    # Find all JSON result files
    for json_file in Path(results_dir).rglob("*.json"):
        if "batch-summary" not in json_file.name:
            with open(json_file, 'r') as f:
                data = json.load(f)
                results.append({
                    'file': str(json_file),
                    'query_count': len(data.get('queries', [])),
                    'security_score': data.get('security', {}).get('risk_score', 0),
                    'dependencies': len(data.get('dependencies', {}).get('edges', [])) if data.get('dependencies') else 0,
                    'processing_time': data.get('processing_time', 0)
                })
    
    # Generate summary
    summary = {
        'total_files': len(results),
        'total_queries': sum(r['query_count'] for r in results),
        'average_security_score': sum(r['security_score'] for r in results) / len(results) if results else 0,
        'average_processing_time': sum(r['processing_time'] for r in results) / len(results) if results else 0,
        'files_by_security': {
            'high_risk': len([r for r in results if r['security_score'] > 7.0]),
            'medium_risk': len([r for r in results if 4.0 <= r['security_score'] <= 7.0]),
            'low_risk': len([r for r in results if r['security_score'] < 4.0])
        }
    }
    
    return results, summary

# Aggregate results
results, summary = aggregate_batch_results('./batch-results/')
print(f"Processed {summary['total_files']} files")
print(f"Average security score: {summary['average_security_score']:.2f}")
```

## Step 7: Automated Batch Workflows

### Scheduled Batch Processing

Create scheduled batch processing jobs:

```bash
# Create batch processing script
cat > batch-process.sh << 'EOF'
#!/bin/bash

# Set timestamp
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Create output directory
OUTPUT_DIR="./batch-results/$TIMESTAMP"
mkdir -p $OUTPUT_DIR

# Process files
excel-pq-extractor batch ./excel-files/ \
  --recursive \
  --format json,html \
  --output $OUTPUT_DIR \
  --parallel 10

# Generate summary
echo "Batch processing completed at $(date)" >> $OUTPUT_DIR/batch-log.txt
echo "Processed $(ls $OUTPUT_DIR/*.json | wc -l) files" >> $OUTPUT_DIR/batch-log.txt
EOF

chmod +x batch-process.sh

# Schedule with cron (daily at 2 AM)
echo "0 2 * * * /path/to/batch-process.sh" | crontab -
```

### Batch Processing with Notifications

Add notifications to batch processing:

```python
import subprocess
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def run_batch_with_notification(directory, email_recipients):
    """Run batch processing with email notifications."""
    
    # Run batch processing
    try:
        result = subprocess.run([
            'excel-pq-extractor', 'batch', directory,
            '--recursive', '--format', 'json,html'
        ], capture_output=True, text=True, check=True)
        
        # Send success notification
        send_notification(
            email_recipients,
            "Batch Processing Completed Successfully",
            f"Batch processing of {directory} completed successfully.\n\nOutput: {result.stdout}"
        )
        
    except subprocess.CalledProcessError as e:
        # Send failure notification
        send_notification(
            email_recipients,
            "Batch Processing Failed",
            f"Batch processing of {directory} failed.\n\nError: {e.stderr}"
        )

def send_notification(recipients, subject, message):
    """Send email notification."""
    msg = MIMEMultipart()
    msg['From'] = "batch-processor@company.com"
    msg['To'] = ", ".join(recipients)
    msg['Subject'] = subject
    
    msg.attach(MIMEText(message, 'plain'))
    
    # Send email (configure SMTP settings)
    server = smtplib.SMTP('smtp.company.com', 587)
    server.starttls()
    server.login("batch-processor@company.com", "password")
    server.send_message(msg)
    server.quit()

# Run with notification
# run_batch_with_notification('./excel-files/', ['admin@company.com'])
```

## Common Batch Processing Scenarios

### Scenario 1: Departmental Analysis

Process files organized by department:

```bash
# Process each department separately
for dept in excel-batch/*/; do
    dept_name=$(basename "$dept")
    echo "Processing $dept_name..."
    
    excel-pq-extractor batch "$dept" \
      --format json,html \
      --output "./dept-reports/$dept_name/" \
      --generate-summary
done
```

### Scenario 2: Security Audit Campaign

Perform security audit across all Excel files:

```bash
# Security-focused batch processing
excel-pq-extractor batch ./company-files/ \
  --recursive \
  --pattern "*.xlsx" \
  --format json,html \
  --output ./security-audit/ \
  --parallel 20 \
  --timeout 1800 \
  --generate-summary \
  --save-errors security-errors.json
```

### Scenario 3: Migration Assessment

Assess files for migration readiness:

```bash
# Migration assessment batch processing
excel-pq-extractor batch ./legacy-files/ \
  --recursive \
  --format json \
  --output ./migration-assessment/ \
  --no-security \
  --generate-comparison \
  --save-analysis migration-data.json
```

## Performance Optimization

### Resource Allocation

Optimize resource usage for batch processing:

```bash
# Calculate optimal parallel processing based on CPU cores
CPU_CORES=$(nproc)
OPTIMAL_PARALLEL=$((CPU_CORES * 2))

# Set memory limits based on available RAM
TOTAL_RAM=$(free -m | awk '/^Mem:/{print $2}')
MEMORY_PER_PROCESS=$((TOTAL_RAM / OPTIMAL_PARALLEL))

# Run optimized batch processing
excel-pq-extractor batch ./large-batch/ \
  --recursive \
  --parallel $OPTIMAL_PARALLEL \
  --config config/batch-optimized.yaml \
  --format json
```

Create `config/batch-optimized.yaml`:
```yaml
processing:
  max_file_size_mb: 100
  max_memory_mb: 2048
  timeout_seconds: 1800
  concurrent_files: 10

caching:
  enabled: true
  max_size_mb: 1000

logging:
  level: "INFO"
  file_enabled: true
```

### Monitoring and Metrics

Monitor batch processing performance:

```bash
# Monitor system resources during batch processing
# In one terminal:
excel-pq-extractor batch ./excel-batch/ --recursive --parallel 5

# In another terminal:
watch -n 5 'ps aux | grep excel-pq-extractor | grep -v grep'
```

## Troubleshooting Batch Issues

### Issue: Resource Exhaustion

**Symptoms**: System becomes unresponsive or processes fail with memory errors

**Solutions**:
```bash
# Reduce parallel processing
excel-pq-extractor batch ./excel-batch/ --parallel 2

# Limit memory usage
export EXCEL_PQ_PROCESSING_MAX_MEMORY_MB=2048
export EXCEL_PQ_PROCESSING_CONCURRENT_FILES=2

# Enable streaming for large files
excel-pq-extractor batch ./excel-batch/ \
  --config config/streaming.yaml \
  --parallel 3
```

### Issue: File Access Conflicts

**Symptoms**: Permission errors or file locking issues

**Solutions**:
```bash
# Check for open files
lsof | grep .xlsx

# Process files in smaller batches
excel-pq-extractor batch ./excel-batch/ \
  --max-files 5 \
  --parallel 1

# Use read-only mode
export EXCEL_PQ_EXCEL_USE_COM_INTEGRATION=false
```

### Issue: Inconsistent Results

**Symptoms**: Different results on subsequent runs

**Solutions**:
```bash
# Clear cache between runs
rm -rf .cache/

# Use consistent configuration
excel-pq-extractor batch ./excel-batch/ \
  --config config/consistent.yaml

# Enable detailed logging
excel-pq-extractor batch ./excel-batch/ --verbose
```

## Best Practices for Batch Processing

### Performance Best Practices

1. **Optimize parallel processing**: Match parallel count to system resources
2. **Use appropriate timeouts**: Set realistic timeouts for file processing
3. **Enable caching**: Use caching for repeated batch operations
4. **Monitor resources**: Keep track of CPU, memory, and disk usage

### Data Management Best Practices

1. **Organize input files**: Structure files logically for batch processing
2. **Use descriptive output names**: Include timestamps or batch identifiers
3. **Backup before processing**: Always backup important files
4. **Validate results**: Check batch results for consistency

### Error Handling Best Practices

1. **Use continue-on-error**: Prevent single failures from stopping entire batches
2. **Log errors comprehensively**: Capture detailed error information
3. **Implement retry logic**: Retry failed files automatically
4. **Generate error reports**: Create summary reports of batch errors

## Next Steps

Now that you've completed the batch processing tutorial, explore these related topics:

### 📊 **Analysis & Reporting**
- [Report Customization Tutorial](report-customization.md) - Create custom batch reports
- [Security Scanning Tutorial](security-scanning.md) - Perform batch security analysis
- [Advanced Features Tutorial](advanced-features.md) - Leverage advanced batch options

### 🛠️ **Automation & Integration**
- [Integration Tutorial](integration.md) - Integrate batch processing with other systems
- [Python API Tutorial](../developer/code-examples.md) - Use the Python API for batch processing
- [Monitoring Guide](../administrator/monitoring.md) - Monitor batch processing jobs

### 🎯 **Specialized Use Cases**
- [Enterprise Deployment](../administrator/deployment.md) - Deploy batch processing at scale
- [Configuration Management](../administrator/configuration.md) - Manage batch processing configurations
- [Performance Optimization](../developer/performance-optimization.md) - Optimize batch processing performance

## Summary

In this tutorial, you learned how to:

✅ **Set up directory structures** for batch processing  
✅ **Process multiple files** with basic and advanced options  
✅ **Customize batch operations** for specific requirements  
✅ **Handle large-scale batch processing** with resource management  
✅ **Monitor and manage batch jobs** effectively  
✅ **Aggregate and analyze batch results** programmatically  
✅ **Automate batch workflows** with scheduling and notifications  

You're now ready to efficiently process large collections of Excel files and integrate batch processing into your workflows!

## Practice Exercises

Try these exercises to reinforce your learning:

### Exercise 1: Complex Batch Structure
Create a complex directory structure with 50+ Excel files organized in multiple subdirectories. Process them with different batch configurations and compare performance.

### Exercise 2: Error Handling
Create Excel files that will cause processing errors (corrupted files, unsupported formats). Implement error handling and recovery mechanisms.

### Exercise 3: Performance Tuning
Benchmark batch processing with different parallel counts and memory settings. Document optimal configurations for your system.

### Exercise 4: Automated Workflow
Create a complete automated workflow that monitors a directory for new Excel files, processes them in batches, and sends notifications with results.

---

**Congratulations!** 🎉 You've successfully completed the Batch Processing Tutorial. You now have the skills to efficiently process large collections of Excel files with Excel Power Query Extractor!
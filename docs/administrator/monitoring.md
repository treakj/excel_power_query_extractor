# Monitoring and Maintenance Guide

This guide provides comprehensive information about monitoring and maintaining Excel Power Query Extractor deployments. It covers monitoring strategies, alerting, maintenance procedures, and performance optimization.

## Table of Contents

1. [Monitoring Strategy](#monitoring-strategy)
2. [System Metrics](#system-metrics)
3. [Application Metrics](#application-metrics)
4. [Log Management](#log-management)
5. [Alerting and Notifications](#alerting-and-notifications)
6. [Performance Monitoring](#performance-monitoring)
7. [Maintenance Procedures](#maintenance-procedures)
8. [Backup and Recovery](#backup-and-recovery)
9. [Troubleshooting](#troubleshooting)
10. [Best Practices](#best-practices)

## Monitoring Strategy

### Monitoring Layers

Excel Power Query Extractor should be monitored at multiple layers:

1. **Infrastructure Layer**: Host system resources (CPU, memory, disk, network)
2. **Platform Layer**: Container or process health
3. **Application Layer**: API endpoints, processing jobs, security scans
4. **Business Layer**: Processing throughput, error rates, security findings

### Monitoring Tools

Recommended monitoring stack:

- **Prometheus**: Metrics collection and storage
- **Grafana**: Visualization and dashboards
- **ELK Stack**: Log aggregation and analysis
- **Alertmanager**: Alert routing and management
- **Health Checks**: Application-level health monitoring

### Monitoring Architecture

```
[Application] → [Metrics Exporter] → [Prometheus] → [Grafana]
                                    ↓
                              [Alertmanager] → [Notification Channels]
                              
[Application] → [Log Shipper] → [Elasticsearch] → [Kibana]
```

## System Metrics

### CPU Monitoring

Monitor CPU usage patterns:

```bash
# Check CPU usage
top -p $(pgrep excel-pq-extractor)

# Monitor CPU over time
vmstat 5

# Check CPU per core
mpstat -P ALL 5
```

Key CPU metrics to monitor:
- **CPU Utilization**: Overall CPU usage percentage
- **Load Average**: System load over 1, 5, and 15 minutes
- **Context Switches**: Frequency of process switching
- **Interrupts**: Hardware/software interrupt frequency

### Memory Monitoring

Monitor memory usage and patterns:

```bash
# Check memory usage
ps aux --sort=-%mem | grep excel-pq-extractor

# Monitor memory over time
free -h

# Check memory details
cat /proc/meminfo
```

Key memory metrics to monitor:
- **RSS (Resident Set Size)**: Physical memory used by process
- **VMS (Virtual Memory Size)**: Total virtual memory used
- **Memory Utilization**: Percentage of total system memory
- **Swap Usage**: Amount of swap space being used

### Disk Monitoring

Monitor disk usage and I/O performance:

```bash
# Check disk usage
df -h

# Monitor disk I/O
iostat -x 5

# Check file system usage
du -sh /opt/excel-pq-extractor/*
```

Key disk metrics to monitor:
- **Disk Space**: Available disk space on all mounted volumes
- **I/O Operations**: Read/write operations per second
- **I/O Wait Time**: Time processes wait for I/O operations
- **File Handle Usage**: Number of open file handles

### Network Monitoring

Monitor network connectivity and performance:

```bash
# Check network connections
netstat -tuln | grep :8000

# Monitor network traffic
iftop -i eth0

# Check network statistics
ss -s
```

Key network metrics to monitor:
- **Bandwidth Usage**: Incoming and outgoing network traffic
- **Connection Count**: Number of active connections
- **Error Rates**: Network errors and dropped packets
- **Latency**: Network response times

## Application Metrics

### API Metrics

Monitor API endpoint performance:

```python
from prometheus_client import Counter, Histogram, Gauge

# Define metrics
api_requests_total = Counter(
    'excel_pq_api_requests_total',
    'Total API requests',
    ['method', 'endpoint', 'status']
)

api_request_duration_seconds = Histogram(
    'excel_pq_api_request_duration_seconds',
    'API request duration',
    ['method', 'endpoint']
)

active_processing_jobs = Gauge(
    'excel_pq_active_processing_jobs',
    'Number of active processing jobs'
)
```

Key API metrics to monitor:
- **Request Rate**: Requests per second by endpoint
- **Response Time**: Latency for API responses
- **Error Rate**: HTTP error codes (4xx, 5xx)
- **Throughput**: Data processed per unit time

### Processing Metrics

Monitor file processing performance:

```python
# Processing metrics
files_processed_total = Counter(
    'excel_pq_files_processed_total',
    'Total files processed',
    ['status']
)

processing_duration_seconds = Histogram(
    'excel_pq_processing_duration_seconds',
    'File processing duration',
    ['file_type']
)

average_file_size_bytes = Summary(
    'excel_pq_average_file_size_bytes',
    'Average file size processed'
)
```

Key processing metrics to monitor:
- **Processing Rate**: Files processed per hour
- **Processing Time**: Average time per file
- **Success Rate**: Percentage of successful processing
- **Queue Length**: Number of files waiting to be processed

### Security Metrics

Monitor security scanning performance:

```python
# Security metrics
security_findings_total = Counter(
    'excel_pq_security_findings_total',
    'Total security findings',
    ['severity', 'category']
)

average_risk_score = Summary(
    'excel_pq_average_risk_score',
    'Average security risk score'
)

security_scans_total = Counter(
    'excel_pq_security_scans_total',
    'Total security scans performed'
)
```

Key security metrics to monitor:
- **Finding Rate**: Security findings per scan
- **Risk Score**: Average risk score across scans
- **Scan Performance**: Time to complete security scans
- **Pattern Match Rate**: Frequency of security pattern matches

## Log Management

### Log Configuration

Configure application logging:

```yaml
# config/logging.yaml
logging:
  level: "INFO"
  
  # Console logging
  console:
    enabled: true
    format: "colored"
  
  # File logging
  file:
    enabled: true
    path: "/var/log/excel-pq-extractor/app.log"
    max_size_mb: 100
    backup_count: 10
    format: "json"
  
  # Syslog
  syslog:
    enabled: false
    host: "localhost"
    port: 514
```

### Structured Logging

Use structured logging for better analysis:

```python
import structlog

logger = structlog.get_logger()

# Structured log entry
logger.info(
    "File processed successfully",
    file_path="/path/to/file.xlsx",
    processing_time=15.2,
    query_count=5,
    security_findings=2,
    user_id="user123"
)
```

### Log Rotation

Configure log rotation to manage disk space:

```bash
# Logrotate configuration
cat > /etc/logrotate.d/excel-pq-extractor << 'EOF'
/var/log/excel-pq-extractor/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 644 excel-pq excel-pq
    postrotate
        systemctl reload excel-pq-extractor
    endscript
}
EOF
```

### Centralized Logging

Configure centralized logging with ELK stack:

```yaml
# Filebeat configuration
filebeat.inputs:
- type: log
  enabled: true
  paths:
    - /var/log/excel-pq-extractor/*.log
  fields:
    service: excel-pq-extractor
    environment: production
  processors:
    - add_host_metadata: ~
    - add_cloud_metadata: ~

output.elasticsearch:
  hosts: ["elasticsearch:9200"]
  index: "excel-pq-extractor-%{+yyyy.MM.dd}"
```

## Alerting and Notifications

### Alert Configuration

Configure alerts for critical issues:

```yaml
# Alert rules configuration
alerts:
  # System alerts
  - name: "High CPU Usage"
    condition: "cpu_usage > 80"
    duration: "5m"
    severity: "warning"
    notification_channels: ["slack", "email"]
  
  - name: "Low Disk Space"
    condition: "disk_usage > 90"
    duration: "1m"
    severity: "critical"
    notification_channels: ["pagerduty", "slack"]
  
  # Application alerts
  - name: "High Error Rate"
    condition: "error_rate > 5"
    duration: "10m"
    severity: "warning"
    notification_channels: ["slack"]
  
  - name: "API Unavailable"
    condition: "api_up == 0"
    duration: "1m"
    severity: "critical"
    notification_channels: ["pagerduty", "slack", "email"]
```

### Alertmanager Configuration

Configure Alertmanager for notification routing:

```yaml
# alertmanager.yml
route:
  group_by: ['alertname']
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 1h
  receiver: 'default'

receivers:
- name: 'default'
  slack_configs:
  - api_url: 'https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK'
    channel: '#alerts'
    send_resolved: true
  
  email_configs:
  - to: 'alerts@company.com'
    send_resolved: true
    smarthost: 'smtp.company.com:587'
    auth_username: 'alertmanager'
    auth_password: 'password'
```

### Custom Alert Scripts

Create custom alert scripts for specific conditions:

```python
#!/usr/bin/env python3
# custom_alerts.py

import requests
import smtplib
from email.mime.text import MIMEText

def check_processing_queue():
    """Check if processing queue is backing up."""
    try:
        response = requests.get("http://localhost:8000/metrics")
        # Parse metrics and check queue length
        # Send alert if queue exceeds threshold
        pass
    except Exception as e:
        send_alert("Processing queue check failed", str(e))

def send_alert(subject, message):
    """Send alert notification."""
    # Send to Slack
    slack_webhook = "https://hooks.slack.com/services/YOUR/WEBHOOK"
    payload = {
        "text": f"{subject}\n{message}",
        "channel": "#alerts"
    }
    requests.post(slack_webhook, json=payload)
    
    # Send email
    msg = MIMEText(message)
    msg['Subject'] = subject
    msg['From'] = "alerts@company.com"
    msg['To'] = "ops-team@company.com"
    
    server = smtplib.SMTP('smtp.company.com', 587)
    server.starttls()
    server.login("alerts@company.com", "password")
    server.send_message(msg)
    server.quit()

if __name__ == "__main__":
    check_processing_queue()
```

## Performance Monitoring

### Performance Metrics Collection

Enable performance monitoring in configuration:

```yaml
# config/performance.yaml
performance:
  enable_monitoring: true
  metrics_collection_interval: 30
  
  # Memory management
  memory_warning_threshold: 0.8
  memory_critical_threshold: 0.9
  
  # CPU monitoring
  cpu_warning_threshold: 0.75
  cpu_critical_threshold: 0.9
  
  # Performance profiling
  enable_profiling: false
  profile_output_dir: "/var/log/excel-pq-extractor/profiles"
```

### Resource Usage Profiling

Profile resource usage for optimization:

```python
import cProfile
import psutil
import time

class PerformanceProfiler:
    def __init__(self):
        self.process = psutil.Process()
    
    def start_profiling(self):
        """Start performance profiling."""
        self.start_time = time.time()
        self.start_memory = self.process.memory_info().rss
    
    def end_profiling(self):
        """End performance profiling."""
        end_time = time.time()
        end_memory = self.process.memory_info().rss
        
        duration = end_time - self.start_time
        memory_used = end_memory - self.start_memory
        
        return {
            "duration_seconds": duration,
            "memory_used_bytes": memory_used,
            "cpu_percent": self.process.cpu_percent()
        }
    
    def profile_function(self, func, *args, **kwargs):
        """Profile a specific function."""
        profiler = cProfile.Profile()
        result = profiler.runcall(func, *args, **kwargs)
        profiler.dump_stats(f"profile_{int(time.time())}.prof")
        return result
```

### Performance Optimization

Monitor and optimize performance:

```bash
# Monitor performance metrics
curl -s http://localhost:8000/metrics | grep excel_pq

# Profile specific operations
python -m cProfile -o profile_output.prof processing_script.py

# Analyze profile results
python -c "
import pstats
stats = pstats.Stats('profile_output.prof')
stats.sort_stats('cumulative')
stats.print_stats(20)
"
```

## Maintenance Procedures

### Regular Maintenance Tasks

Schedule regular maintenance tasks:

```bash
# Daily maintenance script
cat > /usr/local/bin/excel-pq-maintenance.sh << 'EOF'
#!/bin/bash

# Log maintenance
logrotate /etc/logrotate.d/excel-pq-extractor

# Cache cleanup
find /opt/excel-pq-extractor/.cache -type f -mtime +7 -delete

# Temporary file cleanup
find /tmp -name "excel-pq-*" -type f -mtime +1 -delete

# Health check
curl -f http://localhost:8000/health || systemctl restart excel-pq-extractor

# Log space check
df /var/log | awk 'NR==2 {if($5+0 > 80) print "Warning: Log partition "$5" full"}'
EOF

# Schedule daily maintenance
echo "0 2 * * * /usr/local/bin/excel-pq-maintenance.sh" | crontab -
```

### Configuration Updates

Safely update configuration:

```bash
# Backup current configuration
cp -r /opt/excel-pq-extractor/config /opt/excel-pq-extractor/config.backup.$(date +%Y%m%d)

# Update configuration
# (Apply configuration changes here)

# Validate configuration
excel-pq-extractor config validate

# Restart service with new configuration
systemctl reload excel-pq-extractor

# Monitor for issues
journalctl -u excel-pq-extractor -f
```

### Software Updates

Update application software:

```bash
# Check current version
excel-pq-extractor --version

# Backup before update
systemctl stop excel-pq-extractor
cp -r /opt/excel-pq-extractor /opt/excel-pq-extractor.backup.$(date +%Y%m%d)

# Update application
pip install --upgrade excel-pq-extractor

# Validate update
excel-pq-extractor --version

# Restart service
systemctl start excel-pq-extractor

# Monitor for issues
journalctl -u excel-pq-extractor -f --since "5 minutes ago"
```

## Backup and Recovery

### Automated Backups

Configure automated backup procedures:

```bash
# Backup script
cat > /usr/local/bin/excel-pq-backup.sh << 'EOF'
#!/bin/bash

BACKUP_DIR="/backup/excel-pq-extractor"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30

# Create backup directory
mkdir -p $BACKUP_DIR/$DATE

# Backup configuration
cp -r /opt/excel-pq-extractor/config $BACKUP_DIR/$DATE/

# Backup logs (last 7 days)
find /var/log/excel-pq-extractor -name "*.log*" -mtime -7 -exec cp {} $BACKUP_DIR/$DATE/logs/ \;

# Backup custom templates
cp -r /opt/excel-pq-extractor/templates $BACKUP_DIR/$DATE/

# Create backup archive
tar -czf $BACKUP_DIR/excel-pq-backup-$DATE.tar.gz -C $BACKUP_DIR $DATE

# Clean up old backups
find $BACKUP_DIR -name "excel-pq-backup-*.tar.gz" -mtime +$RETENTION_DAYS -delete
find $BACKUP_DIR -mindepth 1 -maxdepth 1 -type d -exec rm -rf {} \;

# Upload to cloud storage (example with AWS S3)
aws s3 cp $BACKUP_DIR/excel-pq-backup-$DATE.tar.gz s3://company-backups/excel-pq-extractor/
EOF

# Schedule backups
echo "0 3 * * * /usr/local/bin/excel-pq-backup.sh" | crontab -
```

### Disaster Recovery

Create disaster recovery procedures:

```bash
# Recovery script
cat > /usr/local/bin/excel-pq-recovery.sh << 'EOF'
#!/bin/bash

BACKUP_DATE=$1
BACKUP_LOCATION=${2:-/backup/excel-pq-extractor}

if [ -z "$BACKUP_DATE" ]; then
    echo "Usage: $0 <backup_date> [backup_location]"
    exit 1
fi

echo "Recovering from backup: $BACKUP_DATE"

# Stop service
systemctl stop excel-pq-extractor

# Restore configuration
cp -r $BACKUP_LOCATION/$BACKUP_DATE/config /opt/excel-pq-extractor/

# Restore templates
cp -r $BACKUP_LOCATION/$BACKUP_DATE/templates /opt/excel-pq-extractor/

# Start service
systemctl start excel-pq-extractor

# Validate recovery
sleep 10
curl -f http://localhost:8000/health && echo "Recovery successful" || echo "Recovery failed"
EOF
```

## Troubleshooting

### Common Issues and Solutions

#### High Memory Usage

```bash
# Check memory usage
ps aux --sort=-%mem | grep excel-pq-extractor

# Check for memory leaks
watch -n 5 'ps -p $(pgrep excel-pq-extractor) -o pid,vsz,rss,comm'

# Restart service to clear memory
systemctl restart excel-pq-extractor
```

#### Slow Processing

```bash
# Check system resources
iostat -x 5
vmstat 5

# Check application logs
journalctl -u excel-pq-extractor -f

# Check processing queue
curl http://localhost:8000/metrics | grep queue
```

#### API Errors

```bash
# Check API health
curl -v http://localhost:8000/health

# Check API logs
tail -f /var/log/excel-pq-extractor/api.log

# Check system resources
df -h  # Check disk space
free -h  # Check memory
```

### Diagnostic Tools

Use diagnostic tools for troubleshooting:

```bash
# Process monitoring
htop

# Network monitoring
iftop

# Disk I/O monitoring
iotop

# System calls tracing
strace -p $(pgrep excel-pq-extractor)

# Memory profiling
python -m memory_profiler script.py
```

## Best Practices

### Monitoring Best Practices

1. **Establish Baselines**: Monitor normal performance to identify anomalies
2. **Set Appropriate Thresholds**: Avoid alert fatigue with meaningful thresholds
3. **Use Multiple Metrics**: Correlate different metrics for better insights
4. **Regular Review**: Periodically review and adjust monitoring configuration

### Maintenance Best Practices

1. **Scheduled Maintenance Windows**: Plan maintenance during low-usage periods
2. **Backup Before Changes**: Always backup before making changes
3. **Test in Staging**: Test changes in staging environment first
4. **Document Procedures**: Maintain documentation for all procedures

### Performance Best Practices

1. **Monitor Resource Usage**: Continuously monitor CPU, memory, and disk usage
2. **Optimize Configuration**: Tune configuration based on workload patterns
3. **Scale Appropriately**: Scale resources based on demand
4. **Profile Regularly**: Regularly profile to identify performance bottlenecks

### Security Best Practices

1. **Monitor Security Metrics**: Track security findings and risk scores
2. **Regular Updates**: Keep security patterns and software updated
3. **Audit Logs**: Regularly review audit logs for suspicious activity
4. **Incident Response**: Maintain and test incident response procedures

## Conclusion

This monitoring and maintenance guide provides comprehensive information for effectively monitoring and maintaining Excel Power Query Extractor deployments. By implementing these practices, you can ensure optimal performance, reliability, and security of your deployment.

For deployment information, see the [Deployment Guide](deployment.md). For security considerations, see the [Security Guide](security.md).
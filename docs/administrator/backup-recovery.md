# Backup and Recovery

This section provides guidance on backing up and recovering Excel Power Query Extractor configurations, data, and reports.

## Overview

Regular backups are crucial for ensuring business continuity and data integrity. This guide outlines best practices and procedures for backing up your Excel Power Query Extractor environment and recovering from data loss or system failures.

## Backup Strategy

### What to Back Up

-   **Configuration Files**: All `.yaml` files in the `config/` directory (e.g., `default.yaml`, `production.yaml`, `security_config.yaml`).
-   **Custom Patterns**: All `.yaml` files in `config/security/patterns/` (e.g., `credentials.yaml`, `vulnerabilities.yaml`, `compliance.yaml`).
-   **Generated Reports**: The `output/` directory containing analysis reports (HTML, JSON, PDF, etc.).
-   **Cache Directory**: The `.cache/` directory (optional, can be rebuilt).
-   **Logs**: The `logs/` directory (optional, for auditing and troubleshooting).
-   **Custom Templates**: Any custom report templates in `templates/reports/` or other configured template directories.
-   **Plugins**: Any custom plugins in `plugins/` or other configured plugin directories.

### Backup Frequency

-   **Configuration Files & Custom Patterns**: After every change or at least daily.
-   **Generated Reports**: After each significant analysis run or daily/weekly, depending on retention policies.
-   **Cache & Logs**: Can be excluded from frequent backups, or rotated automatically by the application.

### Backup Locations

-   **Off-site Storage**: Store backups in a separate physical location or cloud storage.
-   **Versioned Backups**: Use version control systems (e.g., Git) for configuration files and scripts.
-   **Encrypted Storage**: Encrypt sensitive backup data.

## Backup Procedures

### Manual Backup

```bash
# Backup configuration and custom patterns
zip -r config_backup_$(date +%Y%m%d%H%M%S).zip config/

# Backup generated reports
zip -r reports_backup_$(date +%Y%m%d%H%M%S).zip output/

# Backup custom templates and plugins
zip -r custom_assets_backup_$(date +%Y%m%d%H%M%S).zip templates/plugins/
```

### Automated Backup

Implement automated backup scripts using cron jobs (Linux) or Task Scheduler (Windows).

**Example: Linux Cron Job**

```bash
#!/bin/bash
# /usr/local/bin/excel-pq-backup.sh

BACKUP_DIR="/mnt/backups/excel-pq-extractor"
TIMESTAMP=$(date +%Y%m%d%H%M%S)
SOURCE_DIR="/path/to/excel_power_query_extractor"

mkdir -p "$BACKUP_DIR"

# Backup configuration and custom patterns
zip -r "$BACKUP_DIR/config_$TIMESTAMP.zip" "$SOURCE_DIR/config/"

# Backup generated reports (optional, if not too large)
# zip -r "$BACKUP_DIR/reports_$TIMESTAMP.zip" "$SOURCE_DIR/output/"

# Backup custom templates and plugins
zip -r "$BACKUP_DIR/custom_assets_$TIMESTAMP.zip" "$SOURCE_DIR/templates/" "$SOURCE_DIR/plugins/"

# Clean up old backups (e.g., keep last 7 days)
find "$BACKUP_DIR" -type f -name "*.zip" -mtime +7 -delete

echo "Backup completed at $(date)"
```

Add to crontab (e.g., daily at 3 AM):
```
0 3 * * * /usr/local/bin/excel-pq-backup.sh >> /var/log/excel-pq-backup.log 2>&1
```

**Example: Windows Batch Script**

```batch
:: backup_excel_pq.bat
@echo off
setlocal

set BACKUP_DIR="D:\Backups\ExcelPQExtractor"
set TIMESTAMP=%DATE:~10,4%%DATE:~4,2%%DATE:~7,2%%TIME:~0,2%%TIME:~3,2%%TIME:~6,2%
set SOURCE_DIR="C:\Users\YourUser\Code\excel_power_query_extractor"

if not exist %BACKUP_DIR% mkdir %BACKUP_DIR%

:: Backup configuration and custom patterns
powershell Compress-Archive -Path "%SOURCE_DIR%\config" -DestinationPath "%BACKUP_DIR%\config_%TIMESTAMP%.zip" -Force

:: Backup generated reports (optional)
:: powershell Compress-Archive -Path "%SOURCE_DIR%\output" -DestinationPath "%BACKUP_DIR%\reports_%TIMESTAMP%.zip" -Force

:: Backup custom templates and plugins
powershell Compress-Archive -Path "%SOURCE_DIR%\templates", "%SOURCE_DIR%\plugins" -DestinationPath "%BACKUP_DIR%\custom_assets_%TIMESTAMP%.zip" -Force

:: Clean up old backups (e.g., delete files older than 7 days)
forfiles /p %BACKUP_DIR% /s /m *.zip /d -7 /c "cmd /c del @path"

echo Backup completed at %DATE% %TIME%
endlocal
```

Schedule this batch script using Windows Task Scheduler.

## Recovery Procedures

### Recovering Configuration Files

1.  **Stop the application**: Ensure Excel Power Query Extractor is not running.
2.  **Restore from backup**: Copy the backed-up configuration files to the `config/` directory, overwriting existing files.
3.  **Restart the application**: Start the application to load the restored configuration.

### Recovering Reports

1.  **Copy reports**: Copy the backed-up report files to the `output/` directory.
2.  **Verify integrity**: Check the integrity of the restored reports.

### Disaster Recovery

In case of a complete system failure:

1.  **Set up new environment**: Install the operating system and Python.
2.  **Install Excel Power Query Extractor**: Follow the [Installation Guide](../administrator/installation.md).
3.  **Restore backups**: Copy all backed-up configuration, custom patterns, templates, and plugins to their respective directories.
4.  **Validate**: Run a test analysis to ensure everything is working correctly.

## Best Practices for Backup and Recovery

### 3-2-1 Backup Rule
-   **3 copies**: Maintain at least three copies of your data.
-   **2 different media**: Store backups on two different types of storage media.
-   **1 off-site copy**: Keep at least one copy off-site.

### Regular Testing
-   **Test recovery process**: Periodically test your backup and recovery procedures to ensure they work as expected.
-   **Validate backups**: Verify that backup files are not corrupted and can be restored.

### Documentation
-   **Document procedures**: Keep detailed documentation of your backup and recovery procedures.
-   **Store documentation securely**: Store backup documentation in a secure, accessible location.

### Automation
-   **Automate backups**: Automate backup processes to reduce manual effort and human error.
-   **Monitor backups**: Monitor automated backups for success or failure.

## Troubleshooting Backup Issues

### Backup Script Failures
-   **Permissions**: Check file and directory permissions for the backup script and target directories.
-   **Disk Space**: Ensure sufficient disk space in the backup location.
-   **Dependencies**: Verify all tools (e.g., `zip`, `powershell`) used in the script are available.

### Corrupted Backups
-   **Checksums**: Use checksums (MD5, SHA256) to verify backup file integrity.
-   **Multiple copies**: Maintain multiple backup copies to mitigate corruption risk.

## Resources

### Related Documentation
-   [Installation Guide](../administrator/installation.md)
-   [Configuration Guide](../administrator/configuration.md)
-   [Deployment Guide](../administrator/deployment.md)
-   [Monitoring Guide](../administrator/monitoring.md)

### External Resources
-   [3-2-1 Backup Rule](https://www.backblaze.com/blog/the-3-2-1-backup-strategy/)
-   [Windows Task Scheduler](https://docs.microsoft.com/en-us/windows/win32/taskschd/about-the-task-scheduler)
-   [Linux Cron Jobs](https://linux.die.net/man/8/cron)
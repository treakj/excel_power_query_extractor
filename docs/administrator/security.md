# Security Guide

This guide provides comprehensive information about securing Excel Power Query Extractor deployments. It covers security architecture, configuration, best practices, compliance, and monitoring.

## Table of Contents

1. [Security Architecture](#security-architecture)
2. [Security Configuration](#security-configuration)
3. [Authentication and Authorization](#authentication-and-authorization)
4. [Data Protection](#data-protection)
5. [Network Security](#network-security)
6. [Compliance and Auditing](#compliance-and-auditing)
7. [Vulnerability Management](#vulnerability-management)
8. [Incident Response](#incident-response)
9. [Security Monitoring](#security-monitoring)
10. [Best Practices](#best-practices)

## Security Architecture

### Security Principles

Excel Power Query Extractor follows these security principles:

1. **Privacy by Design**: All processing occurs locally with no data transmission to external services
2. **Least Privilege**: Minimal permissions required for operation
3. **Defense in Depth**: Multiple layers of security controls
4. **Secure by Default**: Secure configuration settings enabled by default
5. **Transparency**: Clear audit logging and monitoring capabilities

### Security Layers

The application implements security at multiple layers:

1. **Input Validation**: Strict validation of all inputs
2. **File Processing**: Secure handling of Excel files
3. **Data Handling**: Encryption of sensitive data
4. **Access Control**: Role-based access to features
5. **Audit Logging**: Comprehensive logging of all operations
6. **Network Security**: Secure communication protocols

### Threat Model

Common threat categories:

- **Data Exfiltration**: Unauthorized access to processed data
- **Credential Exposure**: Hardcoded credentials in M code
- **Malicious Files**: Malware embedded in Excel files
- **Privilege Escalation**: Unauthorized access to system resources
- **Denial of Service**: Resource exhaustion attacks

## Security Configuration

### Enabling Security Features

Security features are enabled by default in the configuration:

```yaml
# config/default.yaml
security:
  scan_enabled: true
  credential_patterns_file: "patterns/credentials.yaml"
  
  # Risk assessment thresholds
  risk_thresholds:
    low: 0.3
    medium: 0.6
    high: 0.8
  
  # Security features
  enable_audit_logging: true
  encrypt_sensitive_data: true
  sanitize_output: true
```

### Security Configuration Validation

Validate security configuration:

```bash
# Validate security configuration
excel-pq-extractor security validate-config

# Validate only security patterns
excel-pq-extractor security validate-config --patterns-only

# List available security patterns
excel-pq-extractor security list-patterns
```

### Custom Security Patterns

Create custom security patterns for organization-specific requirements:

```yaml
# config/security/patterns/custom.yaml
patterns:
  - pattern_id: "internal_api_key"
    name: "Internal API Key Pattern"
    regex_pattern: '["\'](?:internal[_-]?api[_-]?key)["\']\s*[:=]\s*["\'][A-Za-z0-9]{32}["\']'
    severity: "high"
    category: "credentials"
    description: "Detects internal API key patterns"
    recommendation: "Remove hardcoded internal API keys from M code"
```

### Security Configuration Management

Manage security configuration with environment-specific settings:

```yaml
# config/production.yaml
security:
  scan_enabled: true
  enable_audit_logging: true
  encrypt_sensitive_data: true
  sanitize_output: true
  
  # Stricter thresholds for production
  risk_thresholds:
    low: 0.2
    medium: 0.5
    high: 0.8
```

## Authentication and Authorization

### API Authentication

For API deployments, implement authentication:

```yaml
# config/api-security.yaml
api:
  # Enable authentication
  enable_authentication: true
  
  # Authentication methods
  authentication_methods:
    - "api_key"
    - "jwt"
    - "oauth2"
  
  # API key configuration
  api_keys:
    - name: "admin_key"
      key: "${API_KEY_ADMIN}"  # From environment variable
      permissions: ["read", "write", "admin"]
    - name: "user_key"
      key: "${API_KEY_USER}"   # From environment variable
      permissions: ["read"]
```

### Role-Based Access Control

Implement role-based access control:

```python
from excel_pq_extractor.security.authorization import RoleBasedAccessControl

class SecurityManager:
    def __init__(self):
        self.rbac = RoleBasedAccessControl()
    
    def check_permission(self, user_role: str, action: str) -> bool:
        """Check if user role has permission for action."""
        return self.rbac.has_permission(user_role, action)
```

### Secure Credential Storage

Store sensitive credentials securely:

```bash
# Use environment variables for sensitive data
export EXCEL_PQ_SECURITY_ENCRYPTION_KEY="your-encryption-key"
export EXCEL_PQ_API_KEYS_ADMIN="your-admin-api-key"
```

## Data Protection

### Data Encryption

Enable encryption for sensitive data:

```yaml
security:
  # Enable data encryption
  encrypt_sensitive_data: true
  
  # Encryption settings
  encryption:
    algorithm: "AES-256-GCM"
    key_derivation: "PBKDF2"
    key_length: 32
    iterations: 100000
```

### Data Sanitization

Sanitize output to prevent information disclosure:

```yaml
security:
  # Enable output sanitization
  sanitize_output: true
  
  # Sanitization rules
  sanitization_rules:
    - pattern: '["\'](?:password|pwd)["\']\s*[:=]\s*["\'][^"\']*["\']'
      replacement: '"password": "***REDACTED***"'
    - pattern: '["\'](?:api[_-]?key)["\']\s*[:=]\s*["\'][^"\']*["\']'
      replacement: '"api_key": "***REDACTED***"'
```

### Secure File Handling

Process files securely:

```python
from excel_pq_extractor.security.file_handler import SecureFileHandler

class SecureProcessor:
    def __init__(self):
        self.file_handler = SecureFileHandler()
    
    async def process_securely(self, file_path: Path):
        """Process file with security measures."""
        # Validate file integrity
        if not self.file_handler.validate_file(file_path):
            raise SecurityError("File validation failed")
        
        # Process in secure environment
        async with self.file_handler.secure_context():
            # Process file
            result = await self.process_file(file_path)
        
        return result
```

## Network Security

### Secure API Configuration

Configure API security settings:

```yaml
api:
  # Bind to localhost for security
  host: "127.0.0.1"
  port: 8000
  
  # Enable HTTPS
  enable_https: true
  ssl_certificate: "/path/to/certificate.pem"
  ssl_private_key: "/path/to/private-key.pem"
  
  # Security headers
  security_headers:
    - "Strict-Transport-Security: max-age=31536000; includeSubDomains"
    - "X-Content-Type-Options: nosniff"
    - "X-Frame-Options: DENY"
    - "X-XSS-Protection: 1; mode=block"
```

### Rate Limiting

Implement rate limiting to prevent abuse:

```yaml
api:
  # Enable rate limiting
  enable_rate_limiting: true
  
  # Rate limiting settings
  rate_limits:
    default: 60  # requests per minute
    authenticated: 600  # requests per minute for authenticated users
    anonymous: 30  # requests per minute for anonymous users
```

### Network Isolation

Deploy with network isolation:

```bash
# Use Docker with network isolation
docker run --network none excel-pq-extractor

# Or use network policies in Kubernetes
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: excel-pq-extractor-policy
spec:
  podSelector:
    matchLabels:
      app: excel-pq-extractor
  policyTypes:
  - Ingress
  - Egress
```

## Compliance and Auditing

### Compliance Standards

Support for common compliance standards:

- **GDPR**: Data privacy and protection
- **SOX**: Financial reporting accuracy
- **HIPAA**: Healthcare information security
- **PCI DSS**: Payment card industry security

### Audit Logging

Enable comprehensive audit logging:

```yaml
security:
  # Enable audit logging
  enable_audit_logging: true
  
  # Audit log settings
  audit_log:
    enabled: true
    file_path: "logs/security-audit.log"
    format: "json"
    level: "INFO"
    retention_days: 365
```

### Audit Log Format

Audit logs contain detailed information:

```json
{
  "timestamp": "2025-01-15T10:30:00Z",
  "event_type": "file_analysis",
  "user_id": "user123",
  "resource": "file.xlsx",
  "action": "analyze",
  "result": "success",
  "details": {
    "file_size": 1048576,
    "queries_found": 5,
    "security_findings": 2
  },
  "ip_address": "192.168.1.100",
  "user_agent": "excel-pq-extractor/1.0.0"
}
```

### Compliance Reporting

Generate compliance reports:

```bash
# Generate compliance report
excel-pq-extractor security report \
  --format pdf \
  --include-recommendations \
  --executive-summary \
  --output compliance-report.pdf
```

## Vulnerability Management

### Security Scanning

Regular security scanning capabilities:

```bash
# Scan for credentials
excel-pq-extractor security scan file.xlsx --scan-type credentials

# Scan for vulnerabilities
excel-pq-extractor security scan file.xlsx --scan-type vulnerabilities

# Scan for compliance issues
excel-pq-extractor security scan file.xlsx --scan-type compliance
```

### Vulnerability Assessment

Assess vulnerabilities with detailed reporting:

```python
from excel_pq_extractor.security.vulnerability_assessor import VulnerabilityAssessor

class SecurityAnalyzer:
    def __init__(self):
        self.assessor = VulnerabilityAssessor()
    
    async def assess_vulnerabilities(self, connections):
        """Assess vulnerabilities in Power Query connections."""
        findings = []
        
        for connection in connections:
            # Assess M code vulnerabilities
            m_code_findings = self.assessor.assess_m_code(connection.m_code_raw)
            findings.extend(m_code_findings)
            
            # Assess connection vulnerabilities
            connection_findings = self.assessor.assess_connection(connection)
            findings.extend(connection_findings)
        
        return findings
```

### Pattern Updates

Keep security patterns updated:

```bash
# Update security patterns
excel-pq-extractor security validate-config

# Check for pattern updates
excel-pq-extractor security list-patterns --category vulnerabilities
```

## Incident Response

### Security Incident Handling

Establish security incident response procedures:

```python
from excel_pq_extractor.security.incident_handler import IncidentHandler

class SecurityIncidentManager:
    def __init__(self):
        self.incident_handler = IncidentHandler()
    
    def handle_security_incident(self, incident_data):
        """Handle security incident."""
        # Log incident
        self.incident_handler.log_incident(incident_data)
        
        # Assess impact
        impact = self.incident_handler.assess_impact(incident_data)
        
        # Notify stakeholders
        if impact.severity >= "HIGH":
            self.incident_handler.notify_stakeholders(incident_data)
        
        # Contain incident
        self.incident_handler.contain_incident(incident_data)
        
        # Remediate
        self.incident_handler.remediate_incident(incident_data)
```

### Incident Response Plan

Key incident response steps:

1. **Detection**: Identify security incidents through monitoring
2. **Analysis**: Assess impact and scope of incident
3. **Containment**: Limit spread of incident
4. **Eradication**: Remove root cause of incident
5. **Recovery**: Restore normal operations
6. **Lessons Learned**: Document and improve response procedures

### Security Alerts

Configure security alerts:

```yaml
security:
  # Enable security alerts
  enable_alerts: true
  
  # Alert settings
  alerts:
    enabled: true
    channels:
      - type: "email"
        recipients: ["security-team@company.com"]
      - type: "slack"
        webhook_url: "${SLACK_WEBHOOK_URL}"
      - type: "webhook"
        url: "https://internal-alerts.company.com"
    
    # Alert thresholds
    thresholds:
      critical_findings: 1
      high_findings: 5
      medium_findings: 10
```

## Security Monitoring

### Real-Time Monitoring

Implement real-time security monitoring:

```python
from excel_pq_extractor.security.monitor import SecurityMonitor

class RealTimeSecurityMonitor:
    def __init__(self):
        self.monitor = SecurityMonitor()
    
    async def start_monitoring(self):
        """Start real-time security monitoring."""
        await self.monitor.start()
        
        # Monitor for security events
        async for event in self.monitor.events():
            if event.severity >= "HIGH":
                await self.handle_security_event(event)
    
    async def handle_security_event(self, event):
        """Handle security event."""
        # Log event
        logger.security("Security event detected", extra=event.to_dict())
        
        # Trigger alerts
        await self.trigger_alerts(event)
```

### Security Metrics

Track security metrics:

```python
from excel_pq_extractor.security.metrics import SecurityMetrics

class SecurityDashboard:
    def __init__(self):
        self.metrics = SecurityMetrics()
    
    def get_security_dashboard(self):
        """Get security dashboard data."""
        return {
            "total_files_processed": self.metrics.get_total_files(),
            "security_findings": self.metrics.get_security_findings(),
            "average_risk_score": self.metrics.get_average_risk_score(),
            "compliance_status": self.metrics.get_compliance_status(),
            "incident_count": self.metrics.get_incident_count()
        }
```

### Log Analysis

Analyze security logs for patterns:

```bash
# Analyze security logs
grep "SECURITY" logs/security-audit.log | tail -100

# Use log analysis tools
awk '/SECURITY.*HIGH/ {print $0}' logs/security-audit.log

# Generate security report from logs
excel-pq-extractor security report \
  --analysis-file logs/security-audit.log \
  --format html \
  --output security-analysis.html
```

## Best Practices

### Secure Deployment

1. **Use Minimal Privileges**:
   ```bash
   # Run with minimal privileges
   sudo -u excel-pq-user excel-pq-extractor analyze file.xlsx
   ```

2. **Isolate Processing Environment**:
   ```bash
   # Use containerization for isolation
   docker run --rm -v $(pwd):/data excel-pq-extractor analyze /data/file.xlsx
   ```

3. **Regular Security Updates**:
   ```bash
   # Update regularly
   pip install --upgrade excel-pq-extractor
   ```

### Configuration Security

1. **Secure Configuration Files**:
   ```bash
   # Set appropriate permissions
   chmod 600 config/security/*.yaml
   chown excel-pq-user:excel-pq-group config/security/*.yaml
   ```

2. **Use Environment Variables for Secrets**:
   ```bash
   # Store secrets in environment variables
   export EXCEL_PQ_SECURITY_ENCRYPTION_KEY="your-encryption-key"
   ```

3. **Validate Configuration Regularly**:
   ```bash
   # Validate security configuration
   excel-pq-extractor security validate-config
   ```

### Operational Security

1. **Monitor for Suspicious Activity**:
   ```bash
   # Monitor logs for suspicious activity
   tail -f logs/security-audit.log | grep "HIGH"
   ```

2. **Regular Security Assessments**:
   ```bash
   # Perform regular security scans
   excel-pq-extractor security scan /path/to/files --recursive
   ```

3. **Maintain Security Documentation**:
   ```bash
   # Keep security documentation updated
   excel-pq-extractor security report --format markdown > security-report.md
   ```

### Network Security Best Practices

1. **Bind to Localhost for Internal Services**:
   ```yaml
   api:
     host: "127.0.0.1"  # Only accessible locally
     port: 8000
   ```

2. **Use Reverse Proxy for External Access**:
   ```nginx
   # Nginx reverse proxy configuration
   location /excel-pq/ {
     proxy_pass http://127.0.0.1:8000;
     proxy_set_header Host $host;
     proxy_set_header X-Real-IP $remote_addr;
   }
   ```

3. **Enable HTTPS**:
   ```yaml
   api:
     enable_https: true
     ssl_certificate: "/path/to/cert.pem"
     ssl_private_key: "/path/to/key.pem"
   ```

## Conclusion

This security guide provides comprehensive information for securing Excel Power Query Extractor deployments. By following these guidelines and implementing the recommended practices, you can ensure a secure and compliant deployment.

For configuration details, see the [Configuration Guide](configuration.md). For installation instructions, see the [Installation Guide](installation.md).
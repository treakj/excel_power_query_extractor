# Security Patterns Reference

This reference document provides detailed information about the security patterns used by Excel Power Query Extractor to detect credentials, vulnerabilities, and compliance issues in Power Query code.

## Overview

Excel Power Query Extractor uses a comprehensive set of security patterns to identify potential security risks in M code. These patterns are organized into three main categories:

1. **Credentials Detection** - Identifies hardcoded credentials and authentication tokens
2. **Vulnerability Detection** - Detects security vulnerabilities and unsafe coding practices
3. **Compliance Detection** - Identifies compliance issues related to regulatory frameworks

## Credentials Detection Patterns

### API Keys

API key patterns detect various types of API keys that may be hardcoded in M code:

| Pattern Name | Description | Severity | Confidence |
|--------------|-------------|----------|------------|
| `generic_api_key` | Generic API key pattern | HIGH | 0.8 |
| `aws_access_key` | AWS Access Key ID | CRITICAL | 0.9 |
| `aws_secret_key` | AWS Secret Access Key | CRITICAL | 0.9 |
| `azure_key` | Azure API Key | HIGH | 0.85 |
| `google_api_key` | Google API Key | HIGH | 0.85 |

### Database Credentials

Database credential patterns identify hardcoded database connection strings and authentication information:

| Pattern Name | Description | Severity | Confidence |
|--------------|-------------|----------|------------|
| `connection_string_password` | Database password in connection string | HIGH | 0.7 |
| `sql_server_auth` | SQL Server authentication credentials | HIGH | 0.8 |
| `oracle_credentials` | Oracle database credentials | HIGH | 0.8 |

### OAuth and Tokens

OAuth token patterns detect various types of authentication tokens:

| Pattern Name | Description | Severity | Confidence |
|--------------|-------------|----------|------------|
| `bearer_token` | Bearer token | HIGH | 0.8 |
| `oauth_token` | OAuth access token | HIGH | 0.8 |
| `refresh_token` | OAuth refresh token | HIGH | 0.8 |

### Service-Specific Credentials

Service-specific patterns detect credentials for popular services:

| Pattern Name | Description | Severity | Confidence |
|--------------|-------------|----------|------------|
| `salesforce_token` | Salesforce session token | HIGH | 0.85 |
| `sharepoint_key` | SharePoint API key | HIGH | 0.8 |
| `dynamics_key` | Dynamics CRM API key | HIGH | 0.8 |

### Generic Patterns

Generic patterns detect common credential field names:

| Pattern Name | Description | Severity | Confidence |
|--------------|-------------|----------|------------|
| `password_field` | Generic password field | MEDIUM | 0.6 |
| `secret_field` | Generic secret field | MEDIUM | 0.6 |
| `token_field` | Generic token field | MEDIUM | 0.6 |

### Entropy-Based Detection

Entropy-based detection identifies high-entropy strings that may be secrets:

- **Minimum Entropy**: 4.5
- **Minimum Length**: 16 characters
- **Maximum Length**: 128 characters

### False Positive Filters

The system applies several filters to reduce false positives:

1. Example/test values (e.g., "example", "sample", "test")
2. Template placeholders (e.g., "your_", "my_", "insert_")
3. Masked values (e.g., "xxxx", "****")
4. Empty/null values

## Vulnerability Detection Patterns

### Injection Risks

Injection vulnerability patterns detect potential code injection risks:

| Pattern Name | Description | Severity | Confidence | Category |
|--------------|-------------|----------|------------|----------|
| `sql_injection_risk` | Potential SQL injection through string concatenation | CRITICAL | 0.8 | injection |
| `dynamic_sql_construction` | Dynamic SQL construction with user input | HIGH | 0.7 | injection |
| `command_injection_risk` | Potential command injection through dynamic execution | CRITICAL | 0.9 | injection |

### Dynamic Code Execution

Dynamic execution patterns detect unsafe code execution practices:

| Pattern Name | Description | Severity | Confidence | Category |
|--------------|-------------|----------|------------|----------|
| `expression_evaluate` | Dynamic code execution using Expression.Evaluate | HIGH | 0.9 | execution |
| `dynamic_function_call` | Dynamic function calls with concatenated field names | MEDIUM | 0.6 | execution |
| `unsafe_evaluation` | Unsafe evaluation of user-controlled input | HIGH | 0.8 | execution |

### Data Exposure Risks

Data exposure patterns identify potential sensitive data disclosure:

| Pattern Name | Description | Severity | Confidence | Category |
|--------------|-------------|----------|------------|----------|
| `hardcoded_sensitive_data` | Hardcoded sensitive personal data | HIGH | 0.8 | exposure |
| `pii_in_comments` | Potential PII in comments | MEDIUM | 0.6 | exposure |
| `debug_data_exposure` | Sensitive data in debug/logging statements | MEDIUM | 0.7 | exposure |

### Unsafe Functions

Unsafe function patterns detect potentially dangerous function usage:

| Pattern Name | Description | Severity | Confidence | Category |
|--------------|-------------|----------|------------|----------|
| `web_contents_unsafe` | Web.Contents without proper headers configuration | MEDIUM | 0.6 | unsafe_function |
| `file_contents_unsafe` | File.Contents with dynamic path construction | HIGH | 0.8 | unsafe_function |
| `binary_unsafe_operations` | Unsafe binary operations with sensitive data | MEDIUM | 0.7 | unsafe_function |

### Authentication Bypass

Authentication bypass patterns detect security bypass mechanisms:

| Pattern Name | Description | Severity | Confidence | Category |
|--------------|-------------|----------|------------|----------|
| `skip_certificate_validation` | Certificate validation bypass | HIGH | 0.8 | auth_bypass |
| `insecure_authentication` | Insecure authentication method | MEDIUM | 0.6 | auth_bypass |
| `hardcoded_bypass` | Hardcoded authentication bypass | HIGH | 0.7 | auth_bypass |

### Cryptographic Issues

Cryptographic issue patterns detect weak crypto implementations:

| Pattern Name | Description | Severity | Confidence | Category |
|--------------|-------------|----------|------------|----------|
| `weak_encryption` | Use of weak cryptographic algorithms | HIGH | 0.9 | crypto |
| `hardcoded_crypto_key` | Hardcoded cryptographic key or IV | CRITICAL | 0.8 | crypto |
| `insecure_random` | Use of insecure random number generation | MEDIUM | 0.6 | crypto |

### Network Security

Network security patterns detect insecure network practices:

| Pattern Name | Description | Severity | Confidence | Category |
|--------------|-------------|----------|------------|----------|
| `http_instead_https` | HTTP used instead of HTTPS for external connections | MEDIUM | 0.7 | network |
| `insecure_port` | Use of insecure network protocols | MEDIUM | 0.8 | network |
| `open_redirect` | Potential open redirect vulnerability | HIGH | 0.7 | network |

### Input Validation

Input validation patterns detect missing validation issues:

| Pattern Name | Description | Severity | Confidence | Category |
|--------------|-------------|----------|------------|----------|
| `missing_input_validation` | Missing input validation before database operations | MEDIUM | 0.6 | validation |
| `unsafe_deserialization` | Unsafe deserialization of user input | HIGH | 0.7 | validation |
| `path_traversal_risk` | Potential path traversal vulnerability | HIGH | 0.8 | validation |

### M Language Specific

M language specific patterns detect issues unique to Power Query:

| Pattern Name | Description | Severity | Confidence | Category |
|--------------|-------------|----------|------------|----------|
| `unsafe_record_field_access` | Unsafe dynamic record field access | MEDIUM | 0.6 | m_specific |
| `table_column_injection` | Dynamic table column operations with user input | MEDIUM | 0.7 | m_specific |
| `unsafe_list_operations` | Unsafe list operations with user-controlled input | MEDIUM | 0.6 | m_specific |

## Compliance Detection Patterns

### GDPR (General Data Protection Regulation)

GDPR patterns detect processing of personal data:

| Requirement ID | Name | Description | Severity | Confidence |
|----------------|------|-------------|----------|------------|
| `gdpr_pii_detection` | Personal Data Identification | Detect processing of personal data | HIGH | 0.8 |
| `gdpr_consent_tracking` | Consent Management | Ensure consent tracking for data processing | MEDIUM | 0.6 |
| `gdpr_data_retention` | Data Retention | Check for data retention policies | MEDIUM | 0.7 |
| `gdpr_cross_border_transfer` | Cross-Border Data Transfer | Detect international data transfers | HIGH | 0.6 |

### CCPA (California Consumer Privacy Act)

CCPA patterns detect processing of personal information:

| Requirement ID | Name | Description | Severity | Confidence |
|----------------|------|-------------|----------|------------|
| `ccpa_personal_info` | Personal Information Categories | Identify CCPA personal information categories | HIGH | 0.8 |
| `ccpa_sale_sharing` | Sale and Sharing Detection | Detect data sale or sharing activities | HIGH | 0.7 |

### HIPAA (Health Insurance Portability and Accountability Act)

HIPAA patterns detect processing of protected health information:

| Requirement ID | Name | Description | Severity | Confidence |
|----------------|------|-------------|----------|------------|
| `hipaa_phi_detection` | Protected Health Information | Detect PHI in data processing | CRITICAL | 0.8 |
| `hipaa_minimum_necessary` | Minimum Necessary Standard | Ensure minimum necessary data access | MEDIUM | 0.6 |

### PCI DSS (Payment Card Industry Data Security Standard)

PCI DSS patterns detect processing of cardholder data:

| Requirement ID | Name | Description | Severity | Confidence |
|----------------|------|-------------|----------|------------|
| `pci_cardholder_data` | Cardholder Data Protection | Detect cardholder data elements | CRITICAL | 0.9 |
| `pci_encryption` | Data Encryption Requirements | Ensure encryption of cardholder data | HIGH | 0.8 |

### SOX (Sarbanes-Oxley Act)

SOX patterns detect processing of financial data:

| Requirement ID | Name | Description | Severity | Confidence |
|----------------|------|-------------|----------|------------|
| `sox_financial_data` | Financial Data Controls | Detect financial data processing | HIGH | 0.7 |
| `sox_audit_trail` | Audit Trail Requirements | Ensure audit trail for financial data | MEDIUM | 0.6 |

### FERPA (Family Educational Rights and Privacy Act)

FERPA patterns detect processing of educational records:

| Requirement ID | Name | Description | Severity | Confidence |
|----------------|------|-------------|----------|------------|
| `ferpa_education_records` | Educational Records Protection | Detect educational record data | HIGH | 0.8 |

### GLBA (Gramm-Leach-Bliley Act)

GLBA patterns detect processing of financial information:

| Requirement ID | Name | Description | Severity | Confidence |
|----------------|------|-------------|----------|------------|
| `glba_financial_info` | Nonpublic Personal Information | Detect nonpublic personal financial information | HIGH | 0.7 |

## Severity Levels

### Critical (10)
- Immediate security risks
- Requires immediate attention
- Examples: Hardcoded API keys, SQL injection, PHI exposure

### High (7)
- Significant security risks
- Should be addressed promptly
- Examples: Weak encryption, authentication bypass, financial data exposure

### Medium (5)
- Moderate security concerns
- Should be reviewed
- Examples: Debug data exposure, missing input validation, consent tracking

### Low (3)
- Minor security observations
- For awareness
- Examples: Generic pattern matches, low-confidence detections

## Remediation Guidelines

### Data Minimization
- **Description**: Collect and process only necessary data
- **Implementation**: Review data collection practices and remove unnecessary fields

### Consent Management
- **Description**: Implement proper consent mechanisms
- **Implementation**: Add consent tracking and management systems

### Encryption
- **Description**: Encrypt sensitive data in transit and at rest
- **Implementation**: Use approved encryption algorithms and key management

### Access Controls
- **Description**: Implement role-based access controls
- **Implementation**: Restrict data access based on job function and need-to-know

### Audit Logging
- **Description**: Maintain comprehensive audit logs
- **Implementation**: Log all data access and modification activities

### Data Retention
- **Description**: Implement data retention and deletion policies
- **Implementation**: Automatically delete data after retention period expires

## Configuration

Security patterns can be customized through configuration files:

```yaml
# config/security/custom-patterns.yaml
patterns:
  - pattern_id: "custom_api_key"
    name: "Custom API Key Pattern"
    regex_pattern: '["\'](?:custom[_-]?api[_-]?key)["\']\s*[:=]\s*["\'][A-Za-z0-9_\-]{20,}["\']'
    severity: "HIGH"
    category: "credentials"
    description: "Detects custom API key patterns"
    recommendation: "Remove hardcoded custom API keys from M code"
```

## Best Practices

### Pattern Development
1. **Specificity**: Create specific patterns to reduce false positives
2. **Context**: Consider context when developing patterns
3. **Testing**: Test patterns against real-world examples
4. **Documentation**: Document all patterns with clear descriptions

### Pattern Maintenance
1. **Regular Updates**: Update patterns to address new threats
2. **Performance**: Optimize patterns for performance
3. **Validation**: Validate patterns against known test cases
4. **Versioning**: Version pattern configurations appropriately

## Integration with Security Workflows

### CI/CD Integration
Security patterns can be integrated into CI/CD pipelines:

```bash
# Security scan in CI/CD pipeline
excel-pq-extractor security scan ./excel-files/ \
  --include-credentials \
  --include-vulnerabilities \
  --severity HIGH \
  --format json \
  --output security-results.json
```

### Automated Remediation
Patterns can trigger automated remediation workflows:

```python
# Automated remediation based on security findings
def remediate_security_finding(finding):
    if finding.category == "credentials":
        # Remove hardcoded credentials
        remove_hardcoded_credentials(finding.location)
    elif finding.category == "vulnerabilities":
        # Fix vulnerability
        apply_security_patch(finding.pattern_id)
```

## Resources

### Official Documentation
- [Security Scanning Guide](../tutorials/security-scanning.md)
- [Configuration Guide](../administrator/configuration.md)
- [Compliance Documentation](../administrator/security.md)

### External Resources
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)
- [GDPR Guidelines](https://gdpr-info.eu/)
- [PCI DSS Standards](https://www.pcisecuritystandards.org/)
"""
M code security scanner for Power Query M language code.

This module provides comprehensive security analysis of M language code
including injection vulnerabilities, unsafe function usage, dynamic code
execution, file system access, and network security issues.
"""

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

import structlog

from ..core.exceptions import SecurityScanError
from ..core.models import MCodeAST, SecurityFinding, SecuritySeverity
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from .scanner import BaseSecurityScanner, ScanContext


logger = get_logger(__name__)


@dataclass
class MCodeSecurityIssue:
    """Represents an M code security issue."""
    issue_type: str
    severity: SecuritySeverity
    description: str
    recommendation: str
    code_location: str
    evidence: str
    line_number: Optional[int] = None
    function_name: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class MCodeSecurityScanner(BaseSecurityScanner):
    """
    M code security scanner for Power Query M language.
    
    Analyzes M code for:
    - Dynamic code execution patterns
    - External script execution risks
    - File system access patterns
    - Network access security
    - Data exfiltration patterns
    - Injection vulnerability detection
    - Unsafe function usage identification
    - External data source access
    - Cross-domain data access
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """Initialize M code security scanner."""
        super().__init__(config_manager)
        
        # Security configuration
        self.check_dynamic_execution = config_manager.get("security.mcode.check_dynamic_execution", True)
        self.check_file_access = config_manager.get("security.mcode.check_file_access", True)
        self.check_network_access = config_manager.get("security.mcode.check_network_access", True)
        self.check_injection_risks = config_manager.get("security.mcode.check_injection_risks", True)
        self.check_unsafe_functions = config_manager.get("security.mcode.check_unsafe_functions", True)
        
        # Allowed/blocked patterns
        self.allowed_file_extensions = set(config_manager.get("security.mcode.allowed_file_extensions", [
            ".xlsx", ".xlsm", ".xlsb", ".csv", ".txt", ".json", ".xml"
        ]))
        self.blocked_file_extensions = set(config_manager.get("security.mcode.blocked_file_extensions", [
            ".exe", ".bat", ".cmd", ".ps1", ".vbs", ".js", ".jar", ".dll"
        ]))
        
        # Security patterns
        self._unsafe_functions = self._get_unsafe_functions()
        self._injection_patterns = self._get_injection_patterns()
        self._dynamic_execution_patterns = self._get_dynamic_execution_patterns()
        self._file_access_patterns = self._get_file_access_patterns()
        self._network_patterns = self._get_network_patterns()
        self._data_exfiltration_patterns = self._get_data_exfiltration_patterns()
    
    async def initialize(self) -> None:
        """Initialize the M code security scanner."""
        if self._initialized:
            return
        
        self.logger.info("Initializing M code security scanner")
        
        try:
            self._initialized = True
            self.logger.info("M code security scanner initialized successfully")
            
        except Exception as e:
            self.logger.error("M code security scanner initialization failed", error=str(e))
            raise SecurityScanError(f"M code security scanner initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up scanner resources."""
        self._initialized = False
    
    async def scan(
        self,
        context: ScanContext,
        parsed_code: Optional[List[MCodeAST]] = None,
        **kwargs
    ) -> List[SecurityFinding]:
        """
        Scan M code for security vulnerabilities.
        
        Args:
            context: Scan context
            parsed_code: List of parsed M code AST objects
            
        Returns:
            List of security findings
        """
        if not self._initialized:
            await self.initialize()
        
        if not parsed_code:
            return []
        
        findings = []
        
        try:
            for ast in parsed_code:
                code_issues = await self._analyze_m_code_security(ast, context)
                
                for issue in code_issues:
                    finding = self._create_finding_from_issue(issue, ast)
                    findings.append(finding)
            
            self.logger.info(
                "M code security scan completed",
                scan_id=context.scan_id,
                code_objects_scanned=len(parsed_code),
                findings_count=len(findings)
            )
            
            return findings
            
        except Exception as e:
            self.logger.error("M code security scan failed", scan_id=context.scan_id, error=str(e))
            raise SecurityScanError(f"M code security scan failed: {e}")
    
    async def _analyze_m_code_security(
        self,
        ast: MCodeAST,
        context: ScanContext
    ) -> List[MCodeSecurityIssue]:
        """Analyze security of M code AST."""
        issues = []
        
        try:
            # Check for unsafe function usage
            if self.check_unsafe_functions:
                unsafe_function_issues = await self._check_unsafe_functions(ast)
                issues.extend(unsafe_function_issues)
            
            # Check for dynamic code execution
            if self.check_dynamic_execution:
                dynamic_execution_issues = await self._check_dynamic_execution(ast)
                issues.extend(dynamic_execution_issues)
            
            # Check for injection vulnerabilities
            if self.check_injection_risks:
                injection_issues = await self._check_injection_vulnerabilities(ast)
                issues.extend(injection_issues)
            
            # Check for file system access
            if self.check_file_access:
                file_access_issues = await self._check_file_access_security(ast)
                issues.extend(file_access_issues)
            
            # Check for network access security
            if self.check_network_access:
                network_issues = await self._check_network_access_security(ast)
                issues.extend(network_issues)
            
            # Check for data exfiltration patterns
            data_exfiltration_issues = await self._check_data_exfiltration(ast)
            issues.extend(data_exfiltration_issues)
            
            # Check for external script execution
            external_script_issues = await self._check_external_script_execution(ast)
            issues.extend(external_script_issues)
            
            # Check for cross-domain access
            cross_domain_issues = await self._check_cross_domain_access(ast)
            issues.extend(cross_domain_issues)
            
        except Exception as e:
            self.logger.error(
                "M code security analysis failed",
                connection_id=ast.connection_id,
                error=str(e)
            )
        
        return issues
    
    async def _check_unsafe_functions(self, ast: MCodeAST) -> List[MCodeSecurityIssue]:
        """Check for usage of unsafe M functions."""
        issues = []
        
        for function_name in ast.functions_used:
            if function_name in self._unsafe_functions:
                risk_info = self._unsafe_functions[function_name]
                
                issues.append(MCodeSecurityIssue(
                    issue_type="unsafe_function_usage",
                    severity=risk_info["severity"],
                    description=f"Usage of unsafe function: {function_name}",
                    recommendation=risk_info["recommendation"],
                    code_location=f"Function: {function_name}",
                    evidence=f"Function '{function_name}' used in M code",
                    function_name=function_name,
                    metadata={
                        "unsafe_function": function_name,
                        "risk_category": risk_info["category"]
                    }
                ))
        
        return issues
    
    async def _check_dynamic_execution(self, ast: MCodeAST) -> List[MCodeSecurityIssue]:
        """Check for dynamic code execution patterns."""
        issues = []
        
        code = ast.raw_code
        
        for pattern_name, pattern_info in self._dynamic_execution_patterns.items():
            matches = re.finditer(pattern_info["pattern"], code, re.IGNORECASE | re.MULTILINE)
            
            for match in matches:
                line_number = self._get_line_number(code, match.start())
                context = self._extract_code_context(code, match.start(), match.end())
                
                issues.append(MCodeSecurityIssue(
                    issue_type="dynamic_code_execution",
                    severity=pattern_info["severity"],
                    description=f"Dynamic code execution detected: {pattern_name}",
                    recommendation=pattern_info["recommendation"],
                    code_location=f"Line {line_number}",
                    evidence=match.group(0),
                    line_number=line_number,
                    metadata={
                        "pattern_name": pattern_name,
                        "context": context,
                        "match_position": match.start()
                    }
                ))
        
        return issues
    
    async def _check_injection_vulnerabilities(self, ast: MCodeAST) -> List[MCodeSecurityIssue]:
        """Check for injection vulnerability patterns."""
        issues = []
        
        code = ast.raw_code
        
        for pattern_name, pattern_info in self._injection_patterns.items():
            matches = re.finditer(pattern_info["pattern"], code, re.IGNORECASE | re.MULTILINE)
            
            for match in matches:
                line_number = self._get_line_number(code, match.start())
                context = self._extract_code_context(code, match.start(), match.end())
                
                # Additional validation for injection patterns
                if self._validate_injection_pattern(match, context):
                    issues.append(MCodeSecurityIssue(
                        issue_type="injection_vulnerability",
                        severity=pattern_info["severity"],
                        description=f"Potential injection vulnerability: {pattern_name}",
                        recommendation=pattern_info["recommendation"],
                        code_location=f"Line {line_number}",
                        evidence=match.group(0),
                        line_number=line_number,
                        metadata={
                            "injection_type": pattern_name,
                            "context": context,
                            "match_position": match.start()
                        }
                    ))
        
        return issues
    
    async def _check_file_access_security(self, ast: MCodeAST) -> List[MCodeSecurityIssue]:
        """Check for file system access security issues."""
        issues = []
        
        code = ast.raw_code
        
        for pattern_name, pattern_info in self._file_access_patterns.items():
            matches = re.finditer(pattern_info["pattern"], code, re.IGNORECASE | re.MULTILINE)
            
            for match in matches:
                line_number = self._get_line_number(code, match.start())
                
                # Extract file path from match
                file_path = self._extract_file_path_from_match(match)
                
                # Check for security issues with the file path
                file_security_issues = self._analyze_file_path_security(file_path, pattern_name)
                
                for file_issue in file_security_issues:
                    issues.append(MCodeSecurityIssue(
                        issue_type="file_access_security",
                        severity=file_issue["severity"],
                        description=file_issue["description"],
                        recommendation=file_issue["recommendation"],
                        code_location=f"Line {line_number}",
                        evidence=match.group(0),
                        line_number=line_number,
                        metadata={
                            "file_path": file_path,
                            "access_type": pattern_name,
                            "security_issue": file_issue["issue_type"]
                        }
                    ))
        
        return issues
    
    async def _check_network_access_security(self, ast: MCodeAST) -> List[MCodeSecurityIssue]:
        """Check for network access security issues."""
        issues = []
        
        code = ast.raw_code
        
        for pattern_name, pattern_info in self._network_patterns.items():
            matches = re.finditer(pattern_info["pattern"], code, re.IGNORECASE | re.MULTILINE)
            
            for match in matches:
                line_number = self._get_line_number(code, match.start())
                
                # Extract URL/endpoint from match
                endpoint = self._extract_endpoint_from_match(match)
                
                # Analyze endpoint security
                endpoint_issues = self._analyze_endpoint_security(endpoint, pattern_name)
                
                for endpoint_issue in endpoint_issues:
                    issues.append(MCodeSecurityIssue(
                        issue_type="network_access_security",
                        severity=endpoint_issue["severity"],
                        description=endpoint_issue["description"],
                        recommendation=endpoint_issue["recommendation"],
                        code_location=f"Line {line_number}",
                        evidence=match.group(0),
                        line_number=line_number,
                        metadata={
                            "endpoint": endpoint,
                            "access_type": pattern_name,
                            "security_issue": endpoint_issue["issue_type"]
                        }
                    ))
        
        return issues
    
    async def _check_data_exfiltration(self, ast: MCodeAST) -> List[MCodeSecurityIssue]:
        """Check for data exfiltration patterns."""
        issues = []
        
        code = ast.raw_code
        
        for pattern_name, pattern_info in self._data_exfiltration_patterns.items():
            matches = re.finditer(pattern_info["pattern"], code, re.IGNORECASE | re.MULTILINE)
            
            for match in matches:
                line_number = self._get_line_number(code, match.start())
                context = self._extract_code_context(code, match.start(), match.end())
                
                issues.append(MCodeSecurityIssue(
                    issue_type="data_exfiltration_risk",
                    severity=pattern_info["severity"],
                    description=f"Potential data exfiltration pattern: {pattern_name}",
                    recommendation=pattern_info["recommendation"],
                    code_location=f"Line {line_number}",
                    evidence=match.group(0),
                    line_number=line_number,
                    metadata={
                        "exfiltration_type": pattern_name,
                        "context": context
                    }
                ))
        
        return issues
    
    async def _check_external_script_execution(self, ast: MCodeAST) -> List[MCodeSecurityIssue]:
        """Check for external script execution risks."""
        issues = []
        
        code = ast.raw_code
        
        # Look for patterns that might execute external scripts
        external_script_patterns = [
            (r'(?i)\.exe["\'\s]', "Executable file execution"),
            (r'(?i)\.bat["\'\s]', "Batch file execution"),
            (r'(?i)\.cmd["\'\s]', "Command file execution"),
            (r'(?i)\.ps1["\'\s]', "PowerShell script execution"),
            (r'(?i)\.vbs["\'\s]', "VBScript execution"),
            (r'(?i)\.js["\'\s]', "JavaScript execution"),
            (r'(?i)powershell', "PowerShell invocation"),
            (r'(?i)cmd\.exe', "Command prompt execution"),
            (r'(?i)wscript', "Windows Script Host"),
            (r'(?i)cscript', "Command-line script execution")
        ]
        
        for pattern, description in external_script_patterns:
            matches = re.finditer(pattern, code)
            
            for match in matches:
                line_number = self._get_line_number(code, match.start())
                
                issues.append(MCodeSecurityIssue(
                    issue_type="external_script_execution",
                    severity=SecuritySeverity.HIGH,
                    description=f"External script execution risk: {description}",
                    recommendation="Avoid executing external scripts, use built-in M functions instead",
                    code_location=f"Line {line_number}",
                    evidence=match.group(0),
                    line_number=line_number,
                    metadata={
                        "script_type": description,
                        "pattern_matched": pattern
                    }
                ))
        
        return issues
    
    async def _check_cross_domain_access(self, ast: MCodeAST) -> List[MCodeSecurityIssue]:
        """Check for cross-domain data access issues."""
        issues = []
        
        # Extract all URLs/domains from the code
        domains = self._extract_domains_from_code(ast.raw_code)
        
        if len(domains) > 1:
            issues.append(MCodeSecurityIssue(
                issue_type="cross_domain_access",
                severity=SecuritySeverity.MEDIUM,
                description=f"Cross-domain data access detected across {len(domains)} domains",
                recommendation="Review cross-domain access for compliance and security implications",
                code_location="Multiple locations",
                evidence=f"Domains: {', '.join(domains)}",
                metadata={
                    "domains": list(domains),
                    "domain_count": len(domains)
                }
            ))
        
        return issues
    
    def _validate_injection_pattern(self, match: re.Match, context: str) -> bool:
        """Validate if an injection pattern is a real risk."""
        # Simple validation - in practice, this would be more sophisticated
        matched_text = match.group(0).lower()
        
        # Check for common false positives
        false_positive_indicators = [
            "example", "sample", "test", "demo", "placeholder"
        ]
        
        return not any(indicator in matched_text for indicator in false_positive_indicators)
    
    def _extract_file_path_from_match(self, match: re.Match) -> str:
        """Extract file path from regex match."""
        # Try to extract file path from different groups
        for i in range(1, len(match.groups()) + 1):
            group = match.group(i)
            if group and ('\\' in group or '/' in group or '.' in group):
                return group.strip('"\'')
        
        return match.group(0).strip('"\'')
    
    def _analyze_file_path_security(self, file_path: str, access_type: str) -> List[Dict[str, Any]]:
        """Analyze security issues with file path."""
        issues = []
        
        if not file_path:
            return issues
        
        # Check for blocked file extensions
        for ext in self.blocked_file_extensions:
            if file_path.lower().endswith(ext):
                issues.append({
                    "issue_type": "blocked_file_extension",
                    "severity": SecuritySeverity.HIGH,
                    "description": f"Access to blocked file type: {ext}",
                    "recommendation": f"Avoid accessing {ext} files for security reasons"
                })
        
        # Check for path traversal attempts
        if '..' in file_path or '~' in file_path:
            issues.append({
                "issue_type": "path_traversal",
                "severity": SecuritySeverity.HIGH,
                "description": "Potential path traversal in file path",
                "recommendation": "Use absolute paths and validate file access"
            })
        
        # Check for system directory access
        system_paths = ['c:\\windows', 'c:\\system32', '/etc/', '/usr/bin/', '/bin/']
        if any(sys_path in file_path.lower() for sys_path in system_paths):
            issues.append({
                "issue_type": "system_directory_access",
                "severity": SecuritySeverity.MEDIUM,
                "description": "Access to system directory",
                "recommendation": "Avoid accessing system directories"
            })
        
        # Check for network paths
        if file_path.startswith('\\\\') or file_path.startswith('//'):
            issues.append({
                "issue_type": "network_path_access",
                "severity": SecuritySeverity.MEDIUM,
                "description": "Access to network path",
                "recommendation": "Ensure network paths are secure and authenticated"
            })
        
        return issues
    
    def _extract_endpoint_from_match(self, match: re.Match) -> str:
        """Extract endpoint/URL from regex match."""
        # Try to extract URL from different groups
        for i in range(1, len(match.groups()) + 1):
            group = match.group(i)
            if group and ('://' in group or group.startswith('www.')):
                return group.strip('"\'')
        
        return match.group(0).strip('"\'')
    
    def _analyze_endpoint_security(self, endpoint: str, access_type: str) -> List[Dict[str, Any]]:
        """Analyze security issues with network endpoint."""
        issues = []
        
        if not endpoint:
            return issues
        
        # Check for unencrypted protocols
        if endpoint.lower().startswith('http://'):
            issues.append({
                "issue_type": "unencrypted_endpoint",
                "severity": SecuritySeverity.MEDIUM,
                "description": "Unencrypted HTTP endpoint",
                "recommendation": "Use HTTPS for secure data transmission"
            })
        
        # Check for suspicious domains
        suspicious_domains = ['.tk', '.ml', '.ga', '.cf', 'bit.ly', 'tinyurl.com']
        if any(domain in endpoint.lower() for domain in suspicious_domains):
            issues.append({
                "issue_type": "suspicious_domain",
                "severity": SecuritySeverity.HIGH,
                "description": "Connection to suspicious domain",
                "recommendation": "Verify domain legitimacy before accessing"
            })
        
        # Check for IP addresses
        ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
        if re.search(ip_pattern, endpoint):
            issues.append({
                "issue_type": "ip_address_endpoint",
                "severity": SecuritySeverity.LOW,
                "description": "Connection to IP address instead of domain",
                "recommendation": "Use domain names for better security and maintainability"
            })
        
        return issues
    
    def _extract_domains_from_code(self, code: str) -> Set[str]:
        """Extract all domains from M code."""
        domains = set()
        
        # URL pattern to extract domains
        url_pattern = r'https?://([^/\s"\']+)'
        matches = re.findall(url_pattern, code, re.IGNORECASE)
        
        for match in matches:
            # Remove port if present
            domain = match.split(':')[0]
            domains.add(domain.lower())
        
        return domains
    
    def _get_line_number(self, code: str, position: int) -> int:
        """Get line number for a position in code."""
        return code[:position].count('\n') + 1
    
    def _extract_code_context(self, code: str, start: int, end: int, context_length: int = 100) -> str:
        """Extract context around code match."""
        context_start = max(0, start - context_length)
        context_end = min(len(code), end + context_length)
        
        return code[context_start:context_end]
    
    def _create_finding_from_issue(
        self,
        issue: MCodeSecurityIssue,
        ast: MCodeAST
    ) -> SecurityFinding:
        """Create a SecurityFinding from an MCodeSecurityIssue."""
        finding_id = f"mcode_{ast.connection_id}_{issue.issue_type}"
        
        return SecurityFinding(
            finding_id=finding_id,
            severity=issue.severity.value,
            category="m_code_security",
            description=issue.description,
            location=f"M Code ({ast.connection_id}): {issue.code_location}",
            recommendation=issue.recommendation,
            pattern_matched=issue.issue_type,
            confidence=0.8
        )
    
    def _get_unsafe_functions(self) -> Dict[str, Dict[str, Any]]:
        """Get dictionary of unsafe M functions and their risk information."""
        return {
            "Web.Contents": {
                "severity": SecuritySeverity.MEDIUM,
                "category": "network_access",
                "recommendation": "Ensure URLs are trusted and use HTTPS when possible"
            },
            "File.Contents": {
                "severity": SecuritySeverity.MEDIUM,
                "category": "file_access",
                "recommendation": "Validate file paths and ensure files are from trusted sources"
            },
            "Folder.Contents": {
                "severity": SecuritySeverity.MEDIUM,
                "category": "file_access",
                "recommendation": "Ensure folder access is necessary and paths are validated"
            },
            "Json.Document": {
                "severity": SecuritySeverity.LOW,
                "category": "data_parsing",
                "recommendation": "Validate JSON sources and handle parsing errors securely"
            },
            "Xml.Document": {
                "severity": SecuritySeverity.LOW,
                "category": "data_parsing",
                "recommendation": "Validate XML sources and be aware of XXE vulnerabilities"
            },
            "Csv.Document": {
                "severity": SecuritySeverity.LOW,
                "category": "data_parsing",
                "recommendation": "Validate CSV sources and handle malformed data"
            },
            "Excel.Workbook": {
                "severity": SecuritySeverity.LOW,
                "category": "file_access",
                "recommendation": "Ensure Excel files are from trusted sources"
            }
        }
    
    def _get_injection_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Get injection vulnerability patterns."""
        return {
            "sql_injection": {
                "pattern": r'(?i)(select|insert|update|delete|drop|create|alter)\s+.*?\+.*?["\']',
                "severity": SecuritySeverity.HIGH,
                "recommendation": "Use parameterized queries instead of string concatenation"
            },
            "command_injection": {
                "pattern": r'(?i)(cmd|powershell|bash|sh)\s*.*?\+.*?["\']',
                "severity": SecuritySeverity.CRITICAL,
                "recommendation": "Avoid dynamic command construction, use safe alternatives"
            },
            "path_injection": {
                "pattern": r'(?i)(file\.contents|folder\.contents)\s*\(.*?\+.*?["\']',
                "severity": SecuritySeverity.HIGH,
                "recommendation": "Validate and sanitize file paths, avoid dynamic path construction"
            },
            "url_injection": {
                "pattern": r'(?i)(web\.contents)\s*\(.*?\+.*?["\']',
                "severity": SecuritySeverity.HIGH,
                "recommendation": "Validate URLs and avoid dynamic URL construction"
            }
        }
    
    def _get_dynamic_execution_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Get dynamic code execution patterns."""
        return {
            "expression_evaluate": {
                "pattern": r'(?i)expression\.evaluate\s*\(',
                "severity": SecuritySeverity.CRITICAL,
                "recommendation": "Avoid dynamic expression evaluation, use static code instead"
            },
            "function_invoke": {
                "pattern": r'(?i)function\.invoke\s*\(',
                "severity": SecuritySeverity.HIGH,
                "recommendation": "Avoid dynamic function invocation, use direct function calls"
            },
            "record_field_dynamic": {
                "pattern": r'(?i)record\.field\s*\([^,]+,\s*[^)]*\+[^)]*\)',
                "severity": SecuritySeverity.MEDIUM,
                "recommendation": "Avoid dynamic field access, use static field names"
            }
        }
    
    def _get_file_access_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Get file access patterns."""
        return {
            "file_contents": {
                "pattern": r'(?i)file\.contents\s*\(\s*["\']([^"\']+)["\']',
                "severity": SecuritySeverity.MEDIUM,
                "recommendation": "Validate file paths and ensure files are from trusted sources"
            },
            "folder_contents": {
                "pattern": r'(?i)folder\.contents\s*\(\s*["\']([^"\']+)["\']',
                "severity": SecuritySeverity.MEDIUM,
                "recommendation": "Validate folder paths and ensure access is necessary"
            },
            "excel_workbook": {
                "pattern": r'(?i)excel\.workbook\s*\(\s*["\']([^"\']+)["\']',
                "severity": SecuritySeverity.LOW,
                "recommendation": "Ensure Excel files are from trusted sources"
            }
        }
    
    def _get_network_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Get network access patterns."""
        return {
            "web_contents": {
                "pattern": r'(?i)web\.contents\s*\(\s*["\']([^"\']+)["\']',
                "severity": SecuritySeverity.MEDIUM,
                "recommendation": "Ensure URLs are trusted and use HTTPS when possible"
            },
            "odata_feed": {
                "pattern": r'(?i)odata\.feed\s*\(\s*["\']([^"\']+)["\']',
                "severity": SecuritySeverity.MEDIUM,
                "recommendation": "Validate OData endpoints and use secure connections"
            },
            "web_page": {
                "pattern": r'(?i)web\.page\s*\(\s*["\']([^"\']+)["\']',
                "severity": SecuritySeverity.MEDIUM,
                "recommendation": "Ensure web pages are from trusted sources"
            }
        }
    
    def _get_data_exfiltration_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Get data exfiltration patterns."""
        return {
            "external_web_post": {
                "pattern": r'(?i)web\.contents\s*\([^,]+,\s*\[[^]]*method\s*=\s*["\']post["\']',
                "severity": SecuritySeverity.HIGH,
                "recommendation": "Review POST requests to external URLs for data exfiltration risks"
            },
            "email_send": {
                "pattern": r'(?i)(smtp|email|mail)\.',
                "severity": SecuritySeverity.MEDIUM,
                "recommendation": "Review email functionality for potential data exfiltration"
            },
            "ftp_upload": {
                "pattern": r'(?i)(ftp|sftp)\.',
                "severity": SecuritySeverity.HIGH,
                "recommendation": "Review FTP operations for potential data exfiltration"
            },
            "cloud_upload": {
                "pattern": r'(?i)(azure|aws|gcp|s3|blob)\.',
                "severity": SecuritySeverity.MEDIUM,
                "recommendation": "Review cloud service operations for data handling compliance"
            }
        }
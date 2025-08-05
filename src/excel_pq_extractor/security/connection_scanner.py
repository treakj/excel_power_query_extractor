"""
Connection security scanner for Power Query connections.

This module provides comprehensive security analysis of Power Query connections
including encryption, authentication methods, network security, and connection
configuration vulnerabilities.
"""

import re
import urllib.parse
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple, Union

import structlog

from ..core.exceptions import SecurityScanError
from ..core.models import PowerQueryConnection, SecurityFinding, SecuritySeverity
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from .scanner import BaseSecurityScanner, ScanContext


logger = get_logger(__name__)


@dataclass
class ConnectionSecurityIssue:
    """Represents a connection security issue."""
    issue_type: str
    severity: SecuritySeverity
    description: str
    recommendation: str
    affected_parameter: Optional[str] = None
    evidence: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ConnectionSecurityScanner(BaseSecurityScanner):
    """
    Connection security scanner for Power Query connections.
    
    Analyzes connections for:
    - Unencrypted connections (HTTP, FTP, etc.)
    - Weak authentication methods
    - Missing encryption parameters
    - Insecure connection configurations
    - External data source security risks
    - Cross-domain data access issues
    - Network security vulnerabilities
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """Initialize connection security scanner."""
        super().__init__(config_manager)
        
        # Security configuration
        self.check_encryption = config_manager.get("security.connection.check_encryption", True)
        self.check_authentication = config_manager.get("security.connection.check_authentication", True)
        self.check_network_security = config_manager.get("security.connection.check_network_security", True)
        self.allowed_domains = set(config_manager.get("security.connection.allowed_domains", []))
        self.blocked_domains = set(config_manager.get("security.connection.blocked_domains", []))
        
        # Security rules
        self._insecure_protocols = self._get_insecure_protocols()
        self._weak_auth_methods = self._get_weak_auth_methods()
        self._encryption_parameters = self._get_encryption_parameters()
        self._security_headers = self._get_security_headers()
    
    async def initialize(self) -> None:
        """Initialize the connection security scanner."""
        if self._initialized:
            return
        
        self.logger.info("Initializing connection security scanner")
        
        try:
            self._initialized = True
            self.logger.info("Connection security scanner initialized successfully")
            
        except Exception as e:
            self.logger.error("Connection security scanner initialization failed", error=str(e))
            raise SecurityScanError(f"Connection security scanner initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up scanner resources."""
        self._initialized = False
    
    async def scan(
        self,
        context: ScanContext,
        connections: Optional[List[PowerQueryConnection]] = None,
        **kwargs
    ) -> List[SecurityFinding]:
        """
        Scan connections for security issues.
        
        Args:
            context: Scan context
            connections: List of connections to scan
            
        Returns:
            List of security findings
        """
        if not self._initialized:
            await self.initialize()
        
        if not connections:
            return []
        
        findings = []
        
        try:
            for connection in connections:
                connection_issues = await self._analyze_connection_security(connection, context)
                
                for issue in connection_issues:
                    finding = self._create_finding_from_issue(issue, connection)
                    findings.append(finding)
            
            self.logger.info(
                "Connection security scan completed",
                scan_id=context.scan_id,
                connections_scanned=len(connections),
                findings_count=len(findings)
            )
            
            return findings
            
        except Exception as e:
            self.logger.error("Connection security scan failed", scan_id=context.scan_id, error=str(e))
            raise SecurityScanError(f"Connection security scan failed: {e}")
    
    async def _analyze_connection_security(
        self,
        connection: PowerQueryConnection,
        context: ScanContext
    ) -> List[ConnectionSecurityIssue]:
        """Analyze security of a single connection."""
        issues = []
        
        try:
            # Extract connection details
            connection_details = self._extract_connection_details(connection)
            
            # Check encryption
            if self.check_encryption:
                encryption_issues = await self._check_encryption_security(connection_details, connection)
                issues.extend(encryption_issues)
            
            # Check authentication
            if self.check_authentication:
                auth_issues = await self._check_authentication_security(connection_details, connection)
                issues.extend(auth_issues)
            
            # Check network security
            if self.check_network_security:
                network_issues = await self._check_network_security(connection_details, connection)
                issues.extend(network_issues)
            
            # Check configuration security
            config_issues = await self._check_configuration_security(connection_details, connection)
            issues.extend(config_issues)
            
            # Check external data source security
            external_issues = await self._check_external_data_security(connection_details, connection)
            issues.extend(external_issues)
            
        except Exception as e:
            self.logger.error(
                "Connection security analysis failed",
                connection_id=connection.connection_id,
                error=str(e)
            )
        
        return issues
    
    async def _check_encryption_security(
        self,
        connection_details: Dict[str, Any],
        connection: PowerQueryConnection
    ) -> List[ConnectionSecurityIssue]:
        """Check encryption-related security issues."""
        issues = []
        
        # Check for unencrypted protocols
        protocol = connection_details.get("protocol", "").lower()
        if protocol in self._insecure_protocols:
            secure_alternative = self._insecure_protocols[protocol]
            
            issues.append(ConnectionSecurityIssue(
                issue_type="unencrypted_protocol",
                severity=SecuritySeverity.HIGH,
                description=f"Connection uses unencrypted protocol: {protocol.upper()}",
                recommendation=f"Use {secure_alternative} instead of {protocol.upper()} for secure data transmission",
                affected_parameter="protocol",
                evidence=f"Protocol: {protocol}",
                metadata={"insecure_protocol": protocol, "secure_alternative": secure_alternative}
            ))
        
        # Check for disabled encryption
        encryption_disabled = self._check_encryption_disabled(connection_details)
        if encryption_disabled:
            issues.append(ConnectionSecurityIssue(
                issue_type="encryption_disabled",
                severity=SecuritySeverity.HIGH,
                description="Encryption is explicitly disabled in connection",
                recommendation="Enable SSL/TLS encryption for secure data transmission",
                affected_parameter="encryption",
                evidence=encryption_disabled,
                metadata={"encryption_setting": encryption_disabled}
            ))
        
        # Check for weak encryption settings
        weak_encryption = self._check_weak_encryption(connection_details)
        if weak_encryption:
            issues.append(ConnectionSecurityIssue(
                issue_type="weak_encryption",
                severity=SecuritySeverity.MEDIUM,
                description=f"Weak encryption configuration detected: {weak_encryption}",
                recommendation="Use strong encryption protocols (TLS 1.2 or higher)",
                affected_parameter="encryption_method",
                evidence=weak_encryption,
                metadata={"weak_encryption_method": weak_encryption}
            ))
        
        # Check for missing encryption parameters
        missing_encryption = self._check_missing_encryption_params(connection_details)
        if missing_encryption:
            issues.append(ConnectionSecurityIssue(
                issue_type="missing_encryption_params",
                severity=SecuritySeverity.MEDIUM,
                description="Missing encryption parameters in connection",
                recommendation="Explicitly configure encryption settings for better security",
                affected_parameter="encryption_config",
                evidence=f"Missing: {', '.join(missing_encryption)}",
                metadata={"missing_parameters": missing_encryption}
            ))
        
        return issues
    
    async def _check_authentication_security(
        self,
        connection_details: Dict[str, Any],
        connection: PowerQueryConnection
    ) -> List[ConnectionSecurityIssue]:
        """Check authentication-related security issues."""
        issues = []
        
        # Check for weak authentication methods
        auth_method = connection_details.get("authentication_method", "").lower()
        if auth_method in self._weak_auth_methods:
            issues.append(ConnectionSecurityIssue(
                issue_type="weak_authentication",
                severity=SecuritySeverity.MEDIUM,
                description=f"Weak authentication method: {auth_method}",
                recommendation="Use stronger authentication methods like Windows Authentication or OAuth",
                affected_parameter="authentication_method",
                evidence=f"Auth method: {auth_method}",
                metadata={"weak_auth_method": auth_method}
            ))
        
        # Check for anonymous access
        if self._is_anonymous_access(connection_details):
            issues.append(ConnectionSecurityIssue(
                issue_type="anonymous_access",
                severity=SecuritySeverity.HIGH,
                description="Connection allows anonymous access",
                recommendation="Implement proper authentication to prevent unauthorized access",
                affected_parameter="authentication",
                evidence="Anonymous access enabled",
                metadata={"anonymous_access": True}
            ))
        
        # Check for basic authentication over unencrypted connection
        if self._is_basic_auth_unencrypted(connection_details):
            issues.append(ConnectionSecurityIssue(
                issue_type="basic_auth_unencrypted",
                severity=SecuritySeverity.HIGH,
                description="Basic authentication used over unencrypted connection",
                recommendation="Use HTTPS/TLS when using basic authentication",
                affected_parameter="authentication_security",
                evidence="Basic auth over HTTP",
                metadata={"basic_auth_unencrypted": True}
            ))
        
        # Check for hardcoded credentials (this overlaps with credential scanner but from connection perspective)
        if self._has_embedded_credentials(connection_details):
            issues.append(ConnectionSecurityIssue(
                issue_type="embedded_credentials",
                severity=SecuritySeverity.CRITICAL,
                description="Connection contains embedded credentials",
                recommendation="Use secure credential storage or integrated authentication",
                affected_parameter="credentials",
                evidence="Embedded credentials detected",
                metadata={"embedded_credentials": True}
            ))
        
        return issues
    
    async def _check_network_security(
        self,
        connection_details: Dict[str, Any],
        connection: PowerQueryConnection
    ) -> List[ConnectionSecurityIssue]:
        """Check network-related security issues."""
        issues = []
        
        # Check for connections to blocked domains
        host = connection_details.get("host", "")
        if host and self._is_blocked_domain(host):
            issues.append(ConnectionSecurityIssue(
                issue_type="blocked_domain",
                severity=SecuritySeverity.HIGH,
                description=f"Connection to blocked domain: {host}",
                recommendation="Avoid connections to untrusted or blocked domains",
                affected_parameter="host",
                evidence=f"Host: {host}",
                metadata={"blocked_host": host}
            ))
        
        # Check for connections to non-whitelisted domains (if whitelist is configured)
        if self.allowed_domains and host and not self._is_allowed_domain(host):
            issues.append(ConnectionSecurityIssue(
                issue_type="non_whitelisted_domain",
                severity=SecuritySeverity.MEDIUM,
                description=f"Connection to non-whitelisted domain: {host}",
                recommendation="Ensure domain is approved for data access",
                affected_parameter="host",
                evidence=f"Host: {host}",
                metadata={"non_whitelisted_host": host}
            ))
        
        # Check for suspicious ports
        port = connection_details.get("port")
        if port and self._is_suspicious_port(port):
            issues.append(ConnectionSecurityIssue(
                issue_type="suspicious_port",
                severity=SecuritySeverity.MEDIUM,
                description=f"Connection uses suspicious port: {port}",
                recommendation="Verify that the port is necessary and secure",
                affected_parameter="port",
                evidence=f"Port: {port}",
                metadata={"suspicious_port": port}
            ))
        
        # Check for IP addresses instead of domain names
        if self._is_ip_address(host):
            issues.append(ConnectionSecurityIssue(
                issue_type="ip_address_connection",
                severity=SecuritySeverity.LOW,
                description=f"Connection uses IP address instead of domain name: {host}",
                recommendation="Use domain names instead of IP addresses for better maintainability",
                affected_parameter="host",
                evidence=f"IP: {host}",
                metadata={"ip_address": host}
            ))
        
        # Check for localhost/internal network connections
        if self._is_internal_network(host):
            issues.append(ConnectionSecurityIssue(
                issue_type="internal_network_access",
                severity=SecuritySeverity.LOW,
                description=f"Connection to internal network: {host}",
                recommendation="Ensure internal network access is intentional and secure",
                affected_parameter="host",
                evidence=f"Internal host: {host}",
                metadata={"internal_host": host}
            ))
        
        return issues
    
    async def _check_configuration_security(
        self,
        connection_details: Dict[str, Any],
        connection: PowerQueryConnection
    ) -> List[ConnectionSecurityIssue]:
        """Check configuration-related security issues."""
        issues = []
        
        # Check for overly permissive timeout settings
        timeout = connection_details.get("timeout")
        if timeout and self._is_excessive_timeout(timeout):
            issues.append(ConnectionSecurityIssue(
                issue_type="excessive_timeout",
                severity=SecuritySeverity.LOW,
                description=f"Connection timeout is excessively long: {timeout}",
                recommendation="Use reasonable timeout values to prevent resource exhaustion",
                affected_parameter="timeout",
                evidence=f"Timeout: {timeout}",
                metadata={"timeout_value": timeout}
            ))
        
        # Check for disabled certificate validation
        if self._is_cert_validation_disabled(connection_details):
            issues.append(ConnectionSecurityIssue(
                issue_type="cert_validation_disabled",
                severity=SecuritySeverity.HIGH,
                description="SSL certificate validation is disabled",
                recommendation="Enable SSL certificate validation to prevent man-in-the-middle attacks",
                affected_parameter="ssl_validation",
                evidence="Certificate validation disabled",
                metadata={"cert_validation_disabled": True}
            ))
        
        # Check for insecure connection pooling
        if self._has_insecure_pooling(connection_details):
            issues.append(ConnectionSecurityIssue(
                issue_type="insecure_connection_pooling",
                severity=SecuritySeverity.MEDIUM,
                description="Insecure connection pooling configuration",
                recommendation="Review connection pooling settings for security implications",
                affected_parameter="connection_pooling",
                evidence="Insecure pooling detected",
                metadata={"insecure_pooling": True}
            ))
        
        return issues
    
    async def _check_external_data_security(
        self,
        connection_details: Dict[str, Any],
        connection: PowerQueryConnection
    ) -> List[ConnectionSecurityIssue]:
        """Check external data source security issues."""
        issues = []
        
        # Check for cross-domain data access
        if self._is_cross_domain_access(connection_details):
            issues.append(ConnectionSecurityIssue(
                issue_type="cross_domain_access",
                severity=SecuritySeverity.MEDIUM,
                description="Connection accesses data across different domains",
                recommendation="Review cross-domain data access for compliance and security",
                affected_parameter="data_source",
                evidence="Cross-domain access detected",
                metadata={"cross_domain": True}
            ))
        
        # Check for public data sources
        if self._is_public_data_source(connection_details):
            issues.append(ConnectionSecurityIssue(
                issue_type="public_data_source",
                severity=SecuritySeverity.LOW,
                description="Connection accesses public data sources",
                recommendation="Ensure public data sources are trusted and appropriate for use",
                affected_parameter="data_source",
                evidence="Public data source detected",
                metadata={"public_source": True}
            ))
        
        # Check for cloud service connections without proper security
        cloud_security_issues = self._check_cloud_service_security(connection_details)
        issues.extend(cloud_security_issues)
        
        return issues
    
    def _extract_connection_details(self, connection: PowerQueryConnection) -> Dict[str, Any]:
        """Extract connection details for security analysis."""
        details = {}
        
        # Extract from source_info
        if connection.source_info:
            details.update(connection.source_info)
        
        # Parse connection string if present
        connection_string = self._find_connection_string(connection)
        if connection_string:
            parsed_details = self._parse_connection_string(connection_string)
            details.update(parsed_details)
        
        # Extract from M code
        if connection.m_code_raw:
            m_code_details = self._extract_from_m_code(connection.m_code_raw)
            details.update(m_code_details)
        
        return details
    
    def _find_connection_string(self, connection: PowerQueryConnection) -> Optional[str]:
        """Find connection string in connection data."""
        # Check source_info for connection string
        if connection.source_info:
            for key, value in connection.source_info.items():
                if isinstance(value, str) and ("server=" in value.lower() or "host=" in value.lower()):
                    return value
        
        # Check M code for connection strings
        if connection.m_code_raw:
            conn_string_patterns = [
                r'"[^"]*(?:server|host|database|data source)[^"]*"',
                r"'[^']*(?:server|host|database|data source)[^']*'"
            ]
            
            for pattern in conn_string_patterns:
                matches = re.findall(pattern, connection.m_code_raw, re.IGNORECASE)
                if matches:
                    return matches[0].strip('"\'')
        
        return None
    
    def _parse_connection_string(self, connection_string: str) -> Dict[str, Any]:
        """Parse connection string into components."""
        details = {}
        
        # Split by semicolon and parse key=value pairs
        parts = connection_string.split(';')
        
        for part in parts:
            if '=' in part:
                key, value = part.split('=', 1)
                key = key.strip().lower()
                value = value.strip().strip('"\'')
                
                # Map common connection string parameters
                if key in ['server', 'host', 'data source']:
                    details['host'] = value
                elif key in ['database', 'initial catalog']:
                    details['database'] = value
                elif key in ['port']:
                    details['port'] = int(value) if value.isdigit() else value
                elif key in ['encrypt', 'ssl', 'tls']:
                    details['encryption'] = value.lower() in ['true', '1', 'yes']
                elif key in ['integrated security', 'trusted_connection']:
                    details['integrated_auth'] = value.lower() in ['true', '1', 'yes', 'sspi']
                elif key in ['authentication', 'auth']:
                    details['authentication_method'] = value
                else:
                    details[key] = value
        
        # Extract protocol from host if present
        if 'host' in details:
            host = details['host']
            if '://' in host:
                protocol, host_part = host.split('://', 1)
                details['protocol'] = protocol
                details['host'] = host_part
        
        return details
    
    def _extract_from_m_code(self, m_code: str) -> Dict[str, Any]:
        """Extract connection details from M code."""
        details = {}
        
        # Look for URL patterns
        url_pattern = r'(https?|ftp|ftps)://([^/\s"\']+)'
        url_matches = re.findall(url_pattern, m_code, re.IGNORECASE)
        
        for protocol, host in url_matches:
            details['protocol'] = protocol.lower()
            details['host'] = host
            break  # Use first match
        
        # Look for authentication methods
        auth_patterns = [
            (r'(?i)authentication\s*=\s*["\']([^"\']+)["\']', 'authentication_method'),
            (r'(?i)auth\s*=\s*["\']([^"\']+)["\']', 'authentication_method'),
            (r'(?i)integrated\s*security\s*=\s*["\']?([^"\';\s]+)["\']?', 'integrated_auth'),
        ]
        
        for pattern, key in auth_patterns:
            matches = re.findall(pattern, m_code)
            if matches:
                details[key] = matches[0]
        
        # Look for encryption settings
        encryption_patterns = [
            (r'(?i)encrypt\s*=\s*["\']?([^"\';\s]+)["\']?', 'encryption'),
            (r'(?i)ssl\s*=\s*["\']?([^"\';\s]+)["\']?', 'ssl'),
            (r'(?i)tls\s*=\s*["\']?([^"\';\s]+)["\']?', 'tls'),
        ]
        
        for pattern, key in encryption_patterns:
            matches = re.findall(pattern, m_code)
            if matches:
                details[key] = matches[0].lower() in ['true', '1', 'yes']
        
        return details
    
    def _check_encryption_disabled(self, details: Dict[str, Any]) -> Optional[str]:
        """Check if encryption is explicitly disabled."""
        encryption_keys = ['encryption', 'ssl', 'tls', 'encrypt']
        
        for key in encryption_keys:
            if key in details:
                value = str(details[key]).lower()
                if value in ['false', '0', 'no', 'disabled']:
                    return f"{key}={value}"
        
        return None
    
    def _check_weak_encryption(self, details: Dict[str, Any]) -> Optional[str]:
        """Check for weak encryption methods."""
        weak_methods = ['ssl2', 'ssl3', 'tls1.0', 'tls1.1', 'rc4', 'des', '3des']
        
        for key, value in details.items():
            if isinstance(value, str):
                value_lower = value.lower()
                for weak_method in weak_methods:
                    if weak_method in value_lower:
                        return f"{key}={value}"
        
        return None
    
    def _check_missing_encryption_params(self, details: Dict[str, Any]) -> List[str]:
        """Check for missing encryption parameters."""
        missing = []
        
        # If we have a secure protocol, check for encryption params
        protocol = details.get('protocol', '').lower()
        if protocol in ['https', 'ftps', 'sftp']:
            expected_params = ['ssl', 'tls', 'encryption']
            if not any(param in details for param in expected_params):
                missing.extend(expected_params)
        
        return missing
    
    def _is_anonymous_access(self, details: Dict[str, Any]) -> bool:
        """Check if connection allows anonymous access."""
        auth_method = details.get('authentication_method', '').lower()
        return auth_method in ['anonymous', 'none', ''] and not details.get('integrated_auth', False)
    
    def _is_basic_auth_unencrypted(self, details: Dict[str, Any]) -> bool:
        """Check if basic auth is used over unencrypted connection."""
        auth_method = details.get('authentication_method', '').lower()
        protocol = details.get('protocol', '').lower()
        
        return auth_method == 'basic' and protocol in ['http', 'ftp']
    
    def _has_embedded_credentials(self, details: Dict[str, Any]) -> bool:
        """Check if connection has embedded credentials."""
        credential_keys = ['password', 'pwd', 'pass', 'secret', 'key', 'token']
        
        return any(key in details for key in credential_keys)
    
    def _is_blocked_domain(self, host: str) -> bool:
        """Check if host is in blocked domains."""
        if not self.blocked_domains:
            return False
        
        return any(blocked in host.lower() for blocked in self.blocked_domains)
    
    def _is_allowed_domain(self, host: str) -> bool:
        """Check if host is in allowed domains."""
        if not self.allowed_domains:
            return True  # No whitelist means all allowed
        
        return any(allowed in host.lower() for allowed in self.allowed_domains)
    
    def _is_suspicious_port(self, port: Union[int, str]) -> bool:
        """Check if port is suspicious."""
        try:
            port_num = int(port)
            # Common suspicious ports
            suspicious_ports = [
                22,    # SSH (might be unexpected)
                23,    # Telnet (insecure)
                135,   # RPC
                139,   # NetBIOS
                445,   # SMB
                1433,  # SQL Server (if not expected)
                3389,  # RDP
                5432,  # PostgreSQL (if not expected)
                6379,  # Redis (if not expected)
            ]
            
            return port_num in suspicious_ports
        except (ValueError, TypeError):
            return False
    
    def _is_ip_address(self, host: str) -> bool:
        """Check if host is an IP address."""
        if not host:
            return False
        
        # Simple IPv4 check
        parts = host.split('.')
        if len(parts) == 4:
            try:
                return all(0 <= int(part) <= 255 for part in parts)
            except ValueError:
                return False
        
        # Simple IPv6 check
        return ':' in host and len(host.split(':')) > 2
    
    def _is_internal_network(self, host: str) -> bool:
        """Check if host is on internal network."""
        if not host:
            return False
        
        internal_patterns = [
            'localhost', '127.0.0.1', '::1',
            '10.', '172.16.', '172.17.', '172.18.', '172.19.',
            '172.20.', '172.21.', '172.22.', '172.23.',
            '172.24.', '172.25.', '172.26.', '172.27.',
            '172.28.', '172.29.', '172.30.', '172.31.',
            '192.168.'
        ]
        
        host_lower = host.lower()
        return any(pattern in host_lower for pattern in internal_patterns)
    
    def _is_excessive_timeout(self, timeout: Union[int, str]) -> bool:
        """Check if timeout is excessively long."""
        try:
            timeout_seconds = int(timeout)
            return timeout_seconds > 300  # 5 minutes
        except (ValueError, TypeError):
            return False
    
    def _is_cert_validation_disabled(self, details: Dict[str, Any]) -> bool:
        """Check if certificate validation is disabled."""
        cert_keys = ['verify_ssl', 'ssl_verify', 'check_certificate', 'validate_cert']
        
        for key in cert_keys:
            if key in details:
                value = str(details[key]).lower()
                if value in ['false', '0', 'no', 'disabled']:
                    return True
        
        return False
    
    def _has_insecure_pooling(self, details: Dict[str, Any]) -> bool:
        """Check for insecure connection pooling."""
        pooling_keys = ['pooling', 'connection_pooling', 'pool']
        
        for key in pooling_keys:
            if key in details:
                value = str(details[key]).lower()
                # This is a simplified check - in reality, you'd need more sophisticated logic
                if 'insecure' in value or 'unsafe' in value:
                    return True
        
        return False
    
    def _is_cross_domain_access(self, details: Dict[str, Any]) -> bool:
        """Check for cross-domain data access."""
        # This is a simplified implementation
        # In practice, you'd need to track the domains being accessed
        host = details.get('host', '')
        return bool(host and '.' in host)  # Simplified check
    
    def _is_public_data_source(self, details: Dict[str, Any]) -> bool:
        """Check if data source is public."""
        public_indicators = [
            'api.', 'public.', 'open.', 'data.gov', 'github.com',
            'googleapis.com', 'amazonaws.com'
        ]
        
        host = details.get('host', '').lower()
        return any(indicator in host for indicator in public_indicators)
    
    def _check_cloud_service_security(self, details: Dict[str, Any]) -> List[ConnectionSecurityIssue]:
        """Check cloud service specific security issues."""
        issues = []
        
        host = details.get('host', '').lower()
        
        # AWS specific checks
        if 'amazonaws.com' in host:
            if not details.get('encryption', True):
                issues.append(ConnectionSecurityIssue(
                    issue_type="aws_unencrypted",
                    severity=SecuritySeverity.HIGH,
                    description="AWS connection without encryption",
                    recommendation="Enable encryption for AWS connections",
                    affected_parameter="encryption",
                    evidence="AWS connection without encryption",
                    metadata={"cloud_provider": "aws"}
                ))
        
        # Azure specific checks
        if 'azure.com' in host or 'windows.net' in host:
            if not details.get('ssl', True):
                issues.append(ConnectionSecurityIssue(
                    issue_type="azure_unencrypted",
                    severity=SecuritySeverity.HIGH,
                    description="Azure connection without SSL",
                    recommendation="Enable SSL for Azure connections",
                    affected_parameter="ssl",
                    evidence="Azure connection without SSL",
                    metadata={"cloud_provider": "azure"}
                ))
        
        return issues
    
    def _create_finding_from_issue(
        self,
        issue: ConnectionSecurityIssue,
        connection: PowerQueryConnection
    ) -> SecurityFinding:
        """Create a SecurityFinding from a ConnectionSecurityIssue."""
        finding_id = f"conn_{connection.connection_id}_{issue.issue_type}"
        
        return SecurityFinding(
            finding_id=finding_id,
            severity=issue.severity.value,
            category="connection_security",
            description=issue.description,
            location=f"Connection: {connection.name}",
            recommendation=issue.recommendation,
            pattern_matched=issue.issue_type,
            confidence=0.9  # High confidence for connection analysis
        )
    
    def _get_insecure_protocols(self) -> Dict[str, str]:
        """Get mapping of insecure protocols to secure alternatives."""
        return {
            "http": "HTTPS",
            "ftp": "SFTP/FTPS",
            "telnet": "SSH",
            "smtp": "SMTPS",
            "pop3": "POP3S",
            "imap": "IMAPS",
            "ldap": "LDAPS"
        }
    
    def _get_weak_auth_methods(self) -> Set[str]:
        """Get set of weak authentication methods."""
        return {
            "basic", "digest", "ntlm", "anonymous", "none", "plain"
        }
    
    def _get_encryption_parameters(self) -> Set[str]:
        """Get set of encryption-related parameters."""
        return {
            "ssl", "tls", "encrypt", "encryption", "secure", "https"
        }
    
    def _get_security_headers(self) -> Set[str]:
        """Get set of security-related headers."""
        return {
            "authorization", "authentication", "x-api-key", "bearer",
            "x-auth-token", "x-access-token"
        }
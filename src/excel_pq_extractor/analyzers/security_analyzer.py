"""
Security analyzer for Excel Power Query Extractor.

This module provides comprehensive security vulnerability scanning, credential detection,
and risk assessment for Power Query connections and M code using the advanced security framework.
"""

from typing import List, Optional

import structlog

from ..core.exceptions import SecurityScanError
from ..core.models import PowerQueryConnection, MCodeAST, SecurityReport, SecurityFinding
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from ..security.scanner import SecurityScanner


logger = get_logger(__name__)


class SecurityAnalyzer:
    """
    Enhanced security vulnerability analyzer for Power Query connections.
    
    This analyzer now uses the comprehensive security framework to provide:
    - Advanced credential detection
    - Connection security analysis
    - M code vulnerability scanning
    - Data privacy and compliance checking
    - ML-based anomaly detection
    - Intelligent recommendations
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize security analyzer.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        
        # Initialize the comprehensive security scanner
        self._security_scanner: Optional[SecurityScanner] = None
        
        # Security configuration
        self.scan_enabled = config_manager.get("security.scan_enabled", True)
        self.risk_thresholds = config_manager.get("security.risk_thresholds", {
            "low": 0.3,
            "medium": 0.6,
            "high": 0.8
        })
        
        # Legacy support for existing patterns
        self._security_patterns = {}
    
    async def initialize(self) -> None:
        """Initialize the security analyzer and comprehensive security scanner."""
        if self._initialized:
            return
        
        logger.info("Initializing enhanced security analyzer")
        
        try:
            # Initialize the comprehensive security scanner
            self._security_scanner = SecurityScanner(self.config)
            await self._security_scanner.initialize()
            
            # Load legacy security patterns for backward compatibility
            await self._load_security_patterns()
            
            self._initialized = True
            logger.info("Enhanced security analyzer initialized successfully")
            
        except Exception as e:
            logger.error("Security analyzer initialization failed", error=str(e))
            raise SecurityScanError(f"Security analyzer initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up analyzer resources."""
        logger.info("Cleaning up security analyzer")
        
        if self._security_scanner:
            await self._security_scanner.cleanup()
        
        self._initialized = False
    
    async def scan_all(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> SecurityReport:
        """
        Perform comprehensive security scan on connections and code using the enhanced framework.
        
        Args:
            connections: List of Power Query connections
            parsed_code: List of parsed M code AST objects
            
        Returns:
            SecurityReport with findings and risk assessment
            
        Raises:
            SecurityScanError: If scanning fails
        """
        if not self._initialized:
            await self.initialize()
        
        if not self.scan_enabled:
            logger.info("Security scanning is disabled")
            return SecurityReport(findings=[], risk_score=0.0)
        
        logger.debug("Starting comprehensive security scan with enhanced framework",
                    connection_count=len(connections),
                    code_count=len(parsed_code))
        
        try:
            # Use the comprehensive security scanner
            if self._security_scanner:
                report = await self._security_scanner.scan_all(connections, parsed_code)
                
                logger.debug("Enhanced security scan completed",
                            finding_count=len(report.findings),
                            risk_score=report.risk_score)
                
                return report
            else:
                # Fallback to legacy scanning if comprehensive scanner not available
                return await self._legacy_scan_all(connections, parsed_code)
            
        except Exception as e:
            logger.error("Security scan failed", error=str(e))
            raise SecurityScanError(f"Security scan failed: {e}")
    
    async def _legacy_scan_all(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> SecurityReport:
        """Legacy security scanning for backward compatibility."""
        logger.warning("Using legacy security scanning - comprehensive scanner not available")
        
        all_findings = []
        
        # Scan connections for credentials
        connection_findings = await self.scan_credentials(connections)
        all_findings.extend(connection_findings)
        
        # Scan M code for security issues
        for ast in parsed_code:
            code_findings = await self.scan_m_code(ast)
            all_findings.extend(code_findings)
        
        # Calculate overall risk score
        risk_score = await self.calculate_risk_score(all_findings)
        
        # Create security report
        report = SecurityReport(
            findings=all_findings,
            risk_score=risk_score,
            patterns_used=list(self._security_patterns.keys())
        )
        
        return report
    
    async def scan_credentials(self, connections: List[PowerQueryConnection]) -> List[SecurityFinding]:
        """
        Scan Power Query connections for embedded credentials.
        
        Args:
            connections: List of connections to scan
            
        Returns:
            List of security findings related to credentials
        """
        try:
            findings = []
            
            for connection in connections:
                # TODO: Implement credential scanning
                # This would scan connection strings and M code for:
                # - Hardcoded passwords
                # - API keys
                # - Connection strings with credentials
                # - Authentication tokens
                
                # Placeholder implementation
                if "password=" in connection.m_code_raw.lower():
                    finding = SecurityFinding(
                        finding_id=f"cred_{connection.connection_id}",
                        severity="high",
                        category="credentials",
                        description="Potential hardcoded password detected",
                        location=f"Connection: {connection.name}",
                        recommendation="Remove hardcoded credentials and use secure authentication methods"
                    )
                    findings.append(finding)
            
            logger.debug("Credential scan completed", finding_count=len(findings))
            return findings
            
        except Exception as e:
            logger.error("Credential scanning failed", error=str(e))
            raise SecurityScanError(f"Credential scanning failed: {e}")
    
    async def scan_m_code(self, ast: MCodeAST) -> List[SecurityFinding]:
        """
        Scan M code AST for security vulnerabilities.
        
        Args:
            ast: Parsed M code AST to scan
            
        Returns:
            List of security findings
        """
        try:
            findings = []
            
            # TODO: Implement M code security scanning
            # This would scan for:
            # - Hardcoded file paths
            # - Suspicious URLs
            # - Unsafe function usage
            # - Data exposure risks
            
            # Placeholder implementation
            if "c:\\" in ast.raw_code.lower():
                finding = SecurityFinding(
                    finding_id=f"path_{ast.connection_id}",
                    severity="medium",
                    category="hardcoded_paths",
                    description="Hardcoded file path detected",
                    location=f"Query: {ast.connection_id}",
                    recommendation="Use relative paths or configuration-based paths"
                )
                findings.append(finding)
            
            logger.debug("M code scan completed", 
                        connection_id=ast.connection_id,
                        finding_count=len(findings))
            
            return findings
            
        except Exception as e:
            logger.error("M code scanning failed", connection_id=ast.connection_id, error=str(e))
            raise SecurityScanError(f"M code scanning failed: {e}")
    
    async def calculate_risk_score(self, findings: List[SecurityFinding]) -> float:
        """
        Calculate overall risk score based on security findings.
        
        Args:
            findings: List of security findings
            
        Returns:
            Risk score between 0.0 and 10.0
        """
        try:
            if not findings:
                return 0.0
            
            # TODO: Implement sophisticated risk scoring
            # This would consider:
            # - Severity of findings
            # - Number of findings
            # - Categories of vulnerabilities
            # - Confidence levels
            
            # Simple scoring based on severity
            severity_weights = {
                "low": 1.0,
                "medium": 3.0,
                "high": 7.0,
                "critical": 10.0
            }
            
            total_score = 0.0
            for finding in findings:
                weight = severity_weights.get(finding.severity, 1.0)
                total_score += weight * finding.confidence
            
            # Normalize to 0-10 scale
            max_possible_score = len(findings) * 10.0
            if max_possible_score > 0:
                risk_score = min(10.0, (total_score / max_possible_score) * 10.0)
            else:
                risk_score = 0.0
            
            logger.debug("Risk score calculated", 
                        finding_count=len(findings),
                        risk_score=risk_score)
            
            return risk_score
            
        except Exception as e:
            logger.error("Risk score calculation failed", error=str(e))
            raise SecurityScanError(f"Risk score calculation failed: {e}")
    
    async def _load_security_patterns(self) -> None:
        """Load security patterns from configuration."""
        try:
            # TODO: Load actual security patterns from configuration files
            # This would load regex patterns for:
            # - Credential detection
            # - Path detection
            # - URL validation
            # - Function usage patterns
            
            # Placeholder patterns
            self._security_patterns = {
                "password_pattern": r"(?i)(password|pwd|pass)\s*=\s*[\"']([^\"']+)[\"']",
                "api_key_pattern": r"(?i)(api[_-]?key|apikey)\s*[=:]\s*[\"']([a-zA-Z0-9]{20,})[\"']",
                "file_path_pattern": r"[a-zA-Z]:\\[^\"']*",
                "url_pattern": r"https?://[^\s\"']+",
            }
            
            logger.debug("Security patterns loaded", pattern_count=len(self._security_patterns))
            
        except Exception as e:
            logger.error("Failed to load security patterns", error=str(e))
            raise SecurityScanError(f"Security pattern loading failed: {e}")
    
    def get_security_recommendations(self, findings: List[SecurityFinding]) -> List[str]:
        """
        Get security recommendations based on findings.
        
        Args:
            findings: List of security findings
            
        Returns:
            List of security recommendations
        """
        recommendations = []
        
        # TODO: Generate contextual recommendations based on findings
        
        if findings:
            recommendations.append("Review and address all security findings")
            recommendations.append("Implement secure credential management")
            recommendations.append("Use configuration-based settings instead of hardcoded values")
        
        return recommendations
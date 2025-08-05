"""
Comprehensive security scanner for Power Query connections and M code.

This module provides the main SecurityScanner class that orchestrates all
security scanning activities including credential detection, vulnerability
analysis, compliance checking, and security recommendations.
"""

import asyncio
import re
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple, Union

import structlog

from ..core.exceptions import SecurityScanError
from ..core.models import (
    PowerQueryConnection, 
    MCodeAST, 
    SecurityReport, 
    SecurityFinding, 
    SecuritySeverity,
    SecurityPattern
)
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class ScanType(str, Enum):
    """Types of security scans."""
    CREDENTIAL_DETECTION = "credential_detection"
    CONNECTION_SECURITY = "connection_security"
    M_CODE_SECURITY = "m_code_security"
    DATA_PRIVACY = "data_privacy"
    COMPLIANCE = "compliance"
    ANOMALY_DETECTION = "anomaly_detection"


class RiskCategory(str, Enum):
    """Security risk categories."""
    CREDENTIALS = "credentials"
    AUTHENTICATION = "authentication"
    ENCRYPTION = "encryption"
    DATA_EXPOSURE = "data_exposure"
    INJECTION = "injection"
    PRIVACY = "privacy"
    COMPLIANCE = "compliance"
    CONFIGURATION = "configuration"
    NETWORK = "network"
    ACCESS_CONTROL = "access_control"


@dataclass
class ScanContext:
    """Context information for security scans."""
    scan_id: str
    scan_type: ScanType
    start_time: datetime = field(default_factory=datetime.now)
    connection_count: int = 0
    code_count: int = 0
    patterns_loaded: int = 0
    rules_applied: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SecurityMetrics:
    """Security scanning metrics and statistics."""
    total_scans: int = 0
    findings_by_severity: Dict[str, int] = field(default_factory=dict)
    findings_by_category: Dict[str, int] = field(default_factory=dict)
    scan_duration: float = 0.0
    patterns_matched: int = 0
    false_positives_filtered: int = 0
    recommendations_generated: int = 0


class BaseSecurityScanner(ABC):
    """Base class for all security scanners."""
    
    def __init__(self, config_manager: ConfigurationManager):
        """Initialize base scanner."""
        self.config = config_manager
        self.logger = get_logger(self.__class__.__name__)
        self._initialized = False
        self._patterns: List[SecurityPattern] = []
        self._rules: Dict[str, Any] = {}
    
    @abstractmethod
    async def initialize(self) -> None:
        """Initialize the scanner."""
        pass
    
    @abstractmethod
    async def scan(self, context: ScanContext, **kwargs) -> List[SecurityFinding]:
        """Perform security scan."""
        pass
    
    @abstractmethod
    async def cleanup(self) -> None:
        """Clean up scanner resources."""
        pass
    
    def get_scanner_info(self) -> Dict[str, Any]:
        """Get scanner information."""
        return {
            "name": self.__class__.__name__,
            "initialized": self._initialized,
            "patterns_loaded": len(self._patterns),
            "rules_loaded": len(self._rules)
        }


class SecurityScanner:
    """
    Comprehensive security scanner for Power Query connections and M code.
    
    This is the main security scanner that orchestrates all security scanning
    activities and provides a unified interface for security analysis.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize security scanner.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.logger = get_logger(__name__)
        self._initialized = False
        
        # Scanner components
        self._scanners: Dict[ScanType, BaseSecurityScanner] = {}
        self._pattern_manager = None
        self._rule_engine = None
        self._finding_manager = None
        self._recommendation_engine = None
        self._compliance_checker = None
        self._anomaly_detector = None
        
        # Configuration
        self.scan_enabled = config_manager.get("security.scan_enabled", True)
        self.enabled_scans = set(config_manager.get("security.enabled_scans", [
            ScanType.CREDENTIAL_DETECTION.value,
            ScanType.CONNECTION_SECURITY.value,
            ScanType.M_CODE_SECURITY.value,
            ScanType.DATA_PRIVACY.value,
            ScanType.COMPLIANCE.value
        ]))
        
        # Performance settings
        self.max_concurrent_scans = config_manager.get("security.max_concurrent_scans", 5)
        self.scan_timeout = config_manager.get("security.scan_timeout_seconds", 300)
        self.enable_caching = config_manager.get("security.enable_caching", True)
        
        # Risk thresholds
        self.risk_thresholds = config_manager.get("security.risk_thresholds", {
            "low": 0.3,
            "medium": 0.6,
            "high": 0.8
        })
        
        # Metrics
        self._metrics = SecurityMetrics()
        self._scan_history: List[ScanContext] = []
    
    async def initialize(self) -> None:
        """Initialize the security scanner and all components."""
        if self._initialized:
            return
        
        self.logger.info("Initializing comprehensive security scanner")
        
        try:
            # Import and initialize scanner components
            from .patterns import SecurityPatternManager
            from .rules import SecurityRuleEngine
            from .findings import SecurityFindingManager
            from .recommendations import SecurityRecommendationEngine
            from .compliance import ComplianceChecker
            from .anomaly_detector import AnomalyDetector
            from .credential_scanner import CredentialScanner
            from .connection_scanner import ConnectionSecurityScanner
            from .mcode_scanner import MCodeSecurityScanner
            from .privacy_scanner import DataPrivacyScanner
            
            # Initialize core components
            self._pattern_manager = SecurityPatternManager(self.config)
            self._rule_engine = SecurityRuleEngine(self.config)
            self._finding_manager = SecurityFindingManager(self.config)
            self._recommendation_engine = SecurityRecommendationEngine(self.config)
            self._compliance_checker = ComplianceChecker(self.config)
            self._anomaly_detector = AnomalyDetector(self.config)
            
            # Initialize all components
            await asyncio.gather(
                self._pattern_manager.initialize(),
                self._rule_engine.initialize(),
                self._finding_manager.initialize(),
                self._recommendation_engine.initialize(),
                self._compliance_checker.initialize(),
                self._anomaly_detector.initialize()
            )
            
            # Initialize specific scanners
            if ScanType.CREDENTIAL_DETECTION.value in self.enabled_scans:
                self._scanners[ScanType.CREDENTIAL_DETECTION] = CredentialScanner(self.config)
            
            if ScanType.CONNECTION_SECURITY.value in self.enabled_scans:
                self._scanners[ScanType.CONNECTION_SECURITY] = ConnectionSecurityScanner(self.config)
            
            if ScanType.M_CODE_SECURITY.value in self.enabled_scans:
                self._scanners[ScanType.M_CODE_SECURITY] = MCodeSecurityScanner(self.config)
            
            if ScanType.DATA_PRIVACY.value in self.enabled_scans:
                self._scanners[ScanType.DATA_PRIVACY] = DataPrivacyScanner(self.config)
            
            # Initialize all scanners
            scanner_init_tasks = [scanner.initialize() for scanner in self._scanners.values()]
            if scanner_init_tasks:
                await asyncio.gather(*scanner_init_tasks)
            
            self._initialized = True
            self.logger.info(
                "Security scanner initialized successfully",
                enabled_scans=list(self.enabled_scans),
                scanners_loaded=len(self._scanners)
            )
            
        except Exception as e:
            self.logger.error("Security scanner initialization failed", error=str(e))
            raise SecurityScanError(f"Security scanner initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up scanner resources."""
        self.logger.info("Cleaning up security scanner")
        
        try:
            # Cleanup all scanners
            cleanup_tasks = []
            
            for scanner in self._scanners.values():
                cleanup_tasks.append(scanner.cleanup())
            
            # Cleanup core components
            if self._pattern_manager:
                cleanup_tasks.append(self._pattern_manager.cleanup())
            if self._rule_engine:
                cleanup_tasks.append(self._rule_engine.cleanup())
            if self._finding_manager:
                cleanup_tasks.append(self._finding_manager.cleanup())
            if self._recommendation_engine:
                cleanup_tasks.append(self._recommendation_engine.cleanup())
            if self._compliance_checker:
                cleanup_tasks.append(self._compliance_checker.cleanup())
            if self._anomaly_detector:
                cleanup_tasks.append(self._anomaly_detector.cleanup())
            
            if cleanup_tasks:
                await asyncio.gather(*cleanup_tasks, return_exceptions=True)
            
            self._initialized = False
            self.logger.info("Security scanner cleanup completed")
            
        except Exception as e:
            self.logger.error("Security scanner cleanup failed", error=str(e))
    
    async def scan_all(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        scan_options: Optional[Dict[str, Any]] = None
    ) -> SecurityReport:
        """
        Perform comprehensive security scan on connections and code.
        
        Args:
            connections: List of Power Query connections
            parsed_code: List of parsed M code AST objects
            scan_options: Optional scan configuration
            
        Returns:
            SecurityReport with findings and risk assessment
            
        Raises:
            SecurityScanError: If scanning fails
        """
        if not self._initialized:
            await self.initialize()
        
        if not self.scan_enabled:
            self.logger.info("Security scanning is disabled")
            return SecurityReport(findings=[], risk_score=0.0)
        
        scan_id = f"scan_{int(time.time())}"
        context = ScanContext(
            scan_id=scan_id,
            scan_type=ScanType.CREDENTIAL_DETECTION,  # Will be updated per scan
            connection_count=len(connections),
            code_count=len(parsed_code),
            metadata=scan_options or {}
        )
        
        self.logger.info(
            "Starting comprehensive security scan",
            scan_id=scan_id,
            connection_count=len(connections),
            code_count=len(parsed_code),
            enabled_scans=list(self.enabled_scans)
        )
        
        start_time = time.time()
        all_findings = []
        
        try:
            # Run all enabled scans concurrently
            scan_tasks = []
            
            for scan_type, scanner in self._scanners.items():
                if scan_type.value in self.enabled_scans:
                    scan_context = ScanContext(
                        scan_id=f"{scan_id}_{scan_type.value}",
                        scan_type=scan_type,
                        connection_count=len(connections),
                        code_count=len(parsed_code),
                        metadata=scan_options or {}
                    )
                    
                    if scan_type == ScanType.CREDENTIAL_DETECTION:
                        task = scanner.scan(scan_context, connections=connections, parsed_code=parsed_code)
                    elif scan_type == ScanType.CONNECTION_SECURITY:
                        task = scanner.scan(scan_context, connections=connections)
                    elif scan_type == ScanType.M_CODE_SECURITY:
                        task = scanner.scan(scan_context, parsed_code=parsed_code)
                    elif scan_type == ScanType.DATA_PRIVACY:
                        task = scanner.scan(scan_context, connections=connections, parsed_code=parsed_code)
                    else:
                        continue
                    
                    scan_tasks.append(task)
            
            # Execute scans with timeout and concurrency control
            if scan_tasks:
                semaphore = asyncio.Semaphore(self.max_concurrent_scans)
                
                async def run_scan_with_semaphore(task):
                    async with semaphore:
                        return await asyncio.wait_for(task, timeout=self.scan_timeout)
                
                scan_results = await asyncio.gather(
                    *[run_scan_with_semaphore(task) for task in scan_tasks],
                    return_exceptions=True
                )
                
                # Collect findings from all scans
                for result in scan_results:
                    if isinstance(result, Exception):
                        self.logger.error("Scan failed", error=str(result))
                        continue
                    
                    if isinstance(result, list):
                        all_findings.extend(result)
            
            # Apply rule engine for additional validation
            if self._rule_engine and all_findings:
                validated_findings = await self._rule_engine.validate_findings(all_findings)
                all_findings = validated_findings
            
            # Filter false positives
            if self._finding_manager:
                filtered_findings = await self._finding_manager.filter_false_positives(all_findings)
                self._metrics.false_positives_filtered = len(all_findings) - len(filtered_findings)
                all_findings = filtered_findings
            
            # Generate recommendations
            recommendations = []
            if self._recommendation_engine and all_findings:
                recommendations = await self._recommendation_engine.generate_recommendations(all_findings)
                self._metrics.recommendations_generated = len(recommendations)
            
            # Calculate risk score
            risk_score = await self._calculate_risk_score(all_findings)
            
            # Update metrics
            scan_duration = time.time() - start_time
            self._metrics.total_scans += 1
            self._metrics.scan_duration = scan_duration
            self._update_finding_metrics(all_findings)
            
            # Create security report
            report = SecurityReport(
                findings=all_findings,
                risk_score=risk_score,
                patterns_used=[pattern.pattern_id for pattern in self._pattern_manager.get_active_patterns()] if self._pattern_manager else []
            )
            
            # Add recommendations to report metadata
            if hasattr(report, 'recommendations'):
                report.recommendations = recommendations
            
            context.metadata.update({
                "scan_duration": scan_duration,
                "findings_count": len(all_findings),
                "risk_score": risk_score,
                "recommendations_count": len(recommendations)
            })
            
            self._scan_history.append(context)
            
            self.logger.info(
                "Security scan completed",
                scan_id=scan_id,
                finding_count=len(all_findings),
                risk_score=risk_score,
                scan_duration=scan_duration,
                recommendations_count=len(recommendations)
            )
            
            return report
            
        except Exception as e:
            self.logger.error("Security scan failed", scan_id=scan_id, error=str(e))
            raise SecurityScanError(f"Security scan failed: {e}")
    
    async def scan_connections(
        self,
        connections: List[PowerQueryConnection],
        scan_types: Optional[List[ScanType]] = None
    ) -> List[SecurityFinding]:
        """
        Scan Power Query connections for security issues.
        
        Args:
            connections: List of connections to scan
            scan_types: Optional list of specific scan types to run
            
        Returns:
            List of security findings
        """
        if not self._initialized:
            await self.initialize()
        
        scan_types = scan_types or [ScanType.CREDENTIAL_DETECTION, ScanType.CONNECTION_SECURITY]
        findings = []
        
        for scan_type in scan_types:
            if scan_type in self._scanners and scan_type.value in self.enabled_scans:
                scanner = self._scanners[scan_type]
                context = ScanContext(
                    scan_id=f"conn_scan_{int(time.time())}",
                    scan_type=scan_type,
                    connection_count=len(connections)
                )
                
                try:
                    scan_findings = await scanner.scan(context, connections=connections)
                    findings.extend(scan_findings)
                except Exception as e:
                    self.logger.error(
                        "Connection scan failed",
                        scan_type=scan_type.value,
                        error=str(e)
                    )
        
        return findings
    
    async def scan_m_code(
        self,
        parsed_code: List[MCodeAST],
        scan_types: Optional[List[ScanType]] = None
    ) -> List[SecurityFinding]:
        """
        Scan M code for security vulnerabilities.
        
        Args:
            parsed_code: List of parsed M code AST objects
            scan_types: Optional list of specific scan types to run
            
        Returns:
            List of security findings
        """
        if not self._initialized:
            await self.initialize()
        
        scan_types = scan_types or [ScanType.M_CODE_SECURITY, ScanType.DATA_PRIVACY]
        findings = []
        
        for scan_type in scan_types:
            if scan_type in self._scanners and scan_type.value in self.enabled_scans:
                scanner = self._scanners[scan_type]
                context = ScanContext(
                    scan_id=f"code_scan_{int(time.time())}",
                    scan_type=scan_type,
                    code_count=len(parsed_code)
                )
                
                try:
                    scan_findings = await scanner.scan(context, parsed_code=parsed_code)
                    findings.extend(scan_findings)
                except Exception as e:
                    self.logger.error(
                        "M code scan failed",
                        scan_type=scan_type.value,
                        error=str(e)
                    )
        
        return findings
    
    async def _calculate_risk_score(self, findings: List[SecurityFinding]) -> float:
        """
        Calculate overall risk score based on security findings.
        
        Args:
            findings: List of security findings
            
        Returns:
            Risk score between 0.0 and 10.0
        """
        if not findings:
            return 0.0
        
        # Severity weights
        severity_weights = {
            SecuritySeverity.LOW.value: 1.0,
            SecuritySeverity.MEDIUM.value: 3.0,
            SecuritySeverity.HIGH.value: 7.0,
            SecuritySeverity.CRITICAL.value: 10.0
        }
        
        # Category multipliers
        category_multipliers = {
            RiskCategory.CREDENTIALS.value: 1.5,
            RiskCategory.DATA_EXPOSURE.value: 1.4,
            RiskCategory.INJECTION.value: 1.3,
            RiskCategory.AUTHENTICATION.value: 1.2,
            RiskCategory.ENCRYPTION.value: 1.1,
        }
        
        total_score = 0.0
        max_possible_score = 0.0
        
        for finding in findings:
            # Base score from severity
            base_weight = severity_weights.get(finding.severity, 1.0)
            
            # Apply category multiplier
            category_multiplier = category_multipliers.get(finding.category, 1.0)
            
            # Apply confidence factor
            confidence_factor = finding.confidence
            
            # Calculate weighted score
            weighted_score = base_weight * category_multiplier * confidence_factor
            total_score += weighted_score
            
            # Maximum possible score for this finding
            max_possible_score += 10.0 * category_multiplier
        
        # Normalize to 0-10 scale
        if max_possible_score > 0:
            normalized_score = min(10.0, (total_score / max_possible_score) * 10.0)
        else:
            normalized_score = 0.0
        
        return round(normalized_score, 2)
    
    def _update_finding_metrics(self, findings: List[SecurityFinding]) -> None:
        """Update metrics based on findings."""
        # Reset counters
        self._metrics.findings_by_severity.clear()
        self._metrics.findings_by_category.clear()
        
        for finding in findings:
            # Count by severity
            severity = finding.severity
            self._metrics.findings_by_severity[severity] = (
                self._metrics.findings_by_severity.get(severity, 0) + 1
            )
            
            # Count by category
            category = finding.category
            self._metrics.findings_by_category[category] = (
                self._metrics.findings_by_category.get(category, 0) + 1
            )
    
    def get_scan_metrics(self) -> SecurityMetrics:
        """Get current security scanning metrics."""
        return self._metrics
    
    def get_scan_history(self) -> List[ScanContext]:
        """Get scan history."""
        return self._scan_history.copy()
    
    def get_scanner_status(self) -> Dict[str, Any]:
        """Get status of all scanners."""
        status = {
            "initialized": self._initialized,
            "scan_enabled": self.scan_enabled,
            "enabled_scans": list(self.enabled_scans),
            "scanners": {}
        }
        
        for scan_type, scanner in self._scanners.items():
            status["scanners"][scan_type.value] = scanner.get_scanner_info()
        
        return status
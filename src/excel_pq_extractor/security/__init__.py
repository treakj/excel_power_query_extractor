"""
Security scanning framework for Excel Power Query Extractor.

This package provides comprehensive security scanning capabilities including
credential detection, vulnerability analysis, compliance checking, and
security recommendations for Power Query connections and M code.
"""

from .scanner import SecurityScanner
from .patterns import SecurityPatternManager
from .credential_scanner import CredentialScanner
from .connection_scanner import ConnectionSecurityScanner
from .mcode_scanner import MCodeSecurityScanner
from .privacy_scanner import DataPrivacyScanner
from .rules import SecurityRuleEngine
from .findings import SecurityFindingManager
from .recommendations import SecurityRecommendationEngine
from .compliance import ComplianceChecker
from .anomaly_detector import AnomalyDetector
from .report_generator import SecurityReportGenerator, SecurityReportManager, ReportConfig

__all__ = [
    "SecurityScanner",
    "SecurityPatternManager",
    "CredentialScanner",
    "ConnectionSecurityScanner",
    "MCodeSecurityScanner",
    "DataPrivacyScanner",
    "SecurityRuleEngine",
    "SecurityFindingManager",
    "SecurityRecommendationEngine",
    "ComplianceChecker",
    "AnomalyDetector",
    "SecurityReportGenerator",
    "SecurityReportManager",
    "ReportConfig",
]
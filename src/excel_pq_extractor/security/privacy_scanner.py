"""
Data privacy and compliance scanner for Power Query connections and M code.

This module provides comprehensive privacy analysis including PII detection,
GDPR compliance checking, data classification, cross-border data transfer
detection, and privacy policy compliance validation.
"""

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple

import structlog

from ..core.exceptions import SecurityScanError
from ..core.models import PowerQueryConnection, MCodeAST, SecurityFinding, SecuritySeverity
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from .scanner import BaseSecurityScanner, ScanContext


logger = get_logger(__name__)


class PIIType(str, Enum):
    """Types of Personally Identifiable Information."""
    EMAIL = "email"
    PHONE = "phone"
    SSN = "ssn"
    CREDIT_CARD = "credit_card"
    PASSPORT = "passport"
    DRIVER_LICENSE = "driver_license"
    NATIONAL_ID = "national_id"
    BANK_ACCOUNT = "bank_account"
    IP_ADDRESS = "ip_address"
    NAME = "name"
    ADDRESS = "address"
    DATE_OF_BIRTH = "date_of_birth"
    BIOMETRIC = "biometric"


class DataClassification(str, Enum):
    """Data classification levels."""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    TOP_SECRET = "top_secret"


class ComplianceFramework(str, Enum):
    """Compliance frameworks."""
    GDPR = "gdpr"
    CCPA = "ccpa"
    HIPAA = "hipaa"
    SOX = "sox"
    PCI_DSS = "pci_dss"
    FERPA = "ferpa"
    COPPA = "coppa"


@dataclass
class PIIMatch:
    """Represents a detected PII element."""
    pii_type: PIIType
    value: str
    location: str
    confidence: float
    context: str
    masked_value: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PrivacyIssue:
    """Represents a privacy compliance issue."""
    issue_type: str
    severity: SecuritySeverity
    description: str
    recommendation: str
    compliance_frameworks: List[ComplianceFramework]
    data_classification: Optional[DataClassification] = None
    pii_types: List[PIIType] = field(default_factory=list)
    evidence: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class DataPrivacyScanner(BaseSecurityScanner):
    """
    Data privacy and compliance scanner.
    
    Analyzes connections and M code for:
    - PII (Personally Identifiable Information) detection
    - GDPR compliance indicators
    - Data classification and sensitivity analysis
    - Cross-border data transfer detection
    - Data retention policy compliance
    - Audit trail requirements
    - Privacy policy compliance
    - Data subject rights compliance
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """Initialize data privacy scanner."""
        super().__init__(config_manager)
        
        # Privacy configuration
        self.enable_pii_detection = config_manager.get("security.privacy.enable_pii_detection", True)
        self.enable_gdpr_checks = config_manager.get("security.privacy.enable_gdpr_checks", True)
        self.enable_data_classification = config_manager.get("security.privacy.enable_data_classification", True)
        self.enable_cross_border_checks = config_manager.get("security.privacy.enable_cross_border_checks", True)
        
        # Compliance frameworks to check
        self.enabled_frameworks = set(config_manager.get("security.privacy.enabled_frameworks", [
            ComplianceFramework.GDPR.value,
            ComplianceFramework.CCPA.value
        ]))
        
        # Geographic configuration
        self.home_country = config_manager.get("security.privacy.home_country", "US")
        self.allowed_countries = set(config_manager.get("security.privacy.allowed_countries", []))
        self.blocked_countries = set(config_manager.get("security.privacy.blocked_countries", []))
        
        # PII detection patterns
        self._pii_patterns = self._get_pii_patterns()
        self._data_classification_keywords = self._get_data_classification_keywords()
        self._compliance_indicators = self._get_compliance_indicators()
        self._country_domains = self._get_country_domains()
    
    async def initialize(self) -> None:
        """Initialize the data privacy scanner."""
        if self._initialized:
            return
        
        self.logger.info("Initializing data privacy scanner")
        
        try:
            self._initialized = True
            self.logger.info("Data privacy scanner initialized successfully")
            
        except Exception as e:
            self.logger.error("Data privacy scanner initialization failed", error=str(e))
            raise SecurityScanError(f"Data privacy scanner initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up scanner resources."""
        self._initialized = False
    
    async def scan(
        self,
        context: ScanContext,
        connections: Optional[List[PowerQueryConnection]] = None,
        parsed_code: Optional[List[MCodeAST]] = None,
        **kwargs
    ) -> List[SecurityFinding]:
        """
        Scan for privacy and compliance issues.
        
        Args:
            context: Scan context
            connections: Optional list of connections to scan
            parsed_code: Optional list of parsed M code
            
        Returns:
            List of security findings
        """
        if not self._initialized:
            await self.initialize()
        
        findings = []
        
        try:
            # Scan connections for privacy issues
            if connections:
                connection_findings = await self._scan_connections_privacy(connections, context)
                findings.extend(connection_findings)
            
            # Scan M code for privacy issues
            if parsed_code:
                code_findings = await self._scan_m_code_privacy(parsed_code, context)
                findings.extend(code_findings)
            
            # Perform cross-analysis for compliance
            if connections and parsed_code:
                compliance_findings = await self._analyze_compliance(connections, parsed_code, context)
                findings.extend(compliance_findings)
            
            self.logger.info(
                "Privacy scan completed",
                scan_id=context.scan_id,
                findings_count=len(findings)
            )
            
            return findings
            
        except Exception as e:
            self.logger.error("Privacy scan failed", scan_id=context.scan_id, error=str(e))
            raise SecurityScanError(f"Privacy scan failed: {e}")
    
    async def _scan_connections_privacy(
        self,
        connections: List[PowerQueryConnection],
        context: ScanContext
    ) -> List[SecurityFinding]:
        """Scan connections for privacy issues."""
        findings = []
        
        for connection in connections:
            try:
                # Extract connection text for analysis
                connection_text = self._extract_connection_text(connection)
                
                # Detect PII in connection data
                if self.enable_pii_detection:
                    pii_matches = await self._detect_pii(connection_text, f"Connection: {connection.name}")
                    
                    for pii_match in pii_matches:
                        finding = self._create_pii_finding(pii_match, connection.connection_id, "connection")
                        findings.append(finding)
                
                # Check for cross-border data transfers
                if self.enable_cross_border_checks:
                    cross_border_issues = await self._check_cross_border_transfers(connection)
                    
                    for issue in cross_border_issues:
                        finding = self._create_privacy_finding(issue, connection.connection_id, "connection")
                        findings.append(finding)
                
                # Check data classification
                if self.enable_data_classification:
                    classification_issues = await self._check_data_classification(connection)
                    
                    for issue in classification_issues:
                        finding = self._create_privacy_finding(issue, connection.connection_id, "connection")
                        findings.append(finding)
            
            except Exception as e:
                self.logger.error(
                    "Connection privacy scan failed",
                    connection_id=connection.connection_id,
                    error=str(e)
                )
        
        return findings
    
    async def _scan_m_code_privacy(
        self,
        parsed_code: List[MCodeAST],
        context: ScanContext
    ) -> List[SecurityFinding]:
        """Scan M code for privacy issues."""
        findings = []
        
        for ast in parsed_code:
            try:
                # Detect PII in M code
                if self.enable_pii_detection:
                    pii_matches = await self._detect_pii(ast.raw_code, f"M Code: {ast.connection_id}")
                    
                    for pii_match in pii_matches:
                        finding = self._create_pii_finding(pii_match, ast.connection_id, "m_code")
                        findings.append(finding)
                
                # Check for privacy-related function usage
                privacy_function_issues = await self._check_privacy_function_usage(ast)
                
                for issue in privacy_function_issues:
                    finding = self._create_privacy_finding(issue, ast.connection_id, "m_code")
                    findings.append(finding)
                
                # Check for data retention issues
                retention_issues = await self._check_data_retention_compliance(ast)
                
                for issue in retention_issues:
                    finding = self._create_privacy_finding(issue, ast.connection_id, "m_code")
                    findings.append(finding)
            
            except Exception as e:
                self.logger.error(
                    "M code privacy scan failed",
                    connection_id=ast.connection_id,
                    error=str(e)
                )
        
        return findings
    
    async def _analyze_compliance(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        context: ScanContext
    ) -> List[SecurityFinding]:
        """Analyze overall compliance across connections and code."""
        findings = []
        
        try:
            # GDPR compliance analysis
            if ComplianceFramework.GDPR.value in self.enabled_frameworks:
                gdpr_findings = await self._analyze_gdpr_compliance(connections, parsed_code)
                findings.extend(gdpr_findings)
            
            # CCPA compliance analysis
            if ComplianceFramework.CCPA.value in self.enabled_frameworks:
                ccpa_findings = await self._analyze_ccpa_compliance(connections, parsed_code)
                findings.extend(ccpa_findings)
            
            # HIPAA compliance analysis
            if ComplianceFramework.HIPAA.value in self.enabled_frameworks:
                hipaa_findings = await self._analyze_hipaa_compliance(connections, parsed_code)
                findings.extend(hipaa_findings)
            
            # PCI DSS compliance analysis
            if ComplianceFramework.PCI_DSS.value in self.enabled_frameworks:
                pci_findings = await self._analyze_pci_compliance(connections, parsed_code)
                findings.extend(pci_findings)
        
        except Exception as e:
            self.logger.error("Compliance analysis failed", error=str(e))
        
        return findings
    
    async def _detect_pii(self, text: str, location: str) -> List[PIIMatch]:
        """Detect PII in text using pattern matching."""
        matches = []
        
        for pii_type, pattern_info in self._pii_patterns.items():
            pattern = pattern_info["pattern"]
            confidence_base = pattern_info["confidence"]
            
            for match in re.finditer(pattern, text, re.IGNORECASE):
                matched_value = match.group(0)
                context = self._extract_context(text, match.start(), match.end())
                
                # Calculate confidence based on context
                confidence = self._calculate_pii_confidence(matched_value, context, confidence_base)
                
                if confidence >= 0.5:  # Minimum confidence threshold
                    pii_match = PIIMatch(
                        pii_type=PIIType(pii_type),
                        value=matched_value,
                        location=location,
                        confidence=confidence,
                        context=context,
                        masked_value=self._mask_pii_value(matched_value, PIIType(pii_type)),
                        metadata={
                            "pattern_matched": pattern,
                            "match_position": match.start()
                        }
                    )
                    matches.append(pii_match)
        
        return matches
    
    async def _check_cross_border_transfers(self, connection: PowerQueryConnection) -> List[PrivacyIssue]:
        """Check for cross-border data transfer issues."""
        issues = []
        
        # Extract domains/hosts from connection
        hosts = self._extract_hosts_from_connection(connection)
        
        for host in hosts:
            country = self._determine_host_country(host)
            
            if country and country != self.home_country:
                # Check if country is blocked
                if country in self.blocked_countries:
                    issues.append(PrivacyIssue(
                        issue_type="blocked_country_transfer",
                        severity=SecuritySeverity.HIGH,
                        description=f"Data transfer to blocked country: {country}",
                        recommendation="Avoid data transfers to blocked countries or implement appropriate safeguards",
                        compliance_frameworks=[ComplianceFramework.GDPR, ComplianceFramework.CCPA],
                        evidence=f"Host: {host}, Country: {country}",
                        metadata={"host": host, "country": country}
                    ))
                
                # Check if country is not in allowed list (if whitelist is configured)
                elif self.allowed_countries and country not in self.allowed_countries:
                    issues.append(PrivacyIssue(
                        issue_type="non_approved_country_transfer",
                        severity=SecuritySeverity.MEDIUM,
                        description=f"Data transfer to non-approved country: {country}",
                        recommendation="Ensure data transfer compliance and implement appropriate safeguards",
                        compliance_frameworks=[ComplianceFramework.GDPR],
                        evidence=f"Host: {host}, Country: {country}",
                        metadata={"host": host, "country": country}
                    ))
                
                # General cross-border transfer notification
                else:
                    issues.append(PrivacyIssue(
                        issue_type="cross_border_transfer",
                        severity=SecuritySeverity.LOW,
                        description=f"Cross-border data transfer detected to: {country}",
                        recommendation="Ensure compliance with data transfer regulations and implement appropriate safeguards",
                        compliance_frameworks=[ComplianceFramework.GDPR, ComplianceFramework.CCPA],
                        evidence=f"Host: {host}, Country: {country}",
                        metadata={"host": host, "country": country}
                    ))
        
        return issues
    
    async def _check_data_classification(self, connection: PowerQueryConnection) -> List[PrivacyIssue]:
        """Check data classification compliance."""
        issues = []
        
        # Analyze connection for data classification indicators
        connection_text = self._extract_connection_text(connection)
        
        for classification, keywords in self._data_classification_keywords.items():
            for keyword in keywords:
                if keyword.lower() in connection_text.lower():
                    # Found sensitive data classification
                    if classification in [DataClassification.CONFIDENTIAL, DataClassification.RESTRICTED]:
                        issues.append(PrivacyIssue(
                            issue_type="sensitive_data_classification",
                            severity=SecuritySeverity.MEDIUM,
                            description=f"Connection may handle {classification.value} data",
                            recommendation="Ensure appropriate security controls for sensitive data",
                            compliance_frameworks=[ComplianceFramework.GDPR, ComplianceFramework.HIPAA],
                            data_classification=classification,
                            evidence=f"Keyword: {keyword}",
                            metadata={"classification": classification.value, "keyword": keyword}
                        ))
        
        return issues
    
    async def _check_privacy_function_usage(self, ast: MCodeAST) -> List[PrivacyIssue]:
        """Check for privacy-related function usage issues."""
        issues = []
        
        # Check for functions that might expose PII
        privacy_risk_functions = {
            "Web.Contents": "May expose data to external services",
            "Json.Document": "May process PII in JSON format",
            "Xml.Document": "May process PII in XML format",
            "Text.Combine": "May combine PII fields",
            "Table.AddColumn": "May create columns with PII",
            "Table.TransformColumns": "May transform PII data"
        }
        
        for function_name in ast.functions_used:
            if function_name in privacy_risk_functions:
                issues.append(PrivacyIssue(
                    issue_type="privacy_risk_function",
                    severity=SecuritySeverity.LOW,
                    description=f"Function with privacy implications: {function_name}",
                    recommendation=f"Review usage: {privacy_risk_functions[function_name]}",
                    compliance_frameworks=[ComplianceFramework.GDPR, ComplianceFramework.CCPA],
                    evidence=f"Function: {function_name}",
                    metadata={"function": function_name}
                ))
        
        return issues
    
    async def _check_data_retention_compliance(self, ast: MCodeAST) -> List[PrivacyIssue]:
        """Check for data retention compliance issues."""
        issues = []
        
        # Look for patterns that might indicate long-term data storage
        retention_patterns = [
            (r'(?i)(archive|backup|store|save|persist)', "Data archival/storage detected"),
            (r'(?i)(history|historical|past|old)', "Historical data processing detected"),
            (r'(?i)(permanent|forever|indefinite)', "Permanent data storage detected")
        ]
        
        for pattern, description in retention_patterns:
            if re.search(pattern, ast.raw_code):
                issues.append(PrivacyIssue(
                    issue_type="data_retention_concern",
                    severity=SecuritySeverity.LOW,
                    description=description,
                    recommendation="Review data retention policies and ensure compliance with regulations",
                    compliance_frameworks=[ComplianceFramework.GDPR, ComplianceFramework.CCPA],
                    evidence=f"Pattern matched: {pattern}",
                    metadata={"pattern": pattern}
                ))
        
        return issues
    
    async def _analyze_gdpr_compliance(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> List[SecurityFinding]:
        """Analyze GDPR compliance."""
        findings = []
        
        # Check for GDPR-specific requirements
        gdpr_checks = [
            self._check_consent_mechanisms,
            self._check_data_subject_rights,
            self._check_data_minimization,
            self._check_purpose_limitation,
            self._check_data_protection_by_design
        ]
        
        for check_function in gdpr_checks:
            try:
                check_findings = await check_function(connections, parsed_code)
                findings.extend(check_findings)
            except Exception as e:
                self.logger.error(f"GDPR check failed: {check_function.__name__}", error=str(e))
        
        return findings
    
    async def _analyze_ccpa_compliance(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> List[SecurityFinding]:
        """Analyze CCPA compliance."""
        findings = []
        
        # CCPA-specific checks would go here
        # This is a simplified implementation
        
        return findings
    
    async def _analyze_hipaa_compliance(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> List[SecurityFinding]:
        """Analyze HIPAA compliance."""
        findings = []
        
        # Look for healthcare-related data indicators
        healthcare_indicators = ["patient", "medical", "health", "diagnosis", "treatment", "phi"]
        
        for connection in connections:
            connection_text = self._extract_connection_text(connection).lower()
            
            for indicator in healthcare_indicators:
                if indicator in connection_text:
                    issue = PrivacyIssue(
                        issue_type="hipaa_phi_detected",
                        severity=SecuritySeverity.HIGH,
                        description=f"Potential PHI (Protected Health Information) detected: {indicator}",
                        recommendation="Ensure HIPAA compliance for healthcare data processing",
                        compliance_frameworks=[ComplianceFramework.HIPAA],
                        evidence=f"Indicator: {indicator}",
                        metadata={"indicator": indicator}
                    )
                    
                    finding = self._create_privacy_finding(issue, connection.connection_id, "connection")
                    findings.append(finding)
        
        return findings
    
    async def _analyze_pci_compliance(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> List[SecurityFinding]:
        """Analyze PCI DSS compliance."""
        findings = []
        
        # Look for payment card data indicators
        payment_indicators = ["card", "credit", "debit", "payment", "cvv", "pan", "cardholder"]
        
        for connection in connections:
            connection_text = self._extract_connection_text(connection).lower()
            
            for indicator in payment_indicators:
                if indicator in connection_text:
                    issue = PrivacyIssue(
                        issue_type="pci_card_data_detected",
                        severity=SecuritySeverity.HIGH,
                        description=f"Potential payment card data detected: {indicator}",
                        recommendation="Ensure PCI DSS compliance for payment card data processing",
                        compliance_frameworks=[ComplianceFramework.PCI_DSS],
                        evidence=f"Indicator: {indicator}",
                        metadata={"indicator": indicator}
                    )
                    
                    finding = self._create_privacy_finding(issue, connection.connection_id, "connection")
                    findings.append(finding)
        
        return findings
    
    async def _check_consent_mechanisms(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> List[SecurityFinding]:
        """Check for consent mechanisms (GDPR requirement)."""
        findings = []
        
        # Look for consent-related indicators
        consent_indicators = ["consent", "agree", "accept", "opt-in", "permission"]
        
        has_consent_mechanism = False
        
        for ast in parsed_code:
            for indicator in consent_indicators:
                if indicator.lower() in ast.raw_code.lower():
                    has_consent_mechanism = True
                    break
        
        if not has_consent_mechanism:
            issue = PrivacyIssue(
                issue_type="missing_consent_mechanism",
                severity=SecuritySeverity.MEDIUM,
                description="No consent mechanism detected for data processing",
                recommendation="Implement proper consent mechanisms for GDPR compliance",
                compliance_frameworks=[ComplianceFramework.GDPR],
                evidence="No consent indicators found",
                metadata={"consent_required": True}
            )
            
            finding = self._create_privacy_finding(issue, "global", "compliance")
            findings.append(finding)
        
        return findings
    
    async def _check_data_subject_rights(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> List[SecurityFinding]:
        """Check for data subject rights implementation."""
        findings = []
        
        # Look for data subject rights indicators
        rights_indicators = ["delete", "remove", "export", "access", "rectify", "portability"]
        
        implemented_rights = set()
        
        for ast in parsed_code:
            for indicator in rights_indicators:
                if indicator.lower() in ast.raw_code.lower():
                    implemented_rights.add(indicator)
        
        required_rights = {"delete", "export", "access"}
        missing_rights = required_rights - implemented_rights
        
        if missing_rights:
            issue = PrivacyIssue(
                issue_type="missing_data_subject_rights",
                severity=SecuritySeverity.MEDIUM,
                description=f"Missing data subject rights implementation: {', '.join(missing_rights)}",
                recommendation="Implement data subject rights for GDPR compliance",
                compliance_frameworks=[ComplianceFramework.GDPR],
                evidence=f"Missing: {', '.join(missing_rights)}",
                metadata={"missing_rights": list(missing_rights)}
            )
            
            finding = self._create_privacy_finding(issue, "global", "compliance")
            findings.append(finding)
        
        return findings
    
    async def _check_data_minimization(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> List[SecurityFinding]:
        """Check for data minimization principles."""
        findings = []
        
        # This is a simplified check - in practice, this would be more sophisticated
        for ast in parsed_code:
            # Look for SELECT * patterns which might violate data minimization
            if re.search(r'(?i)select\s+\*', ast.raw_code):
                issue = PrivacyIssue(
                    issue_type="data_minimization_violation",
                    severity=SecuritySeverity.LOW,
                    description="Potential data minimization violation: selecting all columns",
                    recommendation="Select only necessary columns to comply with data minimization principle",
                    compliance_frameworks=[ComplianceFramework.GDPR],
                    evidence="SELECT * pattern detected",
                    metadata={"violation_type": "select_all"}
                )
                
                finding = self._create_privacy_finding(issue, ast.connection_id, "m_code")
                findings.append(finding)
        
        return findings
    
    async def _check_purpose_limitation(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> List[SecurityFinding]:
        """Check for purpose limitation compliance."""
        findings = []
        
        # Look for indicators of data being used for multiple purposes
        purpose_indicators = ["analytics", "marketing", "profiling", "advertising", "research"]
        
        detected_purposes = set()
        
        for connection in connections:
            connection_text = self._extract_connection_text(connection).lower()
            
            for purpose in purpose_indicators:
                if purpose in connection_text:
                    detected_purposes.add(purpose)
        
        if len(detected_purposes) > 1:
            issue = PrivacyIssue(
                issue_type="multiple_purposes_detected",
                severity=SecuritySeverity.LOW,
                description=f"Multiple data processing purposes detected: {', '.join(detected_purposes)}",
                recommendation="Ensure data is used only for specified purposes",
                compliance_frameworks=[ComplianceFramework.GDPR],
                evidence=f"Purposes: {', '.join(detected_purposes)}",
                metadata={"purposes": list(detected_purposes)}
            )
            
            finding = self._create_privacy_finding(issue, "global", "compliance")
            findings.append(finding)
        
        return findings
    
    async def _check_data_protection_by_design(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> List[SecurityFinding]:
        """Check for data protection by design principles."""
        findings = []
        
        # Look for privacy-enhancing technologies
        privacy_tech_indicators = ["encrypt", "hash", "anonymize", "pseudonymize", "mask"]
        
        has_privacy_tech = False
        
        for ast in parsed_code:
            for indicator in privacy_tech_indicators:
                if indicator.lower() in ast.raw_code.lower():
                    has_privacy_tech = True
                    break
        
        if not has_privacy_tech:
            issue = PrivacyIssue(
                issue_type="missing_privacy_by_design",
                severity=SecuritySeverity.LOW,
                description="No privacy-enhancing technologies detected",
                recommendation="Implement privacy-by-design principles with appropriate technical measures",
                compliance_frameworks=[ComplianceFramework.GDPR],
                evidence="No privacy technology indicators found",
                metadata={"privacy_by_design": False}
            )
            
            finding = self._create_privacy_finding(issue, "global", "compliance")
            findings.append(finding)
        
        return findings
    
    def _extract_connection_text(self, connection: PowerQueryConnection) -> str:
        """Extract searchable text from connection."""
        text_parts = []
        
        if connection.name:
            text_parts.append(connection.name)
        
        if connection.description:
            text_parts.append(connection.description)
        
        if connection.source_info:
            for key, value in connection.source_info.items():
                if isinstance(value, str):
                    text_parts.append(f"{key}={value}")
        
        if connection.m_code_raw:
            text_parts.append(connection.m_code_raw)
        
        return " ".join(text_parts)
    
    def _extract_hosts_from_connection(self, connection: PowerQueryConnection) -> List[str]:
        """Extract host/domain names from connection."""
        hosts = []
        
        connection_text = self._extract_connection_text(connection)
        
        # Extract URLs and domains
        url_pattern = r'https?://([^/\s"\']+)'
        domain_matches = re.findall(url_pattern, connection_text, re.IGNORECASE)
        
        for domain in domain_matches:
            # Remove port if present
            host = domain.split(':')[0]
            hosts.append(host.lower())
        
        return hosts
    
    def _determine_host_country(self, host: str) -> Optional[str]:
        """Determine country from host/domain."""
        # Simple country determination based on TLD
        for country, domains in self._country_domains.items():
            if any(domain in host for domain in domains):
                return country
        
        return None
    
    def _calculate_pii_confidence(self, value: str, context: str, base_confidence: float) -> float:
        """Calculate confidence score for PII detection."""
        confidence = base_confidence
        
        # Adjust based on context
        context_lower = context.lower()
        
        # Boost confidence for certain keywords in context
        confidence_boosters = [
            "personal", "private", "confidential", "sensitive",
            "customer", "user", "client", "patient", "employee"
        ]
        
        for booster in confidence_boosters:
            if booster in context_lower:
                confidence = min(1.0, confidence + 0.1)
        
        # Reduce confidence for test/example data
        confidence_reducers = [
            "example", "sample", "test", "demo", "placeholder"
        ]
        
        for reducer in confidence_reducers:
            if reducer in context_lower:
                confidence *= 0.5
        
        return confidence
    
    def _mask_pii_value(self, value: str, pii_type: PIIType) -> str:
        """Mask PII value for safe display."""
        if not value:
            return ""
        
        if pii_type == PIIType.EMAIL:
            # Mask email: j***@e*****.com
            parts = value.split('@')
            if len(parts) == 2:
                username = parts[0][:1] + '*' * (len(parts[0]) - 1)
                domain_parts = parts[1].split('.')
                if len(domain_parts) >= 2:
                    domain = domain_parts[0][:1] + '*' * (len(domain_parts[0]) - 1)
                    return f"{username}@{domain}.{domain_parts[-1]}"
            return value[:2] + '*' * (len(value) - 2)
        
        elif pii_type == PIIType.PHONE:
            # Mask phone: ***-***-1234
            if len(value) >= 4:
                return '*' * (len(value) - 4) + value[-4:]
            return '*' * len(value)
        
        elif pii_type == PIIType.SSN:
            # Mask SSN: ***-**-1234
            if '-' in value:
                parts = value.split('-')
                if len(parts) == 3:
                    return f"***-**-{parts[-1]}"
            return '*' * (len(value) - 4) + value[-4:] if len(value) >= 4 else '*' * len(value)
        
        elif pii_type == PIIType.CREDIT_CARD:
            # Mask credit card: ****-****-****-1234
            if len(value) >= 4:
                return '*' * (len(value) - 4) + value[-4:]
            return '*' * len(value)
        
        else:
            # Generic masking: show first and last character
            if len(value) <= 2:
                return '*' * len(value)
            elif len(value) <= 4:
                return value[0] + '*' * (len(value) - 2) + value[-1]
            else:
                return value[:2] + '*' * (len(value) - 4) + value[-2:]
    
    def _extract_context(self, text: str, start: int, end: int, context_length: int = 50) -> str:
        """Extract context around a match."""
        context_start = max(0, start - context_length)
        context_end = min(len(text), end + context_length)
        
        context = text[context_start:context_end]
        
        # Add ellipsis if context is truncated
        if context_start > 0:
            context = "..." + context
        if context_end < len(text):
            context = context + "..."
        
        return context
    
    def _create_pii_finding(
        self,
        pii_match: PIIMatch,
        connection_id: str,
        source_type: str
    ) -> SecurityFinding:
        """Create a SecurityFinding from a PIIMatch."""
        finding_id = f"pii_{connection_id}_{pii_match.pii_type.value}"
        
        description = f"PII detected ({pii_match.pii_type.value}): {pii_match.masked_value}"
        
        # Determine severity based on PII type
        severity_map = {
            PIIType.SSN: SecuritySeverity.CRITICAL,
            PIIType.CREDIT_CARD: SecuritySeverity.CRITICAL,
            PIIType.PASSPORT: SecuritySeverity.HIGH,
            PIIType.DRIVER_LICENSE: SecuritySeverity.HIGH,
            PIIType.BANK_ACCOUNT: SecuritySeverity.HIGH,
            PIIType.EMAIL: SecuritySeverity.MEDIUM,
            PIIType.PHONE: SecuritySeverity.MEDIUM,
            PIIType.NAME: SecuritySeverity.LOW,
            PIIType.ADDRESS: SecuritySeverity.MEDIUM,
            PIIType.DATE_OF_BIRTH: SecuritySeverity.MEDIUM,
            PIIType.IP_ADDRESS: SecuritySeverity.LOW,
            PIIType.NATIONAL_ID: SecuritySeverity.HIGH,
            PIIType.BIOMETRIC: SecuritySeverity.CRITICAL
        }
        
        severity = severity_map.get(pii_match.pii_type, SecuritySeverity.MEDIUM)
        
        recommendation = self._get_pii_recommendation(pii_match.pii_type)
        
        return SecurityFinding(
            finding_id=finding_id,
            severity=severity.value,
            category="data_privacy",
            description=description,
            location=pii_match.location,
            recommendation=recommendation,
            pattern_matched=pii_match.pii_type.value,
            confidence=pii_match.confidence
        )
    
    def _create_privacy_finding(
        self,
        privacy_issue: PrivacyIssue,
        connection_id: str,
        source_type: str
    ) -> SecurityFinding:
        """Create a SecurityFinding from a PrivacyIssue."""
        finding_id = f"privacy_{connection_id}_{privacy_issue.issue_type}"
        
        return SecurityFinding(
            finding_id=finding_id,
            severity=privacy_issue.severity.value,
            category="privacy_compliance",
            description=privacy_issue.description,
            location=f"{source_type}: {connection_id}",
            recommendation=privacy_issue.recommendation,
            pattern_matched=privacy_issue.issue_type,
            confidence=0.8
        )
    
    def _get_pii_recommendation(self, pii_type: PIIType) -> str:
        """Get specific recommendation for PII type."""
        recommendations = {
            PIIType.EMAIL: "Ensure email addresses are handled according to privacy policies and consent requirements",
            PIIType.PHONE: "Protect phone numbers and ensure compliance with telecommunications privacy laws",
            PIIType.SSN: "SSNs require special protection - encrypt, limit access, and ensure compliance with privacy laws",
            PIIType.CREDIT_CARD: "Credit card data must comply with PCI DSS requirements - encrypt and limit access",
            PIIType.PASSPORT: "Passport numbers are sensitive - ensure secure handling and compliance with identity protection laws",
            PIIType.DRIVER_LICENSE: "Driver license numbers require protection - limit access and ensure secure storage",
            PIIType.NATIONAL_ID: "National ID numbers are highly sensitive - implement strong protection measures",
            PIIType.BANK_ACCOUNT: "Bank account information requires encryption and strict access controls",
            PIIType.IP_ADDRESS: "IP addresses may be considered PII under GDPR - handle according to privacy policies",
            PIIType.NAME: "Personal names require privacy protection - ensure consent and lawful basis for processing",
            PIIType.ADDRESS: "Addresses are sensitive PII - protect and ensure compliance with privacy regulations",
            PIIType.DATE_OF_BIRTH: "Birth dates are sensitive - protect and limit access to authorized personnel only",
            PIIType.BIOMETRIC: "Biometric data is highly sensitive - implement strongest protection measures and encryption"
        }
        
        return recommendations.get(
            pii_type,
            "Ensure PII is handled according to privacy policies and regulatory requirements"
        )
    
    def _get_pii_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Get PII detection patterns."""
        return {
            PIIType.EMAIL.value: {
                "pattern": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
                "confidence": 0.9
            },
            PIIType.PHONE.value: {
                "pattern": r'(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}',
                "confidence": 0.8
            },
            PIIType.SSN.value: {
                "pattern": r'\b\d{3}-\d{2}-\d{4}\b',
                "confidence": 0.95
            },
            PIIType.CREDIT_CARD.value: {
                "pattern": r'\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|3[0-9]{13}|6(?:011|5[0-9]{2})[0-9]{12})\b',
                "confidence": 0.9
            },
            PIIType.IP_ADDRESS.value: {
                "pattern": r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',
                "confidence": 0.7
            },
            PIIType.PASSPORT.value: {
                "pattern": r'\b[A-Z]{1,2}[0-9]{6,9}\b',
                "confidence": 0.6
            },
            PIIType.DRIVER_LICENSE.value: {
                "pattern": r'\b[A-Z]{1,2}[0-9]{6,8}\b',
                "confidence": 0.5
            }
        }
    
    def _get_data_classification_keywords(self) -> Dict[DataClassification, List[str]]:
        """Get data classification keywords."""
        return {
            DataClassification.PUBLIC: [
                "public", "open", "general", "common"
            ],
            DataClassification.INTERNAL: [
                "internal", "company", "corporate", "business"
            ],
            DataClassification.CONFIDENTIAL: [
                "confidential", "private", "sensitive", "restricted",
                "personal", "customer", "client", "patient"
            ],
            DataClassification.RESTRICTED: [
                "restricted", "classified", "secret", "top-secret",
                "highly-sensitive", "critical"
            ]
        }
    
    def _get_compliance_indicators(self) -> Dict[ComplianceFramework, List[str]]:
        """Get compliance framework indicators."""
        return {
            ComplianceFramework.GDPR: [
                "gdpr", "consent", "data-subject", "right-to-be-forgotten",
                "data-protection", "privacy-by-design"
            ],
            ComplianceFramework.CCPA: [
                "ccpa", "california", "consumer-privacy", "do-not-sell"
            ],
            ComplianceFramework.HIPAA: [
                "hipaa", "phi", "protected-health", "medical", "healthcare"
            ],
            ComplianceFramework.PCI_DSS: [
                "pci", "payment-card", "cardholder", "credit-card"
            ],
            ComplianceFramework.SOX: [
                "sox", "sarbanes-oxley", "financial", "audit"
            ]
        }
    
    def _get_country_domains(self) -> Dict[str, List[str]]:
        """Get country domain mappings."""
        return {
            "US": [".com", ".org", ".net", ".edu", ".gov", ".mil", "amazonaws.com", "microsoft.com"],
            "UK": [".co.uk", ".org.uk", ".gov.uk"],
            "DE": [".de", "germany"],
            "FR": [".fr", "france"],
            "CA": [".ca", "canada"],
            "AU": [".au", "australia"],
            "JP": [".jp", "japan"],
            "CN": [".cn", "china", ".com.cn"],
            "RU": [".ru", "russia"],
            "IN": [".in", "india"],
            "BR": [".br", "brazil"],
            "EU": ["europa.eu", ".eu"]
        }
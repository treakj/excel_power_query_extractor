"""
Compliance checker for Power Query security scanning.

This module provides comprehensive compliance checking against various
regulatory frameworks including GDPR, CCPA, HIPAA, SOX, PCI DSS, and others.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple

import structlog

from ..core.exceptions import SecurityScanError
from ..core.models import PowerQueryConnection, MCodeAST, SecurityFinding, SecuritySeverity
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class ComplianceFramework(str, Enum):
    """Supported compliance frameworks."""
    GDPR = "gdpr"
    CCPA = "ccpa"
    HIPAA = "hipaa"
    SOX = "sox"
    PCI_DSS = "pci_dss"
    FERPA = "ferpa"
    COPPA = "coppa"
    ISO_27001 = "iso_27001"
    NIST = "nist"


class ComplianceStatus(str, Enum):
    """Compliance status levels."""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PARTIALLY_COMPLIANT = "partially_compliant"
    UNKNOWN = "unknown"
    NOT_APPLICABLE = "not_applicable"


@dataclass
class ComplianceRequirement:
    """Represents a compliance requirement."""
    requirement_id: str
    framework: ComplianceFramework
    title: str
    description: str
    category: str
    mandatory: bool = True
    evidence_required: List[str] = field(default_factory=list)
    validation_rules: List[str] = field(default_factory=list)
    remediation_guidance: str = ""


@dataclass
class ComplianceResult:
    """Result of compliance checking."""
    requirement: ComplianceRequirement
    status: ComplianceStatus
    evidence: List[str] = field(default_factory=list)
    gaps: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    risk_level: str = "medium"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ComplianceReport:
    """Comprehensive compliance report."""
    framework: ComplianceFramework
    overall_status: ComplianceStatus
    compliance_score: float  # 0.0 to 1.0
    results: List[ComplianceResult] = field(default_factory=list)
    summary: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)
    generated_at: datetime = field(default_factory=datetime.now)


class ComplianceChecker:
    """
    Compliance checker for regulatory framework validation.
    
    Provides compliance checking for:
    - GDPR (General Data Protection Regulation)
    - CCPA (California Consumer Privacy Act)
    - HIPAA (Health Insurance Portability and Accountability Act)
    - SOX (Sarbanes-Oxley Act)
    - PCI DSS (Payment Card Industry Data Security Standard)
    - FERPA (Family Educational Rights and Privacy Act)
    - COPPA (Children's Online Privacy Protection Act)
    - ISO 27001 (Information Security Management)
    - NIST (National Institute of Standards and Technology)
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize compliance checker.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.logger = get_logger(__name__)
        self._initialized = False
        
        # Compliance requirements
        self._requirements: Dict[ComplianceFramework, List[ComplianceRequirement]] = {}
        
        # Configuration
        self.enabled_frameworks = set(config_manager.get("security.compliance.enabled_frameworks", [
            ComplianceFramework.GDPR.value,
            ComplianceFramework.CCPA.value
        ]))
        
        # Compliance settings
        self.strict_mode = config_manager.get("security.compliance.strict_mode", False)
        self.include_recommendations = config_manager.get("security.compliance.include_recommendations", True)
        self.minimum_compliance_score = config_manager.get("security.compliance.minimum_score", 0.8)
    
    async def initialize(self) -> None:
        """Initialize the compliance checker."""
        if self._initialized:
            return
        
        self.logger.info("Initializing compliance checker")
        
        try:
            # Load compliance requirements for each framework
            for framework in ComplianceFramework:
                if framework.value in self.enabled_frameworks:
                    requirements = await self._load_framework_requirements(framework)
                    self._requirements[framework] = requirements
            
            self._initialized = True
            self.logger.info(
                "Compliance checker initialized",
                enabled_frameworks=list(self.enabled_frameworks),
                total_requirements=sum(len(reqs) for reqs in self._requirements.values())
            )
            
        except Exception as e:
            self.logger.error("Compliance checker initialization failed", error=str(e))
            raise SecurityScanError(f"Compliance checker initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up compliance checker resources."""
        self.logger.info("Cleaning up compliance checker")
        self._requirements.clear()
        self._initialized = False
    
    async def check_compliance(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        findings: List[SecurityFinding],
        framework: ComplianceFramework
    ) -> ComplianceReport:
        """
        Check compliance against a specific framework.
        
        Args:
            connections: List of Power Query connections
            parsed_code: List of parsed M code
            findings: List of security findings
            framework: Compliance framework to check against
            
        Returns:
            Compliance report
        """
        if not self._initialized:
            await self.initialize()
        
        if framework not in self._requirements:
            raise SecurityScanError(f"Framework {framework.value} not enabled or supported")
        
        self.logger.info("Starting compliance check", framework=framework.value)
        
        try:
            requirements = self._requirements[framework]
            results = []
            
            # Check each requirement
            for requirement in requirements:
                result = await self._check_requirement(
                    requirement, connections, parsed_code, findings
                )
                results.append(result)
            
            # Calculate overall compliance
            overall_status, compliance_score = self._calculate_overall_compliance(results)
            
            # Generate summary
            summary = self._generate_compliance_summary(results)
            
            # Generate recommendations
            recommendations = []
            if self.include_recommendations:
                recommendations = self._generate_compliance_recommendations(results)
            
            report = ComplianceReport(
                framework=framework,
                overall_status=overall_status,
                compliance_score=compliance_score,
                results=results,
                summary=summary,
                recommendations=recommendations
            )
            
            self.logger.info(
                "Compliance check completed",
                framework=framework.value,
                overall_status=overall_status.value,
                compliance_score=compliance_score
            )
            
            return report
            
        except Exception as e:
            self.logger.error("Compliance check failed", framework=framework.value, error=str(e))
            raise SecurityScanError(f"Compliance check failed: {e}")
    
    async def check_all_frameworks(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        findings: List[SecurityFinding]
    ) -> Dict[ComplianceFramework, ComplianceReport]:
        """
        Check compliance against all enabled frameworks.
        
        Args:
            connections: List of Power Query connections
            parsed_code: List of parsed M code
            findings: List of security findings
            
        Returns:
            Dictionary of compliance reports by framework
        """
        reports = {}
        
        for framework in self._requirements.keys():
            try:
                report = await self.check_compliance(connections, parsed_code, findings, framework)
                reports[framework] = report
            except Exception as e:
                self.logger.error(
                    "Framework compliance check failed",
                    framework=framework.value,
                    error=str(e)
                )
        
        return reports
    
    async def _check_requirement(
        self,
        requirement: ComplianceRequirement,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        findings: List[SecurityFinding]
    ) -> ComplianceResult:
        """Check a specific compliance requirement."""
        try:
            # Get the appropriate checker method
            checker_method = getattr(
                self,
                f"_check_{requirement.framework.value}_{requirement.requirement_id}",
                None
            )
            
            if checker_method:
                return await checker_method(requirement, connections, parsed_code, findings)
            else:
                # Generic requirement checking
                return await self._check_generic_requirement(
                    requirement, connections, parsed_code, findings
                )
                
        except Exception as e:
            self.logger.error(
                "Requirement check failed",
                requirement_id=requirement.requirement_id,
                error=str(e)
            )
            
            return ComplianceResult(
                requirement=requirement,
                status=ComplianceStatus.UNKNOWN,
                gaps=[f"Check failed: {str(e)}"],
                risk_level="high"
            )
    
    async def _check_generic_requirement(
        self,
        requirement: ComplianceRequirement,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        findings: List[SecurityFinding]
    ) -> ComplianceResult:
        """Generic requirement checking based on validation rules."""
        evidence = []
        gaps = []
        status = ComplianceStatus.COMPLIANT
        
        # Check validation rules
        for rule in requirement.validation_rules:
            rule_result = await self._evaluate_validation_rule(
                rule, connections, parsed_code, findings
            )
            
            if rule_result["passed"]:
                evidence.extend(rule_result["evidence"])
            else:
                gaps.extend(rule_result["gaps"])
                status = ComplianceStatus.NON_COMPLIANT
        
        # If no validation rules, check based on category
        if not requirement.validation_rules:
            category_result = await self._check_by_category(
                requirement.category, connections, parsed_code, findings
            )
            evidence = category_result["evidence"]
            gaps = category_result["gaps"]
            status = category_result["status"]
        
        return ComplianceResult(
            requirement=requirement,
            status=status,
            evidence=evidence,
            gaps=gaps,
            risk_level="high" if status == ComplianceStatus.NON_COMPLIANT else "low"
        )
    
    async def _evaluate_validation_rule(
        self,
        rule: str,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        findings: List[SecurityFinding]
    ) -> Dict[str, Any]:
        """Evaluate a validation rule."""
        # This is a simplified implementation
        # In practice, this would parse and evaluate complex rules
        
        if "no_hardcoded_credentials" in rule:
            credential_findings = [f for f in findings if f.category == "credentials"]
            return {
                "passed": len(credential_findings) == 0,
                "evidence": [] if credential_findings else ["No hardcoded credentials found"],
                "gaps": [f"Found {len(credential_findings)} credential issues"] if credential_findings else []
            }
        
        elif "encrypted_connections" in rule:
            # Check for unencrypted connections
            unencrypted_findings = [
                f for f in findings 
                if f.category == "connection_security" and "unencrypted" in f.description.lower()
            ]
            return {
                "passed": len(unencrypted_findings) == 0,
                "evidence": [] if unencrypted_findings else ["All connections use encryption"],
                "gaps": [f"Found {len(unencrypted_findings)} unencrypted connections"] if unencrypted_findings else []
            }
        
        elif "pii_protection" in rule:
            # Check for PII-related findings
            pii_findings = [f for f in findings if "privacy" in f.category or "pii" in f.description.lower()]
            return {
                "passed": len(pii_findings) == 0,
                "evidence": [] if pii_findings else ["No PII protection issues found"],
                "gaps": [f"Found {len(pii_findings)} PII protection issues"] if pii_findings else []
            }
        
        # Default: rule not implemented
        return {
            "passed": False,
            "evidence": [],
            "gaps": [f"Validation rule not implemented: {rule}"]
        }
    
    async def _check_by_category(
        self,
        category: str,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        findings: List[SecurityFinding]
    ) -> Dict[str, Any]:
        """Check compliance by category."""
        if category == "data_protection":
            # Check for data protection measures
            protection_evidence = []
            protection_gaps = []
            
            # Check for encryption
            encryption_findings = [
                f for f in findings 
                if "encryption" in f.description.lower() or "unencrypted" in f.description.lower()
            ]
            
            if not encryption_findings:
                protection_evidence.append("No encryption issues found")
            else:
                protection_gaps.append(f"Found {len(encryption_findings)} encryption issues")
            
            status = ComplianceStatus.COMPLIANT if not protection_gaps else ComplianceStatus.NON_COMPLIANT
            
            return {
                "evidence": protection_evidence,
                "gaps": protection_gaps,
                "status": status
            }
        
        elif category == "access_control":
            # Check for access control measures
            access_evidence = []
            access_gaps = []
            
            # Check for credential issues
            credential_findings = [f for f in findings if f.category == "credentials"]
            
            if not credential_findings:
                access_evidence.append("No credential security issues found")
            else:
                access_gaps.append(f"Found {len(credential_findings)} credential issues")
            
            status = ComplianceStatus.COMPLIANT if not access_gaps else ComplianceStatus.NON_COMPLIANT
            
            return {
                "evidence": access_evidence,
                "gaps": access_gaps,
                "status": status
            }
        
        # Default category handling
        return {
            "evidence": [],
            "gaps": [f"Category check not implemented: {category}"],
            "status": ComplianceStatus.UNKNOWN
        }
    
    def _calculate_overall_compliance(
        self,
        results: List[ComplianceResult]
    ) -> Tuple[ComplianceStatus, float]:
        """Calculate overall compliance status and score."""
        if not results:
            return ComplianceStatus.UNKNOWN, 0.0
        
        # Count statuses
        status_counts = {
            ComplianceStatus.COMPLIANT: 0,
            ComplianceStatus.NON_COMPLIANT: 0,
            ComplianceStatus.PARTIALLY_COMPLIANT: 0,
            ComplianceStatus.UNKNOWN: 0,
            ComplianceStatus.NOT_APPLICABLE: 0
        }
        
        mandatory_results = [r for r in results if r.requirement.mandatory]
        
        for result in results:
            status_counts[result.status] += 1
        
        # Calculate score (only considering mandatory requirements)
        if mandatory_results:
            compliant_mandatory = sum(
                1 for r in mandatory_results 
                if r.status == ComplianceStatus.COMPLIANT
            )
            score = compliant_mandatory / len(mandatory_results)
        else:
            score = 1.0 if status_counts[ComplianceStatus.COMPLIANT] == len(results) else 0.0
        
        # Determine overall status
        if status_counts[ComplianceStatus.NON_COMPLIANT] > 0:
            if self.strict_mode:
                overall_status = ComplianceStatus.NON_COMPLIANT
            else:
                overall_status = (
                    ComplianceStatus.PARTIALLY_COMPLIANT 
                    if status_counts[ComplianceStatus.COMPLIANT] > 0 
                    else ComplianceStatus.NON_COMPLIANT
                )
        elif status_counts[ComplianceStatus.PARTIALLY_COMPLIANT] > 0:
            overall_status = ComplianceStatus.PARTIALLY_COMPLIANT
        elif status_counts[ComplianceStatus.UNKNOWN] > 0:
            overall_status = ComplianceStatus.UNKNOWN
        else:
            overall_status = ComplianceStatus.COMPLIANT
        
        return overall_status, score
    
    def _generate_compliance_summary(self, results: List[ComplianceResult]) -> Dict[str, Any]:
        """Generate compliance summary statistics."""
        summary = {
            "total_requirements": len(results),
            "compliant": 0,
            "non_compliant": 0,
            "partially_compliant": 0,
            "unknown": 0,
            "not_applicable": 0,
            "mandatory_requirements": 0,
            "mandatory_compliant": 0,
            "categories": {}
        }
        
        category_stats = {}
        
        for result in results:
            # Count by status
            summary[result.status.value.replace("-", "_")] += 1
            
            # Count mandatory requirements
            if result.requirement.mandatory:
                summary["mandatory_requirements"] += 1
                if result.status == ComplianceStatus.COMPLIANT:
                    summary["mandatory_compliant"] += 1
            
            # Count by category
            category = result.requirement.category
            if category not in category_stats:
                category_stats[category] = {
                    "total": 0,
                    "compliant": 0,
                    "non_compliant": 0
                }
            
            category_stats[category]["total"] += 1
            if result.status == ComplianceStatus.COMPLIANT:
                category_stats[category]["compliant"] += 1
            elif result.status == ComplianceStatus.NON_COMPLIANT:
                category_stats[category]["non_compliant"] += 1
        
        summary["categories"] = category_stats
        
        return summary
    
    def _generate_compliance_recommendations(
        self,
        results: List[ComplianceResult]
    ) -> List[str]:
        """Generate compliance recommendations."""
        recommendations = []
        
        # Get non-compliant requirements
        non_compliant = [r for r in results if r.status == ComplianceStatus.NON_COMPLIANT]
        
        for result in non_compliant:
            if result.requirement.remediation_guidance:
                recommendations.append(
                    f"{result.requirement.title}: {result.requirement.remediation_guidance}"
                )
            else:
                recommendations.append(
                    f"Address gaps in {result.requirement.title}: {', '.join(result.gaps)}"
                )
        
        # Add general recommendations
        if non_compliant:
            recommendations.append(
                "Conduct regular compliance assessments to maintain compliance status"
            )
            recommendations.append(
                "Implement automated compliance monitoring and alerting"
            )
        
        return recommendations
    
    async def _load_framework_requirements(
        self,
        framework: ComplianceFramework
    ) -> List[ComplianceRequirement]:
        """Load requirements for a specific framework."""
        if framework == ComplianceFramework.GDPR:
            return self._get_gdpr_requirements()
        elif framework == ComplianceFramework.CCPA:
            return self._get_ccpa_requirements()
        elif framework == ComplianceFramework.HIPAA:
            return self._get_hipaa_requirements()
        elif framework == ComplianceFramework.PCI_DSS:
            return self._get_pci_dss_requirements()
        elif framework == ComplianceFramework.SOX:
            return self._get_sox_requirements()
        else:
            return []
    
    def _get_gdpr_requirements(self) -> List[ComplianceRequirement]:
        """Get GDPR compliance requirements."""
        return [
            ComplianceRequirement(
                requirement_id="data_protection_by_design",
                framework=ComplianceFramework.GDPR,
                title="Data Protection by Design and by Default",
                description="Implement appropriate technical and organizational measures",
                category="data_protection",
                validation_rules=["encrypted_connections", "pii_protection"],
                remediation_guidance="Implement encryption and privacy controls"
            ),
            ComplianceRequirement(
                requirement_id="consent_management",
                framework=ComplianceFramework.GDPR,
                title="Lawful Basis and Consent",
                description="Ensure lawful basis for processing personal data",
                category="consent",
                validation_rules=["consent_mechanisms"],
                remediation_guidance="Implement consent management system"
            ),
            ComplianceRequirement(
                requirement_id="data_subject_rights",
                framework=ComplianceFramework.GDPR,
                title="Data Subject Rights",
                description="Enable data subject rights (access, rectification, erasure, etc.)",
                category="rights",
                validation_rules=["data_subject_rights_implementation"],
                remediation_guidance="Implement data subject rights procedures"
            ),
            ComplianceRequirement(
                requirement_id="data_minimization",
                framework=ComplianceFramework.GDPR,
                title="Data Minimization",
                description="Process only necessary personal data",
                category="data_protection",
                validation_rules=["data_minimization_practices"],
                remediation_guidance="Review and minimize data collection"
            )
        ]
    
    def _get_ccpa_requirements(self) -> List[ComplianceRequirement]:
        """Get CCPA compliance requirements."""
        return [
            ComplianceRequirement(
                requirement_id="consumer_rights",
                framework=ComplianceFramework.CCPA,
                title="Consumer Rights",
                description="Provide consumer rights (know, delete, opt-out)",
                category="consumer_rights",
                validation_rules=["consumer_rights_implementation"],
                remediation_guidance="Implement consumer rights procedures"
            ),
            ComplianceRequirement(
                requirement_id="data_transparency",
                framework=ComplianceFramework.CCPA,
                title="Data Collection Transparency",
                description="Provide transparency about data collection and use",
                category="transparency",
                validation_rules=["data_collection_transparency"],
                remediation_guidance="Implement privacy notices and data transparency"
            )
        ]
    
    def _get_hipaa_requirements(self) -> List[ComplianceRequirement]:
        """Get HIPAA compliance requirements."""
        return [
            ComplianceRequirement(
                requirement_id="phi_protection",
                framework=ComplianceFramework.HIPAA,
                title="Protected Health Information Security",
                description="Implement safeguards for PHI",
                category="data_protection",
                validation_rules=["phi_encryption", "access_controls"],
                remediation_guidance="Implement PHI encryption and access controls"
            ),
            ComplianceRequirement(
                requirement_id="audit_controls",
                framework=ComplianceFramework.HIPAA,
                title="Audit Controls",
                description="Implement audit controls and logging",
                category="audit",
                validation_rules=["audit_logging"],
                remediation_guidance="Implement comprehensive audit logging"
            )
        ]
    
    def _get_pci_dss_requirements(self) -> List[ComplianceRequirement]:
        """Get PCI DSS compliance requirements."""
        return [
            ComplianceRequirement(
                requirement_id="cardholder_data_protection",
                framework=ComplianceFramework.PCI_DSS,
                title="Protect Cardholder Data",
                description="Protect stored cardholder data",
                category="data_protection",
                validation_rules=["cardholder_data_encryption"],
                remediation_guidance="Implement cardholder data encryption"
            ),
            ComplianceRequirement(
                requirement_id="secure_transmission",
                framework=ComplianceFramework.PCI_DSS,
                title="Encrypt Transmission of Cardholder Data",
                description="Encrypt cardholder data across open, public networks",
                category="transmission_security",
                validation_rules=["encrypted_connections"],
                remediation_guidance="Use strong encryption for data transmission"
            )
        ]
    
    def _get_sox_requirements(self) -> List[ComplianceRequirement]:
        """Get SOX compliance requirements."""
        return [
            ComplianceRequirement(
                requirement_id="financial_data_integrity",
                framework=ComplianceFramework.SOX,
                title="Financial Data Integrity",
                description="Ensure integrity of financial data",
                category="data_integrity",
                validation_rules=["data_integrity_controls"],
                remediation_guidance="Implement data integrity controls and validation"
            ),
            ComplianceRequirement(
                requirement_id="access_controls",
                framework=ComplianceFramework.SOX,
                title="Access Controls",
                description="Implement proper access controls for financial systems",
                category="access_control",
                validation_rules=["financial_access_controls"],
                remediation_guidance="Implement role-based access controls"
            )
        ]
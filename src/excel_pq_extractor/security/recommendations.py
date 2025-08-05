"""
Security recommendation engine for Power Query security scanning.

This module provides intelligent security recommendations based on findings,
best practices, compliance requirements, and contextual analysis to help
users remediate security issues effectively.
"""

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple

import structlog

from ..core.exceptions import SecurityScanError
from ..core.models import SecurityFinding, SecuritySeverity
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class RecommendationType(str, Enum):
    """Types of security recommendations."""
    IMMEDIATE_ACTION = "immediate_action"
    BEST_PRACTICE = "best_practice"
    COMPLIANCE = "compliance"
    PREVENTIVE = "preventive"
    CONFIGURATION = "configuration"
    TRAINING = "training"


class RecommendationPriority(str, Enum):
    """Priority levels for recommendations."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class SecurityRecommendation:
    """Represents a security recommendation."""
    recommendation_id: str
    title: str
    description: str
    recommendation_type: RecommendationType
    priority: RecommendationPriority
    effort_level: str  # "low", "medium", "high"
    implementation_time: str  # "minutes", "hours", "days", "weeks"
    steps: List[str] = field(default_factory=list)
    resources: List[str] = field(default_factory=list)
    compliance_frameworks: List[str] = field(default_factory=list)
    related_findings: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RecommendationContext:
    """Context for generating recommendations."""
    findings: List[SecurityFinding]
    environment: str = "production"
    compliance_requirements: List[str] = field(default_factory=list)
    business_context: Dict[str, Any] = field(default_factory=dict)
    technical_constraints: Dict[str, Any] = field(default_factory=dict)


class SecurityRecommendationEngine:
    """
    Security recommendation engine for generating actionable security guidance.
    
    Provides:
    - Context-aware security recommendations
    - Best practice guidance
    - Compliance-specific recommendations
    - Prioritized remediation plans
    - Implementation guidance
    - Resource recommendations
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize security recommendation engine.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.logger = get_logger(__name__)
        self._initialized = False
        
        # Recommendation templates
        self._recommendation_templates = {}
        self._best_practices = {}
        self._compliance_mappings = {}
        
        # Configuration
        self.enable_contextual_recommendations = config_manager.get("security.recommendations.enable_contextual", True)
        self.enable_compliance_recommendations = config_manager.get("security.recommendations.enable_compliance", True)
        self.enable_best_practice_recommendations = config_manager.get("security.recommendations.enable_best_practices", True)
        
        # Recommendation settings
        self.max_recommendations_per_finding = config_manager.get("security.recommendations.max_per_finding", 3)
        self.include_preventive_recommendations = config_manager.get("security.recommendations.include_preventive", True)
    
    async def initialize(self) -> None:
        """Initialize the security recommendation engine."""
        if self._initialized:
            return
        
        self.logger.info("Initializing security recommendation engine")
        
        try:
            # Load recommendation templates
            await self._load_recommendation_templates()
            
            # Load best practices
            await self._load_best_practices()
            
            # Load compliance mappings
            await self._load_compliance_mappings()
            
            self._initialized = True
            self.logger.info("Security recommendation engine initialized successfully")
            
        except Exception as e:
            self.logger.error("Recommendation engine initialization failed", error=str(e))
            raise SecurityScanError(f"Recommendation engine initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up recommendation engine resources."""
        self.logger.info("Cleaning up security recommendation engine")
        self._recommendation_templates.clear()
        self._best_practices.clear()
        self._compliance_mappings.clear()
        self._initialized = False
    
    async def generate_recommendations(
        self,
        findings: List[SecurityFinding],
        context: Optional[RecommendationContext] = None
    ) -> List[SecurityRecommendation]:
        """
        Generate security recommendations based on findings.
        
        Args:
            findings: List of security findings
            context: Optional recommendation context
            
        Returns:
            List of security recommendations
        """
        if not self._initialized:
            await self.initialize()
        
        if not findings:
            return []
        
        if context is None:
            context = RecommendationContext(findings=findings)
        
        recommendations = []
        
        try:
            # Generate finding-specific recommendations
            for finding in findings:
                finding_recommendations = await self._generate_finding_recommendations(finding, context)
                recommendations.extend(finding_recommendations)
            
            # Generate contextual recommendations
            if self.enable_contextual_recommendations:
                contextual_recommendations = await self._generate_contextual_recommendations(findings, context)
                recommendations.extend(contextual_recommendations)
            
            # Generate compliance recommendations
            if self.enable_compliance_recommendations and context.compliance_requirements:
                compliance_recommendations = await self._generate_compliance_recommendations(findings, context)
                recommendations.extend(compliance_recommendations)
            
            # Generate best practice recommendations
            if self.enable_best_practice_recommendations:
                best_practice_recommendations = await self._generate_best_practice_recommendations(findings, context)
                recommendations.extend(best_practice_recommendations)
            
            # Generate preventive recommendations
            if self.include_preventive_recommendations:
                preventive_recommendations = await self._generate_preventive_recommendations(findings, context)
                recommendations.extend(preventive_recommendations)
            
            # Deduplicate and prioritize recommendations
            recommendations = await self._deduplicate_recommendations(recommendations)
            recommendations = await self._prioritize_recommendations(recommendations, context)
            
            self.logger.info(
                "Recommendations generated",
                findings_count=len(findings),
                recommendations_count=len(recommendations)
            )
            
            return recommendations
            
        except Exception as e:
            self.logger.error("Recommendation generation failed", error=str(e))
            raise SecurityScanError(f"Recommendation generation failed: {e}")
    
    async def _generate_finding_recommendations(
        self,
        finding: SecurityFinding,
        context: RecommendationContext
    ) -> List[SecurityRecommendation]:
        """Generate recommendations specific to a finding."""
        recommendations = []
        
        # Get template based on finding category and pattern
        template_key = f"{finding.category}_{finding.pattern_matched or 'generic'}"
        template = self._recommendation_templates.get(template_key)
        
        if not template:
            # Fall back to category-based template
            template = self._recommendation_templates.get(finding.category)
        
        if not template:
            # Use generic template
            template = self._recommendation_templates.get("generic")
        
        if template:
            recommendation = await self._create_recommendation_from_template(
                template, finding, context
            )
            if recommendation:
                recommendations.append(recommendation)
        
        # Add severity-specific recommendations
        severity_recommendations = await self._get_severity_specific_recommendations(finding, context)
        recommendations.extend(severity_recommendations)
        
        return recommendations[:self.max_recommendations_per_finding]
    
    async def _generate_contextual_recommendations(
        self,
        findings: List[SecurityFinding],
        context: RecommendationContext
    ) -> List[SecurityRecommendation]:
        """Generate contextual recommendations based on finding patterns."""
        recommendations = []
        
        # Analyze finding patterns
        finding_patterns = self._analyze_finding_patterns(findings)
        
        # Multiple credential findings
        if finding_patterns.get("credential_count", 0) > 1:
            recommendations.append(SecurityRecommendation(
                recommendation_id="contextual_credential_management",
                title="Implement Centralized Credential Management",
                description="Multiple credential-related findings suggest the need for centralized credential management",
                recommendation_type=RecommendationType.BEST_PRACTICE,
                priority=RecommendationPriority.HIGH,
                effort_level="medium",
                implementation_time="days",
                steps=[
                    "Evaluate credential management solutions (Azure Key Vault, AWS Secrets Manager, etc.)",
                    "Implement centralized credential storage",
                    "Update Power Query connections to use secure credential references",
                    "Remove hardcoded credentials from existing connections",
                    "Implement credential rotation policies"
                ],
                resources=[
                    "Azure Key Vault documentation",
                    "AWS Secrets Manager guide",
                    "Power Query credential management best practices"
                ],
                related_findings=[f.finding_id for f in findings if f.category == "credentials"],
                tags=["credentials", "centralized-management", "security-architecture"]
            ))
        
        # Multiple connection security issues
        if finding_patterns.get("connection_security_count", 0) > 1:
            recommendations.append(SecurityRecommendation(
                recommendation_id="contextual_connection_security_policy",
                title="Establish Connection Security Policy",
                description="Multiple connection security findings indicate need for standardized security policies",
                recommendation_type=RecommendationType.CONFIGURATION,
                priority=RecommendationPriority.MEDIUM,
                effort_level="medium",
                implementation_time="days",
                steps=[
                    "Define connection security standards",
                    "Create approved connection templates",
                    "Implement connection validation rules",
                    "Train users on secure connection practices",
                    "Regular security audits of connections"
                ],
                resources=[
                    "Connection security policy template",
                    "Power Query security best practices",
                    "Network security guidelines"
                ],
                related_findings=[f.finding_id for f in findings if f.category == "connection_security"],
                tags=["connection-security", "policy", "standardization"]
            ))
        
        # Privacy-related findings
        if finding_patterns.get("privacy_count", 0) > 0:
            recommendations.append(SecurityRecommendation(
                recommendation_id="contextual_privacy_compliance",
                title="Implement Privacy-by-Design Principles",
                description="Privacy-related findings suggest need for comprehensive privacy controls",
                recommendation_type=RecommendationType.COMPLIANCE,
                priority=RecommendationPriority.HIGH,
                effort_level="high",
                implementation_time="weeks",
                steps=[
                    "Conduct privacy impact assessment",
                    "Implement data minimization practices",
                    "Add consent management mechanisms",
                    "Implement data subject rights procedures",
                    "Regular privacy compliance audits"
                ],
                resources=[
                    "GDPR compliance guide",
                    "Privacy-by-design framework",
                    "Data protection impact assessment template"
                ],
                compliance_frameworks=["GDPR", "CCPA"],
                related_findings=[f.finding_id for f in findings if "privacy" in f.category],
                tags=["privacy", "compliance", "gdpr", "data-protection"]
            ))
        
        return recommendations
    
    async def _generate_compliance_recommendations(
        self,
        findings: List[SecurityFinding],
        context: RecommendationContext
    ) -> List[SecurityRecommendation]:
        """Generate compliance-specific recommendations."""
        recommendations = []
        
        for framework in context.compliance_requirements:
            framework_recommendations = self._compliance_mappings.get(framework, {})
            
            for finding in findings:
                if finding.category in framework_recommendations:
                    compliance_rec = framework_recommendations[finding.category]
                    
                    recommendation = SecurityRecommendation(
                        recommendation_id=f"compliance_{framework}_{finding.category}",
                        title=compliance_rec["title"],
                        description=compliance_rec["description"],
                        recommendation_type=RecommendationType.COMPLIANCE,
                        priority=RecommendationPriority(compliance_rec["priority"]),
                        effort_level=compliance_rec["effort_level"],
                        implementation_time=compliance_rec["implementation_time"],
                        steps=compliance_rec["steps"],
                        resources=compliance_rec["resources"],
                        compliance_frameworks=[framework],
                        related_findings=[finding.finding_id],
                        tags=["compliance", framework.lower()]
                    )
                    
                    recommendations.append(recommendation)
        
        return recommendations
    
    async def _generate_best_practice_recommendations(
        self,
        findings: List[SecurityFinding],
        context: RecommendationContext
    ) -> List[SecurityRecommendation]:
        """Generate best practice recommendations."""
        recommendations = []
        
        # Get unique categories from findings
        categories = set(finding.category for finding in findings)
        
        for category in categories:
            if category in self._best_practices:
                best_practice = self._best_practices[category]
                
                recommendation = SecurityRecommendation(
                    recommendation_id=f"best_practice_{category}",
                    title=best_practice["title"],
                    description=best_practice["description"],
                    recommendation_type=RecommendationType.BEST_PRACTICE,
                    priority=RecommendationPriority(best_practice["priority"]),
                    effort_level=best_practice["effort_level"],
                    implementation_time=best_practice["implementation_time"],
                    steps=best_practice["steps"],
                    resources=best_practice["resources"],
                    related_findings=[f.finding_id for f in findings if f.category == category],
                    tags=["best-practice", category]
                )
                
                recommendations.append(recommendation)
        
        return recommendations
    
    async def _generate_preventive_recommendations(
        self,
        findings: List[SecurityFinding],
        context: RecommendationContext
    ) -> List[SecurityRecommendation]:
        """Generate preventive recommendations to avoid future issues."""
        recommendations = []
        
        # Security training recommendation
        if any(f.category in ["credentials", "connection_security"] for f in findings):
            recommendations.append(SecurityRecommendation(
                recommendation_id="preventive_security_training",
                title="Implement Security Awareness Training",
                description="Provide security training to prevent future security issues",
                recommendation_type=RecommendationType.TRAINING,
                priority=RecommendationPriority.MEDIUM,
                effort_level="medium",
                implementation_time="weeks",
                steps=[
                    "Develop security training curriculum",
                    "Include Power Query security best practices",
                    "Conduct regular training sessions",
                    "Implement security awareness campaigns",
                    "Track training completion and effectiveness"
                ],
                resources=[
                    "Security awareness training materials",
                    "Power Query security guidelines",
                    "Security training platforms"
                ],
                tags=["training", "prevention", "awareness"]
            ))
        
        # Automated security scanning
        recommendations.append(SecurityRecommendation(
            recommendation_id="preventive_automated_scanning",
            title="Implement Automated Security Scanning",
            description="Set up automated security scanning to catch issues early",
            recommendation_type=RecommendationType.PREVENTIVE,
            priority=RecommendationPriority.HIGH,
            effort_level="medium",
            implementation_time="days",
            steps=[
                "Configure automated security scanning",
                "Set up regular scan schedules",
                "Implement alerting for security findings",
                "Create remediation workflows",
                "Monitor scan results and trends"
            ],
            resources=[
                "Security scanning tools",
                "CI/CD integration guides",
                "Security monitoring platforms"
            ],
            tags=["automation", "prevention", "monitoring"]
        ))
        
        return recommendations
    
    async def _create_recommendation_from_template(
        self,
        template: Dict[str, Any],
        finding: SecurityFinding,
        context: RecommendationContext
    ) -> Optional[SecurityRecommendation]:
        """Create a recommendation from a template."""
        try:
            # Customize template based on finding
            customized_template = self._customize_template(template, finding, context)
            
            recommendation = SecurityRecommendation(
                recommendation_id=f"template_{finding.category}_{finding.finding_id}",
                title=customized_template["title"],
                description=customized_template["description"],
                recommendation_type=RecommendationType(customized_template["type"]),
                priority=RecommendationPriority(customized_template["priority"]),
                effort_level=customized_template["effort_level"],
                implementation_time=customized_template["implementation_time"],
                steps=customized_template["steps"],
                resources=customized_template["resources"],
                related_findings=[finding.finding_id],
                tags=customized_template.get("tags", [])
            )
            
            return recommendation
            
        except Exception as e:
            self.logger.error(
                "Failed to create recommendation from template",
                template_key=template.get("key", "unknown"),
                error=str(e)
            )
            return None
    
    def _customize_template(
        self,
        template: Dict[str, Any],
        finding: SecurityFinding,
        context: RecommendationContext
    ) -> Dict[str, Any]:
        """Customize a recommendation template based on finding context."""
        customized = template.copy()
        
        # Replace placeholders in title and description
        replacements = {
            "{finding_category}": finding.category,
            "{finding_severity}": finding.severity,
            "{finding_location}": finding.location,
            "{environment}": context.environment
        }
        
        for key in ["title", "description"]:
            if key in customized:
                for placeholder, value in replacements.items():
                    customized[key] = customized[key].replace(placeholder, value)
        
        # Adjust priority based on finding severity
        if finding.severity == SecuritySeverity.CRITICAL.value:
            customized["priority"] = RecommendationPriority.CRITICAL.value
        elif finding.severity == SecuritySeverity.HIGH.value:
            customized["priority"] = RecommendationPriority.HIGH.value
        
        return customized
    
    async def _get_severity_specific_recommendations(
        self,
        finding: SecurityFinding,
        context: RecommendationContext
    ) -> List[SecurityRecommendation]:
        """Get recommendations specific to finding severity."""
        recommendations = []
        
        if finding.severity == SecuritySeverity.CRITICAL.value:
            recommendations.append(SecurityRecommendation(
                recommendation_id=f"critical_immediate_{finding.finding_id}",
                title="Immediate Action Required",
                description=f"Critical security finding requires immediate attention: {finding.description}",
                recommendation_type=RecommendationType.IMMEDIATE_ACTION,
                priority=RecommendationPriority.CRITICAL,
                effort_level="low",
                implementation_time="minutes",
                steps=[
                    "Review the finding immediately",
                    "Assess potential impact",
                    "Implement temporary mitigation if needed",
                    "Plan permanent remediation",
                    "Document actions taken"
                ],
                related_findings=[finding.finding_id],
                tags=["critical", "immediate", "urgent"]
            ))
        
        return recommendations
    
    def _analyze_finding_patterns(self, findings: List[SecurityFinding]) -> Dict[str, int]:
        """Analyze patterns in findings for contextual recommendations."""
        patterns = {
            "credential_count": 0,
            "connection_security_count": 0,
            "privacy_count": 0,
            "m_code_security_count": 0
        }
        
        for finding in findings:
            if finding.category == "credentials":
                patterns["credential_count"] += 1
            elif finding.category == "connection_security":
                patterns["connection_security_count"] += 1
            elif "privacy" in finding.category:
                patterns["privacy_count"] += 1
            elif finding.category == "m_code_security":
                patterns["m_code_security_count"] += 1
        
        return patterns
    
    async def _deduplicate_recommendations(
        self,
        recommendations: List[SecurityRecommendation]
    ) -> List[SecurityRecommendation]:
        """Remove duplicate recommendations."""
        seen_ids = set()
        unique_recommendations = []
        
        for recommendation in recommendations:
            if recommendation.recommendation_id not in seen_ids:
                seen_ids.add(recommendation.recommendation_id)
                unique_recommendations.append(recommendation)
        
        return unique_recommendations
    
    async def _prioritize_recommendations(
        self,
        recommendations: List[SecurityRecommendation],
        context: RecommendationContext
    ) -> List[SecurityRecommendation]:
        """Prioritize recommendations based on context."""
        # Sort by priority and then by effort level
        priority_order = {
            RecommendationPriority.CRITICAL: 0,
            RecommendationPriority.HIGH: 1,
            RecommendationPriority.MEDIUM: 2,
            RecommendationPriority.LOW: 3
        }
        
        effort_order = {
            "low": 0,
            "medium": 1,
            "high": 2
        }
        
        recommendations.sort(
            key=lambda r: (
                priority_order.get(r.priority, 3),
                effort_order.get(r.effort_level, 2)
            )
        )
        
        return recommendations
    
    async def _load_recommendation_templates(self) -> None:
        """Load recommendation templates."""
        self._recommendation_templates = {
            "credentials": {
                "title": "Remove Hardcoded Credentials",
                "description": "Hardcoded credentials pose a significant security risk and should be replaced with secure credential management",
                "type": RecommendationType.IMMEDIATE_ACTION.value,
                "priority": RecommendationPriority.HIGH.value,
                "effort_level": "medium",
                "implementation_time": "hours",
                "steps": [
                    "Identify all hardcoded credentials",
                    "Set up secure credential storage (Key Vault, etc.)",
                    "Replace hardcoded credentials with secure references",
                    "Test connections with new credential method",
                    "Remove old hardcoded credentials"
                ],
                "resources": [
                    "Azure Key Vault documentation",
                    "Power Query credential management guide"
                ],
                "tags": ["credentials", "immediate-action"]
            },
            "connection_security": {
                "title": "Secure Connection Configuration",
                "description": "Connection security issues should be addressed to prevent data interception and unauthorized access",
                "type": RecommendationType.CONFIGURATION.value,
                "priority": RecommendationPriority.MEDIUM.value,
                "effort_level": "low",
                "implementation_time": "hours",
                "steps": [
                    "Review connection security settings",
                    "Enable encryption (HTTPS, SSL/TLS)",
                    "Verify certificate validation",
                    "Update connection strings",
                    "Test secure connections"
                ],
                "resources": [
                    "Connection security best practices",
                    "SSL/TLS configuration guide"
                ],
                "tags": ["connection-security", "encryption"]
            },
            "generic": {
                "title": "Address Security Finding",
                "description": "Security finding requires attention to maintain system security",
                "type": RecommendationType.BEST_PRACTICE.value,
                "priority": RecommendationPriority.MEDIUM.value,
                "effort_level": "medium",
                "implementation_time": "hours",
                "steps": [
                    "Review the security finding",
                    "Assess potential impact",
                    "Implement appropriate remediation",
                    "Verify fix effectiveness",
                    "Document changes made"
                ],
                "resources": [
                    "Security best practices guide"
                ],
                "tags": ["security", "remediation"]
            }
        }
    
    async def _load_best_practices(self) -> None:
        """Load security best practices."""
        self._best_practices = {
            "credentials": {
                "title": "Implement Secure Credential Management",
                "description": "Follow best practices for credential management in Power Query",
                "priority": RecommendationPriority.HIGH.value,
                "effort_level": "medium",
                "implementation_time": "days",
                "steps": [
                    "Use centralized credential management systems",
                    "Implement credential rotation policies",
                    "Use service accounts with minimal privileges",
                    "Monitor credential usage",
                    "Regular credential audits"
                ],
                "resources": [
                    "Credential management best practices",
                    "Identity and access management guide"
                ]
            },
            "connection_security": {
                "title": "Secure Connection Best Practices",
                "description": "Implement security best practices for data connections",
                "priority": RecommendationPriority.MEDIUM.value,
                "effort_level": "low",
                "implementation_time": "hours",
                "steps": [
                    "Always use encrypted connections",
                    "Validate SSL certificates",
                    "Use approved connection templates",
                    "Regular connection security reviews",
                    "Monitor connection activities"
                ],
                "resources": [
                    "Connection security guidelines",
                    "Network security best practices"
                ]
            }
        }
    
    async def _load_compliance_mappings(self) -> None:
        """Load compliance framework mappings."""
        self._compliance_mappings = {
            "GDPR": {
                "data_privacy": {
                    "title": "GDPR Data Privacy Compliance",
                    "description": "Ensure GDPR compliance for personal data processing",
                    "priority": RecommendationPriority.HIGH.value,
                    "effort_level": "high",
                    "implementation_time": "weeks",
                    "steps": [
                        "Conduct data protection impact assessment",
                        "Implement consent mechanisms",
                        "Ensure data subject rights",
                        "Implement data minimization",
                        "Regular compliance audits"
                    ],
                    "resources": [
                        "GDPR compliance guide",
                        "Data protection impact assessment template"
                    ]
                }
            },
            "HIPAA": {
                "data_privacy": {
                    "title": "HIPAA PHI Protection",
                    "description": "Ensure HIPAA compliance for protected health information",
                    "priority": RecommendationPriority.CRITICAL.value,
                    "effort_level": "high",
                    "implementation_time": "weeks",
                    "steps": [
                        "Implement PHI encryption",
                        "Access controls and audit logs",
                        "Business associate agreements",
                        "Regular risk assessments",
                        "Incident response procedures"
                    ],
                    "resources": [
                        "HIPAA compliance guide",
                        "PHI protection best practices"
                    ]
                }
            }
        }
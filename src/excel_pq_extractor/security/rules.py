"""
Security rule engine for Power Query security scanning.

This module provides a configurable rule engine for validating security
findings, applying business rules, and customizing security policies
for different environments and compliance requirements.
"""

import re
import yaml
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Union

import structlog

from ..core.exceptions import SecurityScanError
from ..core.models import SecurityFinding, SecuritySeverity
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class RuleType(str, Enum):
    """Types of security rules."""
    VALIDATION = "validation"
    FILTERING = "filtering"
    ENHANCEMENT = "enhancement"
    CLASSIFICATION = "classification"
    SUPPRESSION = "suppression"


class RuleAction(str, Enum):
    """Actions that rules can take."""
    ALLOW = "allow"
    BLOCK = "block"
    MODIFY = "modify"
    ENHANCE = "enhance"
    SUPPRESS = "suppress"
    ESCALATE = "escalate"


@dataclass
class SecurityRule:
    """Represents a security rule."""
    rule_id: str
    name: str
    rule_type: RuleType
    action: RuleAction
    conditions: Dict[str, Any]
    parameters: Dict[str, Any] = field(default_factory=dict)
    enabled: bool = True
    priority: int = 100
    description: str = ""
    tags: List[str] = field(default_factory=list)


@dataclass
class RuleExecutionContext:
    """Context for rule execution."""
    finding: SecurityFinding
    metadata: Dict[str, Any] = field(default_factory=dict)
    environment: str = "production"
    user_context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RuleExecutionResult:
    """Result of rule execution."""
    rule_id: str
    action_taken: RuleAction
    modified_finding: Optional[SecurityFinding] = None
    suppressed: bool = False
    enhanced_data: Dict[str, Any] = field(default_factory=dict)
    messages: List[str] = field(default_factory=list)


class SecurityRuleEngine:
    """
    Security rule engine for processing and validating security findings.
    
    The rule engine allows for:
    - Custom validation rules for findings
    - False positive filtering
    - Finding enhancement with additional context
    - Severity adjustment based on business rules
    - Suppression of findings based on policies
    - Custom classification and tagging
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize security rule engine.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.logger = get_logger(__name__)
        self._initialized = False
        
        # Rule storage
        self._rules: Dict[str, SecurityRule] = {}
        self._rule_functions: Dict[str, Callable] = {}
        
        # Configuration
        self.rules_dir = Path(config_manager.get("security.rules_dir", "config/security/rules"))
        self.enable_custom_rules = config_manager.get("security.enable_custom_rules", True)
        self.default_environment = config_manager.get("security.default_environment", "production")
        
        # Rule execution settings
        self.max_rule_execution_time = config_manager.get("security.max_rule_execution_time", 5.0)
        self.enable_rule_caching = config_manager.get("security.enable_rule_caching", True)
        
        # Built-in rules
        self._builtin_rules = self._get_builtin_rules()
    
    async def initialize(self) -> None:
        """Initialize the security rule engine."""
        if self._initialized:
            return
        
        self.logger.info("Initializing security rule engine")
        
        try:
            # Load built-in rules
            await self._load_builtin_rules()
            
            # Load custom rules from files
            if self.rules_dir.exists():
                await self._load_rule_files()
            else:
                self.logger.warning(
                    "Rules directory not found, using built-in rules only",
                    rules_dir=str(self.rules_dir)
                )
            
            # Register rule functions
            await self._register_rule_functions()
            
            # Validate rules
            await self._validate_rules()
            
            self._initialized = True
            self.logger.info(
                "Security rule engine initialized",
                total_rules=len(self._rules),
                enabled_rules=len([r for r in self._rules.values() if r.enabled])
            )
            
        except Exception as e:
            self.logger.error("Rule engine initialization failed", error=str(e))
            raise SecurityScanError(f"Rule engine initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up rule engine resources."""
        self.logger.info("Cleaning up security rule engine")
        self._rules.clear()
        self._rule_functions.clear()
        self._initialized = False
    
    async def validate_findings(
        self,
        findings: List[SecurityFinding],
        context: Optional[Dict[str, Any]] = None
    ) -> List[SecurityFinding]:
        """
        Validate and process security findings through rules.
        
        Args:
            findings: List of security findings to validate
            context: Optional context for rule execution
            
        Returns:
            List of validated and processed findings
        """
        if not self._initialized:
            await self.initialize()
        
        if not findings:
            return []
        
        processed_findings = []
        context = context or {}
        
        try:
            for finding in findings:
                # Create execution context
                exec_context = RuleExecutionContext(
                    finding=finding,
                    metadata=context,
                    environment=context.get("environment", self.default_environment)
                )
                
                # Apply rules to finding
                processed_finding = await self._apply_rules_to_finding(exec_context)
                
                # Only include non-suppressed findings
                if processed_finding:
                    processed_findings.append(processed_finding)
            
            self.logger.debug(
                "Findings validation completed",
                original_count=len(findings),
                processed_count=len(processed_findings)
            )
            
            return processed_findings
            
        except Exception as e:
            self.logger.error("Findings validation failed", error=str(e))
            raise SecurityScanError(f"Findings validation failed: {e}")
    
    async def apply_rule(
        self,
        rule_id: str,
        finding: SecurityFinding,
        context: Optional[Dict[str, Any]] = None
    ) -> Optional[RuleExecutionResult]:
        """
        Apply a specific rule to a finding.
        
        Args:
            rule_id: ID of rule to apply
            finding: Security finding to process
            context: Optional execution context
            
        Returns:
            Rule execution result or None if rule not found
        """
        if rule_id not in self._rules:
            self.logger.warning("Rule not found", rule_id=rule_id)
            return None
        
        rule = self._rules[rule_id]
        
        if not rule.enabled:
            return None
        
        exec_context = RuleExecutionContext(
            finding=finding,
            metadata=context or {},
            environment=context.get("environment", self.default_environment) if context else self.default_environment
        )
        
        return await self._execute_rule(rule, exec_context)
    
    async def add_custom_rule(self, rule: SecurityRule) -> bool:
        """
        Add a custom security rule.
        
        Args:
            rule: Security rule to add
            
        Returns:
            True if rule was added successfully
        """
        if not self.enable_custom_rules:
            self.logger.warning("Custom rules are disabled")
            return False
        
        try:
            # Validate rule
            if not self._validate_rule(rule):
                return False
            
            # Add to storage
            self._rules[rule.rule_id] = rule
            
            self.logger.info("Custom rule added", rule_id=rule.rule_id)
            return True
            
        except Exception as e:
            self.logger.error(
                "Failed to add custom rule",
                rule_id=rule.rule_id,
                error=str(e)
            )
            return False
    
    async def remove_rule(self, rule_id: str) -> bool:
        """
        Remove a rule.
        
        Args:
            rule_id: ID of rule to remove
            
        Returns:
            True if rule was removed
        """
        if rule_id in self._rules:
            del self._rules[rule_id]
            self.logger.info("Rule removed", rule_id=rule_id)
            return True
        
        return False
    
    def get_rule(self, rule_id: str) -> Optional[SecurityRule]:
        """Get a rule by ID."""
        return self._rules.get(rule_id)
    
    def get_rules_by_type(self, rule_type: RuleType) -> List[SecurityRule]:
        """Get all rules of a specific type."""
        return [rule for rule in self._rules.values() if rule.rule_type == rule_type]
    
    def get_enabled_rules(self) -> List[SecurityRule]:
        """Get all enabled rules."""
        return [rule for rule in self._rules.values() if rule.enabled]
    
    async def _apply_rules_to_finding(
        self,
        context: RuleExecutionContext
    ) -> Optional[SecurityFinding]:
        """Apply all applicable rules to a finding."""
        current_finding = context.finding
        suppressed = False
        
        # Get applicable rules sorted by priority
        applicable_rules = self._get_applicable_rules(current_finding)
        applicable_rules.sort(key=lambda r: r.priority)
        
        for rule in applicable_rules:
            try:
                # Update context with current finding
                context.finding = current_finding
                
                # Execute rule
                result = await self._execute_rule(rule, context)
                
                if result:
                    if result.action_taken == RuleAction.SUPPRESS:
                        suppressed = True
                        break
                    elif result.action_taken == RuleAction.BLOCK:
                        suppressed = True
                        break
                    elif result.modified_finding:
                        current_finding = result.modified_finding
            
            except Exception as e:
                self.logger.error(
                    "Rule execution failed",
                    rule_id=rule.rule_id,
                    finding_id=current_finding.finding_id,
                    error=str(e)
                )
        
        return None if suppressed else current_finding
    
    async def _execute_rule(
        self,
        rule: SecurityRule,
        context: RuleExecutionContext
    ) -> Optional[RuleExecutionResult]:
        """Execute a single rule."""
        try:
            # Check if rule conditions are met
            if not self._evaluate_conditions(rule.conditions, context):
                return None
            
            # Get rule function
            rule_function = self._rule_functions.get(rule.rule_id)
            if not rule_function:
                rule_function = self._get_default_rule_function(rule)
            
            # Execute rule function
            result = await rule_function(rule, context)
            
            return result
            
        except Exception as e:
            self.logger.error(
                "Rule execution error",
                rule_id=rule.rule_id,
                error=str(e)
            )
            return None
    
    def _get_applicable_rules(self, finding: SecurityFinding) -> List[SecurityRule]:
        """Get rules applicable to a finding."""
        applicable_rules = []
        
        for rule in self._rules.values():
            if not rule.enabled:
                continue
            
            # Check if rule applies to this finding
            if self._rule_applies_to_finding(rule, finding):
                applicable_rules.append(rule)
        
        return applicable_rules
    
    def _rule_applies_to_finding(self, rule: SecurityRule, finding: SecurityFinding) -> bool:
        """Check if a rule applies to a specific finding."""
        conditions = rule.conditions
        
        # Check category filter
        if "categories" in conditions:
            if finding.category not in conditions["categories"]:
                return False
        
        # Check severity filter
        if "severities" in conditions:
            if finding.severity not in conditions["severities"]:
                return False
        
        # Check pattern filter
        if "patterns" in conditions:
            if not any(pattern in (finding.pattern_matched or "") for pattern in conditions["patterns"]):
                return False
        
        # Check finding ID pattern
        if "finding_id_pattern" in conditions:
            pattern = conditions["finding_id_pattern"]
            if not re.search(pattern, finding.finding_id, re.IGNORECASE):
                return False
        
        return True
    
    def _evaluate_conditions(
        self,
        conditions: Dict[str, Any],
        context: RuleExecutionContext
    ) -> bool:
        """Evaluate rule conditions."""
        finding = context.finding
        
        # Environment condition
        if "environment" in conditions:
            if context.environment not in conditions["environment"]:
                return False
        
        # Confidence threshold
        if "min_confidence" in conditions:
            if finding.confidence < conditions["min_confidence"]:
                return False
        
        # Custom condition evaluation
        if "custom_condition" in conditions:
            try:
                # This would evaluate custom conditions
                # For security, this should be carefully implemented
                return True  # Simplified for now
            except Exception:
                return False
        
        return True
    
    async def _get_default_rule_function(self, rule: SecurityRule) -> Callable:
        """Get default rule function based on rule type and action."""
        if rule.rule_type == RuleType.FILTERING and rule.action == RuleAction.SUPPRESS:
            return self._default_suppress_rule
        elif rule.rule_type == RuleType.ENHANCEMENT and rule.action == RuleAction.ENHANCE:
            return self._default_enhance_rule
        elif rule.rule_type == RuleType.CLASSIFICATION and rule.action == RuleAction.MODIFY:
            return self._default_classify_rule
        else:
            return self._default_allow_rule
    
    async def _default_suppress_rule(
        self,
        rule: SecurityRule,
        context: RuleExecutionContext
    ) -> RuleExecutionResult:
        """Default suppression rule."""
        return RuleExecutionResult(
            rule_id=rule.rule_id,
            action_taken=RuleAction.SUPPRESS,
            suppressed=True,
            messages=[f"Finding suppressed by rule: {rule.name}"]
        )
    
    async def _default_enhance_rule(
        self,
        rule: SecurityRule,
        context: RuleExecutionContext
    ) -> RuleExecutionResult:
        """Default enhancement rule."""
        enhanced_data = rule.parameters.get("enhancement_data", {})
        
        return RuleExecutionResult(
            rule_id=rule.rule_id,
            action_taken=RuleAction.ENHANCE,
            enhanced_data=enhanced_data,
            messages=[f"Finding enhanced by rule: {rule.name}"]
        )
    
    async def _default_classify_rule(
        self,
        rule: SecurityRule,
        context: RuleExecutionContext
    ) -> RuleExecutionResult:
        """Default classification rule."""
        finding = context.finding
        modified_finding = SecurityFinding(
            finding_id=finding.finding_id,
            severity=rule.parameters.get("new_severity", finding.severity),
            category=rule.parameters.get("new_category", finding.category),
            description=finding.description,
            location=finding.location,
            recommendation=finding.recommendation,
            pattern_matched=finding.pattern_matched,
            confidence=finding.confidence
        )
        
        return RuleExecutionResult(
            rule_id=rule.rule_id,
            action_taken=RuleAction.MODIFY,
            modified_finding=modified_finding,
            messages=[f"Finding classified by rule: {rule.name}"]
        )
    
    async def _default_allow_rule(
        self,
        rule: SecurityRule,
        context: RuleExecutionContext
    ) -> RuleExecutionResult:
        """Default allow rule."""
        return RuleExecutionResult(
            rule_id=rule.rule_id,
            action_taken=RuleAction.ALLOW,
            messages=[f"Finding allowed by rule: {rule.name}"]
        )
    
    async def _load_builtin_rules(self) -> None:
        """Load built-in security rules."""
        for rule in self._builtin_rules:
            self._rules[rule.rule_id] = rule
    
    async def _load_rule_files(self) -> None:
        """Load rules from configuration files."""
        rule_files = list(self.rules_dir.glob("*.yaml")) + list(self.rules_dir.glob("*.yml"))
        
        for file_path in rule_files:
            try:
                await self._load_rule_file(file_path)
            except Exception as e:
                self.logger.error(
                    "Failed to load rule file",
                    file_path=str(file_path),
                    error=str(e)
                )
    
    async def _load_rule_file(self, file_path: Path) -> None:
        """Load rules from a single YAML file."""
        self.logger.debug("Loading rule file", file_path=str(file_path))
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        if not isinstance(data, dict):
            raise ValueError("Rule file must contain a dictionary")
        
        rules_data = data.get('rules', [])
        for rule_data in rules_data:
            try:
                rule = SecurityRule(
                    rule_id=rule_data['rule_id'],
                    name=rule_data['name'],
                    rule_type=RuleType(rule_data['rule_type']),
                    action=RuleAction(rule_data['action']),
                    conditions=rule_data.get('conditions', {}),
                    parameters=rule_data.get('parameters', {}),
                    enabled=rule_data.get('enabled', True),
                    priority=rule_data.get('priority', 100),
                    description=rule_data.get('description', ''),
                    tags=rule_data.get('tags', [])
                )
                
                if self._validate_rule(rule):
                    self._rules[rule.rule_id] = rule
                
            except Exception as e:
                self.logger.error(
                    "Failed to load rule",
                    rule_id=rule_data.get('rule_id', 'unknown'),
                    error=str(e)
                )
    
    async def _register_rule_functions(self) -> None:
        """Register custom rule functions."""
        # This would register custom rule functions
        # For now, we'll use default functions
        pass
    
    async def _validate_rules(self) -> None:
        """Validate all loaded rules."""
        invalid_rules = []
        
        for rule_id, rule in self._rules.items():
            if not self._validate_rule(rule):
                invalid_rules.append(rule_id)
        
        # Remove invalid rules
        for rule_id in invalid_rules:
            del self._rules[rule_id]
            self.logger.warning("Removed invalid rule", rule_id=rule_id)
    
    def _validate_rule(self, rule: SecurityRule) -> bool:
        """Validate a security rule."""
        try:
            # Check required fields
            if not rule.rule_id or not rule.name:
                return False
            
            # Validate rule type and action
            if rule.rule_type not in RuleType:
                return False
            
            if rule.action not in RuleAction:
                return False
            
            # Validate conditions
            if not isinstance(rule.conditions, dict):
                return False
            
            # Validate parameters
            if not isinstance(rule.parameters, dict):
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(
                "Rule validation failed",
                rule_id=rule.rule_id,
                error=str(e)
            )
            return False
    
    def _get_builtin_rules(self) -> List[SecurityRule]:
        """Get built-in security rules."""
        return [
            # False positive suppression rules
            SecurityRule(
                rule_id="suppress_test_credentials",
                name="Suppress Test Credentials",
                rule_type=RuleType.FILTERING,
                action=RuleAction.SUPPRESS,
                conditions={
                    "categories": ["credentials"],
                    "patterns": ["test", "example", "sample", "demo"]
                },
                description="Suppress credential findings that appear to be test data",
                priority=10
            ),
            
            # Severity adjustment rules
            SecurityRule(
                rule_id="escalate_production_credentials",
                name="Escalate Production Credentials",
                rule_type=RuleType.CLASSIFICATION,
                action=RuleAction.MODIFY,
                conditions={
                    "categories": ["credentials"],
                    "environment": ["production"]
                },
                parameters={
                    "new_severity": SecuritySeverity.CRITICAL.value
                },
                description="Escalate credential findings in production environment",
                priority=20
            ),
            
            # Enhancement rules
            SecurityRule(
                rule_id="enhance_external_connections",
                name="Enhance External Connection Findings",
                rule_type=RuleType.ENHANCEMENT,
                action=RuleAction.ENHANCE,
                conditions={
                    "categories": ["connection_security"]
                },
                parameters={
                    "enhancement_data": {
                        "requires_review": True,
                        "compliance_check": True
                    }
                },
                description="Add compliance metadata to external connection findings",
                priority=50
            ),
            
            # Low confidence suppression
            SecurityRule(
                rule_id="suppress_low_confidence",
                name="Suppress Low Confidence Findings",
                rule_type=RuleType.FILTERING,
                action=RuleAction.SUPPRESS,
                conditions={
                    "min_confidence": 0.8
                },
                description="Suppress findings with confidence below 80%",
                priority=90,
                enabled=False  # Disabled by default
            )
        ]
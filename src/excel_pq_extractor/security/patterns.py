"""
Security pattern management for Power Query security scanning.

This module provides comprehensive pattern management for detecting security
vulnerabilities, credentials, and compliance issues in Power Query connections
and M code.
"""

import re
import yaml
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple, Union

import structlog

from ..core.exceptions import SecurityScanError
from ..core.models import SecurityPattern, SecuritySeverity
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


@dataclass
class PatternMatch:
    """Represents a pattern match result."""
    pattern_id: str
    pattern_name: str
    matched_text: str
    start_position: int
    end_position: int
    confidence: float
    context: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PatternCategory:
    """Security pattern category definition."""
    category_id: str
    name: str
    description: str
    severity: SecuritySeverity
    patterns: List[SecurityPattern] = field(default_factory=list)
    enabled: bool = True


class SecurityPatternManager:
    """
    Manages security patterns for vulnerability detection.
    
    This class handles loading, organizing, and applying security patterns
    for detecting various types of security issues in Power Query connections
    and M code.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize security pattern manager.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.logger = get_logger(__name__)
        self._initialized = False
        
        # Pattern storage
        self._patterns: Dict[str, SecurityPattern] = {}
        self._categories: Dict[str, PatternCategory] = {}
        self._compiled_patterns: Dict[str, re.Pattern] = {}
        
        # Configuration
        self.patterns_dir = Path(config_manager.get("security.patterns_dir", "config/security/patterns"))
        self.enable_custom_patterns = config_manager.get("security.enable_custom_patterns", True)
        self.pattern_cache_enabled = config_manager.get("security.pattern_cache_enabled", True)
        
        # Performance settings
        self.max_pattern_length = config_manager.get("security.max_pattern_length", 10000)
        self.regex_timeout = config_manager.get("security.regex_timeout_seconds", 5.0)
        
        # Built-in patterns
        self._builtin_patterns = self._get_builtin_patterns()
    
    async def initialize(self) -> None:
        """Initialize the pattern manager and load all patterns."""
        if self._initialized:
            return
        
        self.logger.info("Initializing security pattern manager")
        
        try:
            # Load built-in patterns
            await self._load_builtin_patterns()
            
            # Load patterns from configuration files
            if self.patterns_dir.exists():
                await self._load_pattern_files()
            else:
                self.logger.warning(
                    "Patterns directory not found, using built-in patterns only",
                    patterns_dir=str(self.patterns_dir)
                )
            
            # Compile regex patterns for performance
            await self._compile_patterns()
            
            # Organize patterns by category
            await self._organize_categories()
            
            self._initialized = True
            self.logger.info(
                "Security pattern manager initialized",
                total_patterns=len(self._patterns),
                categories=len(self._categories),
                compiled_patterns=len(self._compiled_patterns)
            )
            
        except Exception as e:
            self.logger.error("Pattern manager initialization failed", error=str(e))
            raise SecurityScanError(f"Pattern manager initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up pattern manager resources."""
        self.logger.info("Cleaning up security pattern manager")
        self._patterns.clear()
        self._categories.clear()
        self._compiled_patterns.clear()
        self._initialized = False
    
    async def find_matches(
        self,
        text: str,
        pattern_categories: Optional[List[str]] = None,
        min_confidence: float = 0.5
    ) -> List[PatternMatch]:
        """
        Find pattern matches in text.
        
        Args:
            text: Text to search
            pattern_categories: Optional list of categories to search
            min_confidence: Minimum confidence threshold
            
        Returns:
            List of pattern matches
        """
        if not self._initialized:
            await self.initialize()
        
        if not text or len(text) > self.max_pattern_length:
            return []
        
        matches = []
        patterns_to_check = self._get_patterns_for_categories(pattern_categories)
        
        for pattern in patterns_to_check:
            try:
                compiled_pattern = self._compiled_patterns.get(pattern.pattern_id)
                if not compiled_pattern:
                    continue
                
                # Find all matches
                for match in compiled_pattern.finditer(text):
                    confidence = self._calculate_match_confidence(pattern, match, text)
                    
                    if confidence >= min_confidence:
                        # Extract context around the match
                        context = self._extract_context(text, match.start(), match.end())
                        
                        pattern_match = PatternMatch(
                            pattern_id=pattern.pattern_id,
                            pattern_name=pattern.name,
                            matched_text=match.group(0),
                            start_position=match.start(),
                            end_position=match.end(),
                            confidence=confidence,
                            context=context,
                            metadata={
                                "pattern_category": pattern.category,
                                "pattern_severity": pattern.severity.value,
                                "match_groups": match.groups() if match.groups() else []
                            }
                        )
                        
                        matches.append(pattern_match)
            
            except re.error as e:
                self.logger.warning(
                    "Regex pattern error",
                    pattern_id=pattern.pattern_id,
                    error=str(e)
                )
            except Exception as e:
                self.logger.error(
                    "Pattern matching error",
                    pattern_id=pattern.pattern_id,
                    error=str(e)
                )
        
        # Sort matches by confidence and position
        matches.sort(key=lambda m: (-m.confidence, m.start_position))
        
        return matches
    
    def get_pattern(self, pattern_id: str) -> Optional[SecurityPattern]:
        """Get a specific pattern by ID."""
        return self._patterns.get(pattern_id)
    
    def get_patterns_by_category(self, category: str) -> List[SecurityPattern]:
        """Get all patterns in a specific category."""
        category_obj = self._categories.get(category)
        return category_obj.patterns if category_obj else []
    
    def get_active_patterns(self) -> List[SecurityPattern]:
        """Get all active patterns."""
        return [pattern for pattern in self._patterns.values()]
    
    def get_categories(self) -> List[PatternCategory]:
        """Get all pattern categories."""
        return list(self._categories.values())
    
    async def add_custom_pattern(self, pattern: SecurityPattern) -> bool:
        """
        Add a custom security pattern.
        
        Args:
            pattern: Security pattern to add
            
        Returns:
            True if pattern was added successfully
        """
        if not self.enable_custom_patterns:
            self.logger.warning("Custom patterns are disabled")
            return False
        
        try:
            # Validate pattern
            if not self._validate_pattern(pattern):
                return False
            
            # Compile regex
            compiled_pattern = re.compile(pattern.regex_pattern, re.IGNORECASE | re.MULTILINE)
            
            # Add to storage
            self._patterns[pattern.pattern_id] = pattern
            self._compiled_patterns[pattern.pattern_id] = compiled_pattern
            
            # Update category
            await self._update_category_for_pattern(pattern)
            
            self.logger.info("Custom pattern added", pattern_id=pattern.pattern_id)
            return True
            
        except Exception as e:
            self.logger.error(
                "Failed to add custom pattern",
                pattern_id=pattern.pattern_id,
                error=str(e)
            )
            return False
    
    async def remove_pattern(self, pattern_id: str) -> bool:
        """
        Remove a pattern.
        
        Args:
            pattern_id: ID of pattern to remove
            
        Returns:
            True if pattern was removed
        """
        if pattern_id in self._patterns:
            pattern = self._patterns.pop(pattern_id)
            self._compiled_patterns.pop(pattern_id, None)
            
            # Update category
            category = self._categories.get(pattern.category)
            if category:
                category.patterns = [p for p in category.patterns if p.pattern_id != pattern_id]
            
            self.logger.info("Pattern removed", pattern_id=pattern_id)
            return True
        
        return False
    
    async def reload_patterns(self) -> None:
        """Reload all patterns from configuration."""
        self.logger.info("Reloading security patterns")
        
        # Clear existing patterns
        self._patterns.clear()
        self._categories.clear()
        self._compiled_patterns.clear()
        
        # Reinitialize
        self._initialized = False
        await self.initialize()
    
    def _get_builtin_patterns(self) -> List[SecurityPattern]:
        """Get built-in security patterns."""
        return [
            # Credential patterns
            SecurityPattern(
                pattern_id="password_in_connection_string",
                name="Password in Connection String",
                regex_pattern=r"(?i)(password|pwd|pass)\s*=\s*[\"']([^\"']{3,})[\"']",
                severity=SecuritySeverity.HIGH,
                category="credentials",
                description="Detects hardcoded passwords in connection strings",
                recommendation="Use secure credential storage or Windows Authentication"
            ),
            SecurityPattern(
                pattern_id="api_key_pattern",
                name="API Key Detection",
                regex_pattern=r"(?i)(api[_-]?key|apikey|access[_-]?key)\s*[=:]\s*[\"']([a-zA-Z0-9]{20,})[\"']",
                severity=SecuritySeverity.HIGH,
                category="credentials",
                description="Detects API keys in code or connection strings",
                recommendation="Use secure key management services"
            ),
            SecurityPattern(
                pattern_id="database_password",
                name="Database Password",
                regex_pattern=r"(?i)(server|host|database|db)\s*=.*?(password|pwd)\s*=\s*[\"']([^\"']{3,})[\"']",
                severity=SecuritySeverity.CRITICAL,
                category="credentials",
                description="Detects database passwords in connection strings",
                recommendation="Use integrated authentication or secure credential storage"
            ),
            SecurityPattern(
                pattern_id="oauth_token",
                name="OAuth Token",
                regex_pattern=r"(?i)(bearer|oauth|access[_-]?token)\s*[=:]\s*[\"']([a-zA-Z0-9\-_\.]{20,})[\"']",
                severity=SecuritySeverity.HIGH,
                category="credentials",
                description="Detects OAuth tokens and bearer tokens",
                recommendation="Use secure token storage and refresh mechanisms"
            ),
            
            # Connection security patterns
            SecurityPattern(
                pattern_id="http_connection",
                name="Unencrypted HTTP Connection",
                regex_pattern=r"(?i)http://[^\s\"']+",
                severity=SecuritySeverity.MEDIUM,
                category="encryption",
                description="Detects unencrypted HTTP connections",
                recommendation="Use HTTPS for secure data transmission"
            ),
            SecurityPattern(
                pattern_id="ftp_connection",
                name="Unencrypted FTP Connection",
                regex_pattern=r"(?i)ftp://[^\s\"']+",
                severity=SecuritySeverity.MEDIUM,
                category="encryption",
                description="Detects unencrypted FTP connections",
                recommendation="Use SFTP or FTPS for secure file transfer"
            ),
            SecurityPattern(
                pattern_id="weak_encryption",
                name="Weak Encryption Protocol",
                regex_pattern=r"(?i)(ssl\s*=\s*false|encrypt\s*=\s*false|tls\s*=\s*false)",
                severity=SecuritySeverity.HIGH,
                category="encryption",
                description="Detects disabled encryption settings",
                recommendation="Enable SSL/TLS encryption for secure connections"
            ),
            
            # File path patterns
            SecurityPattern(
                pattern_id="hardcoded_file_path",
                name="Hardcoded File Path",
                regex_pattern=r"[a-zA-Z]:\\[^\"'\s]+",
                severity=SecuritySeverity.LOW,
                category="configuration",
                description="Detects hardcoded file paths",
                recommendation="Use relative paths or configuration-based paths"
            ),
            SecurityPattern(
                pattern_id="network_path",
                name="Network File Path",
                regex_pattern=r"\\\\[^\"'\s]+",
                severity=SecuritySeverity.MEDIUM,
                category="network",
                description="Detects network file paths",
                recommendation="Ensure network paths are secure and authenticated"
            ),
            
            # Injection patterns
            SecurityPattern(
                pattern_id="sql_injection_risk",
                name="SQL Injection Risk",
                regex_pattern=r"(?i)(select|insert|update|delete|drop|create|alter)\s+.*?\+.*?[\"']",
                severity=SecuritySeverity.HIGH,
                category="injection",
                description="Detects potential SQL injection vulnerabilities",
                recommendation="Use parameterized queries and input validation"
            ),
            SecurityPattern(
                pattern_id="dynamic_code_execution",
                name="Dynamic Code Execution",
                regex_pattern=r"(?i)(eval|execute|exec)\s*\(",
                severity=SecuritySeverity.HIGH,
                category="injection",
                description="Detects dynamic code execution patterns",
                recommendation="Avoid dynamic code execution, use safe alternatives"
            ),
            
            # Privacy patterns
            SecurityPattern(
                pattern_id="email_address",
                name="Email Address",
                regex_pattern=r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
                severity=SecuritySeverity.LOW,
                category="privacy",
                description="Detects email addresses in code",
                recommendation="Ensure email addresses are handled according to privacy policies"
            ),
            SecurityPattern(
                pattern_id="phone_number",
                name="Phone Number",
                regex_pattern=r"(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}",
                severity=SecuritySeverity.LOW,
                category="privacy",
                description="Detects phone numbers in code",
                recommendation="Ensure phone numbers are handled according to privacy policies"
            ),
            SecurityPattern(
                pattern_id="ssn_pattern",
                name="Social Security Number",
                regex_pattern=r"\b\d{3}-\d{2}-\d{4}\b",
                severity=SecuritySeverity.HIGH,
                category="privacy",
                description="Detects Social Security Numbers",
                recommendation="Remove or encrypt SSNs, ensure GDPR/privacy compliance"
            ),
            
            # Cloud service patterns
            SecurityPattern(
                pattern_id="aws_access_key",
                name="AWS Access Key",
                regex_pattern=r"(?i)(aws[_-]?access[_-]?key[_-]?id|access[_-]?key)\s*[=:]\s*[\"']?(AKIA[0-9A-Z]{16})[\"']?",
                severity=SecuritySeverity.CRITICAL,
                category="credentials",
                description="Detects AWS access keys",
                recommendation="Use IAM roles or secure credential management"
            ),
            SecurityPattern(
                pattern_id="azure_connection_string",
                name="Azure Connection String",
                regex_pattern=r"(?i)DefaultEndpointsProtocol=https;AccountName=([^;]+);AccountKey=([^;]+)",
                severity=SecuritySeverity.HIGH,
                category="credentials",
                description="Detects Azure storage connection strings",
                recommendation="Use managed identities or secure key storage"
            ),
            SecurityPattern(
                pattern_id="gcp_service_account",
                name="GCP Service Account Key",
                regex_pattern=r"(?i)(private_key|client_email).*?service_account",
                severity=SecuritySeverity.HIGH,
                category="credentials",
                description="Detects GCP service account keys",
                recommendation="Use workload identity or secure key management"
            )
        ]
    
    async def _load_builtin_patterns(self) -> None:
        """Load built-in security patterns."""
        for pattern in self._builtin_patterns:
            self._patterns[pattern.pattern_id] = pattern
    
    async def _load_pattern_files(self) -> None:
        """Load patterns from configuration files."""
        pattern_files = list(self.patterns_dir.glob("*.yaml")) + list(self.patterns_dir.glob("*.yml"))
        
        for file_path in pattern_files:
            try:
                await self._load_pattern_file(file_path)
            except Exception as e:
                self.logger.error(
                    "Failed to load pattern file",
                    file_path=str(file_path),
                    error=str(e)
                )
    
    async def _load_pattern_file(self, file_path: Path) -> None:
        """Load patterns from a single YAML file."""
        self.logger.debug("Loading pattern file", file_path=str(file_path))
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        if not isinstance(data, dict):
            raise ValueError("Pattern file must contain a dictionary")
        
        patterns_data = data.get('patterns', [])
        for pattern_data in patterns_data:
            try:
                pattern = SecurityPattern(
                    pattern_id=pattern_data['pattern_id'],
                    name=pattern_data['name'],
                    regex_pattern=pattern_data['regex_pattern'],
                    severity=SecuritySeverity(pattern_data['severity']),
                    category=pattern_data['category'],
                    description=pattern_data.get('description', ''),
                    recommendation=pattern_data.get('recommendation', '')
                )
                
                if self._validate_pattern(pattern):
                    self._patterns[pattern.pattern_id] = pattern
                
            except Exception as e:
                self.logger.error(
                    "Failed to load pattern",
                    pattern_id=pattern_data.get('pattern_id', 'unknown'),
                    error=str(e)
                )
    
    async def _compile_patterns(self) -> None:
        """Compile regex patterns for performance."""
        for pattern_id, pattern in self._patterns.items():
            try:
                compiled_pattern = re.compile(
                    pattern.regex_pattern,
                    re.IGNORECASE | re.MULTILINE
                )
                self._compiled_patterns[pattern_id] = compiled_pattern
            except re.error as e:
                self.logger.error(
                    "Failed to compile pattern",
                    pattern_id=pattern_id,
                    error=str(e)
                )
    
    async def _organize_categories(self) -> None:
        """Organize patterns by category."""
        category_map = {}
        
        for pattern in self._patterns.values():
            category_id = pattern.category
            
            if category_id not in category_map:
                category_map[category_id] = PatternCategory(
                    category_id=category_id,
                    name=category_id.replace('_', ' ').title(),
                    description=f"Security patterns for {category_id}",
                    severity=pattern.severity,
                    patterns=[]
                )
            
            category_map[category_id].patterns.append(pattern)
        
        self._categories = category_map
    
    def _get_patterns_for_categories(self, categories: Optional[List[str]]) -> List[SecurityPattern]:
        """Get patterns for specific categories."""
        if not categories:
            return list(self._patterns.values())
        
        patterns = []
        for category in categories:
            patterns.extend(self.get_patterns_by_category(category))
        
        return patterns
    
    def _validate_pattern(self, pattern: SecurityPattern) -> bool:
        """Validate a security pattern."""
        try:
            # Check required fields
            if not pattern.pattern_id or not pattern.regex_pattern:
                return False
            
            # Test regex compilation
            re.compile(pattern.regex_pattern)
            
            # Check for reasonable pattern length
            if len(pattern.regex_pattern) > 1000:
                self.logger.warning(
                    "Pattern regex is very long",
                    pattern_id=pattern.pattern_id,
                    length=len(pattern.regex_pattern)
                )
            
            return True
            
        except re.error:
            self.logger.error(
                "Invalid regex pattern",
                pattern_id=pattern.pattern_id,
                regex=pattern.regex_pattern
            )
            return False
        except Exception as e:
            self.logger.error(
                "Pattern validation failed",
                pattern_id=pattern.pattern_id,
                error=str(e)
            )
            return False
    
    def _calculate_match_confidence(
        self,
        pattern: SecurityPattern,
        match: re.Match,
        text: str
    ) -> float:
        """Calculate confidence score for a pattern match."""
        base_confidence = 0.8
        
        # Adjust based on match length
        match_length = len(match.group(0))
        if match_length < 3:
            base_confidence *= 0.5
        elif match_length > 50:
            base_confidence *= 0.9
        
        # Adjust based on context
        context = self._extract_context(text, match.start(), match.end(), 50)
        
        # Look for context clues that increase confidence
        confidence_boosters = [
            r'(?i)(password|secret|key|token|credential)',
            r'(?i)(connection|string|config)',
            r'(?i)(database|server|host)'
        ]
        
        for booster in confidence_boosters:
            if re.search(booster, context):
                base_confidence = min(1.0, base_confidence + 0.1)
        
        # Look for context clues that decrease confidence
        confidence_reducers = [
            r'(?i)(example|sample|test|demo)',
            r'(?i)(placeholder|dummy|fake)',
            r'(?i)(comment|note|todo)'
        ]
        
        for reducer in confidence_reducers:
            if re.search(reducer, context):
                base_confidence *= 0.7
        
        return round(base_confidence, 2)
    
    def _extract_context(
        self,
        text: str,
        start: int,
        end: int,
        context_length: int = 100
    ) -> str:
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
    
    async def _update_category_for_pattern(self, pattern: SecurityPattern) -> None:
        """Update category information for a pattern."""
        category_id = pattern.category
        
        if category_id not in self._categories:
            self._categories[category_id] = PatternCategory(
                category_id=category_id,
                name=category_id.replace('_', ' ').title(),
                description=f"Security patterns for {category_id}",
                severity=pattern.severity,
                patterns=[]
            )
        
        category = self._categories[category_id]
        if pattern not in category.patterns:
            category.patterns.append(pattern)
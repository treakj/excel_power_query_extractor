"""
Advanced credential detection scanner for Power Query connections and M code.

This module provides comprehensive credential detection capabilities including
hardcoded passwords, API keys, tokens, certificates, and other sensitive
authentication information in Power Query connections and M code.
"""

import base64
import hashlib
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

import structlog

from ..core.exceptions import SecurityScanError
from ..core.models import PowerQueryConnection, MCodeAST, SecurityFinding, SecuritySeverity
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from .scanner import BaseSecurityScanner, ScanContext
from .patterns import SecurityPatternManager, PatternMatch


logger = get_logger(__name__)


@dataclass
class CredentialMatch:
    """Represents a detected credential."""
    credential_type: str
    value: str
    location: str
    context: str
    confidence: float
    severity: SecuritySeverity
    metadata: Dict[str, Any] = field(default_factory=dict)


class CredentialScanner(BaseSecurityScanner):
    """
    Advanced credential detection scanner.
    
    Detects various types of credentials including:
    - Database passwords and connection strings
    - API keys and tokens
    - OAuth tokens and refresh tokens
    - Service account credentials
    - Certificates and private keys
    - Cloud service credentials (AWS, Azure, GCP)
    - Custom authentication tokens
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """Initialize credential scanner."""
        super().__init__(config_manager)
        
        # Credential detection settings
        self.min_password_length = config_manager.get("security.credential_detection.min_password_length", 6)
        self.max_password_length = config_manager.get("security.credential_detection.max_password_length", 128)
        self.check_entropy = config_manager.get("security.credential_detection.check_entropy", True)
        self.min_entropy_threshold = config_manager.get("security.credential_detection.min_entropy_threshold", 3.5)
        
        # Pattern manager for credential patterns
        self._pattern_manager: Optional[SecurityPatternManager] = None
        
        # Credential type patterns
        self._credential_patterns = self._get_credential_patterns()
        
        # Common false positive patterns
        self._false_positive_patterns = self._get_false_positive_patterns()
        
        # Known weak/default credentials
        self._weak_credentials = self._get_weak_credentials()
    
    async def initialize(self) -> None:
        """Initialize the credential scanner."""
        if self._initialized:
            return
        
        self.logger.info("Initializing credential scanner")
        
        try:
            # Initialize pattern manager
            self._pattern_manager = SecurityPatternManager(self.config)
            await self._pattern_manager.initialize()
            
            self._initialized = True
            self.logger.info("Credential scanner initialized successfully")
            
        except Exception as e:
            self.logger.error("Credential scanner initialization failed", error=str(e))
            raise SecurityScanError(f"Credential scanner initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up scanner resources."""
        if self._pattern_manager:
            await self._pattern_manager.cleanup()
        self._initialized = False
    
    async def scan(
        self,
        context: ScanContext,
        connections: Optional[List[PowerQueryConnection]] = None,
        parsed_code: Optional[List[MCodeAST]] = None,
        **kwargs
    ) -> List[SecurityFinding]:
        """
        Scan for credentials in connections and M code.
        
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
            # Scan connections for credentials
            if connections:
                connection_findings = await self._scan_connections(connections, context)
                findings.extend(connection_findings)
            
            # Scan M code for credentials
            if parsed_code:
                code_findings = await self._scan_m_code(parsed_code, context)
                findings.extend(code_findings)
            
            # Filter false positives
            filtered_findings = await self._filter_false_positives(findings)
            
            self.logger.info(
                "Credential scan completed",
                scan_id=context.scan_id,
                total_findings=len(findings),
                filtered_findings=len(filtered_findings)
            )
            
            return filtered_findings
            
        except Exception as e:
            self.logger.error("Credential scan failed", scan_id=context.scan_id, error=str(e))
            raise SecurityScanError(f"Credential scan failed: {e}")
    
    async def _scan_connections(
        self,
        connections: List[PowerQueryConnection],
        context: ScanContext
    ) -> List[SecurityFinding]:
        """Scan Power Query connections for credentials."""
        findings = []
        
        for connection in connections:
            try:
                # Scan connection string and source info
                connection_text = self._extract_connection_text(connection)
                
                if connection_text:
                    credential_matches = await self._detect_credentials(
                        connection_text,
                        f"Connection: {connection.name}",
                        context
                    )
                    
                    for match in credential_matches:
                        finding = self._create_finding_from_match(
                            match,
                            connection.connection_id,
                            "connection"
                        )
                        findings.append(finding)
                
                # Scan M code within connection
                if connection.m_code_raw:
                    code_matches = await self._detect_credentials(
                        connection.m_code_raw,
                        f"Connection M Code: {connection.name}",
                        context
                    )
                    
                    for match in code_matches:
                        finding = self._create_finding_from_match(
                            match,
                            connection.connection_id,
                            "m_code"
                        )
                        findings.append(finding)
            
            except Exception as e:
                self.logger.error(
                    "Connection credential scan failed",
                    connection_id=connection.connection_id,
                    error=str(e)
                )
        
        return findings
    
    async def _scan_m_code(
        self,
        parsed_code: List[MCodeAST],
        context: ScanContext
    ) -> List[SecurityFinding]:
        """Scan M code AST for credentials."""
        findings = []
        
        for ast in parsed_code:
            try:
                # Scan raw M code
                if ast.raw_code:
                    credential_matches = await self._detect_credentials(
                        ast.raw_code,
                        f"M Code: {ast.connection_id}",
                        context
                    )
                    
                    for match in credential_matches:
                        finding = self._create_finding_from_match(
                            match,
                            ast.connection_id,
                            "m_code_ast"
                        )
                        findings.append(finding)
                
                # Scan variables and parameters
                for variable in ast.variables:
                    if self._is_suspicious_variable_name(variable):
                        # This variable name suggests it might contain credentials
                        finding = SecurityFinding(
                            finding_id=f"suspicious_var_{ast.connection_id}_{variable}",
                            severity=SecuritySeverity.MEDIUM.value,
                            category="credentials",
                            description=f"Suspicious variable name that may contain credentials: {variable}",
                            location=f"M Code Variable: {ast.connection_id}",
                            recommendation="Review variable content and use secure credential storage",
                            confidence=0.6
                        )
                        findings.append(finding)
            
            except Exception as e:
                self.logger.error(
                    "M code credential scan failed",
                    connection_id=ast.connection_id,
                    error=str(e)
                )
        
        return findings
    
    async def _detect_credentials(
        self,
        text: str,
        location: str,
        context: ScanContext
    ) -> List[CredentialMatch]:
        """Detect credentials in text using multiple methods."""
        matches = []
        
        # Method 1: Pattern-based detection
        pattern_matches = await self._detect_with_patterns(text, location)
        matches.extend(pattern_matches)
        
        # Method 2: Entropy-based detection
        if self.check_entropy:
            entropy_matches = await self._detect_with_entropy(text, location)
            matches.extend(entropy_matches)
        
        # Method 3: Context-based detection
        context_matches = await self._detect_with_context(text, location)
        matches.extend(context_matches)
        
        # Method 4: Format-specific detection
        format_matches = await self._detect_format_specific(text, location)
        matches.extend(format_matches)
        
        # Remove duplicates and merge similar matches
        unique_matches = await self._deduplicate_matches(matches)
        
        return unique_matches
    
    async def _detect_with_patterns(self, text: str, location: str) -> List[CredentialMatch]:
        """Detect credentials using regex patterns."""
        matches = []
        
        if not self._pattern_manager:
            return matches
        
        # Get credential-related patterns
        pattern_matches = await self._pattern_manager.find_matches(
            text,
            pattern_categories=["credentials"],
            min_confidence=0.5
        )
        
        for pattern_match in pattern_matches:
            credential_match = CredentialMatch(
                credential_type=pattern_match.pattern_name,
                value=pattern_match.matched_text,
                location=location,
                context=pattern_match.context,
                confidence=pattern_match.confidence,
                severity=SecuritySeverity(pattern_match.metadata.get("pattern_severity", "medium")),
                metadata={
                    "pattern_id": pattern_match.pattern_id,
                    "detection_method": "pattern_based",
                    "start_position": pattern_match.start_position,
                    "end_position": pattern_match.end_position
                }
            )
            matches.append(credential_match)
        
        return matches
    
    async def _detect_with_entropy(self, text: str, location: str) -> List[CredentialMatch]:
        """Detect credentials using entropy analysis."""
        matches = []
        
        # Look for high-entropy strings that might be credentials
        words = re.findall(r'\b\w{8,}\b', text)
        
        for word in words:
            entropy = self._calculate_entropy(word)
            
            if entropy >= self.min_entropy_threshold and len(word) >= 12:
                # Check if it looks like a credential
                if self._looks_like_credential(word):
                    confidence = min(0.9, entropy / 5.0)
                    
                    credential_match = CredentialMatch(
                        credential_type="High Entropy String",
                        value=word,
                        location=location,
                        context=self._extract_word_context(text, word),
                        confidence=confidence,
                        severity=SecuritySeverity.MEDIUM,
                        metadata={
                            "entropy": entropy,
                            "detection_method": "entropy_based",
                            "word_length": len(word)
                        }
                    )
                    matches.append(credential_match)
        
        return matches
    
    async def _detect_with_context(self, text: str, location: str) -> List[CredentialMatch]:
        """Detect credentials using contextual analysis."""
        matches = []
        
        # Look for credential-like patterns in context
        credential_contexts = [
            (r'(?i)(password|pwd|pass|secret|key|token)\s*[=:]\s*["\']?([^"\'\s]{6,})["\']?', "Password/Secret"),
            (r'(?i)(api[_-]?key|access[_-]?key)\s*[=:]\s*["\']?([a-zA-Z0-9]{20,})["\']?', "API Key"),
            (r'(?i)(bearer|authorization)\s*[=:]\s*["\']?([a-zA-Z0-9\-_\.]{20,})["\']?', "Authorization Token"),
            (r'(?i)(client[_-]?secret|app[_-]?secret)\s*[=:]\s*["\']?([a-zA-Z0-9]{20,})["\']?', "Client Secret"),
        ]
        
        for pattern, cred_type in credential_contexts:
            for match in re.finditer(pattern, text):
                if len(match.groups()) >= 2:
                    credential_value = match.group(2)
                    
                    if self._is_valid_credential_value(credential_value):
                        confidence = self._calculate_context_confidence(match.group(0), text)
                        
                        credential_match = CredentialMatch(
                            credential_type=cred_type,
                            value=credential_value,
                            location=location,
                            context=self._extract_match_context(text, match),
                            confidence=confidence,
                            severity=SecuritySeverity.HIGH,
                            metadata={
                                "detection_method": "context_based",
                                "full_match": match.group(0),
                                "start_position": match.start(),
                                "end_position": match.end()
                            }
                        )
                        matches.append(credential_match)
        
        return matches
    
    async def _detect_format_specific(self, text: str, location: str) -> List[CredentialMatch]:
        """Detect credentials using format-specific patterns."""
        matches = []
        
        # JWT tokens
        jwt_pattern = r'\b(eyJ[a-zA-Z0-9_-]+\.eyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+)\b'
        for match in re.finditer(jwt_pattern, text):
            credential_match = CredentialMatch(
                credential_type="JWT Token",
                value=match.group(1),
                location=location,
                context=self._extract_match_context(text, match),
                confidence=0.9,
                severity=SecuritySeverity.HIGH,
                metadata={
                    "detection_method": "format_specific",
                    "format": "jwt"
                }
            )
            matches.append(credential_match)
        
        # Base64 encoded credentials
        base64_pattern = r'\b([A-Za-z0-9+/]{40,}={0,2})\b'
        for match in re.finditer(base64_pattern, text):
            try:
                decoded = base64.b64decode(match.group(1)).decode('utf-8', errors='ignore')
                if self._looks_like_credential(decoded):
                    credential_match = CredentialMatch(
                        credential_type="Base64 Encoded Credential",
                        value=match.group(1),
                        location=location,
                        context=self._extract_match_context(text, match),
                        confidence=0.7,
                        severity=SecuritySeverity.MEDIUM,
                        metadata={
                            "detection_method": "format_specific",
                            "format": "base64",
                            "decoded_preview": decoded[:50] + "..." if len(decoded) > 50 else decoded
                        }
                    )
                    matches.append(credential_match)
            except Exception:
                continue
        
        # Connection string patterns
        conn_string_patterns = [
            r'(?i)server\s*=.*?password\s*=\s*["\']?([^;"\'\s]+)["\']?',
            r'(?i)data\s+source\s*=.*?password\s*=\s*["\']?([^;"\'\s]+)["\']?',
            r'(?i)host\s*=.*?password\s*=\s*["\']?([^;"\'\s]+)["\']?'
        ]
        
        for pattern in conn_string_patterns:
            for match in re.finditer(pattern, text):
                if len(match.groups()) >= 1:
                    password = match.group(1)
                    if self._is_valid_credential_value(password):
                        credential_match = CredentialMatch(
                            credential_type="Connection String Password",
                            value=password,
                            location=location,
                            context=self._extract_match_context(text, match),
                            confidence=0.9,
                            severity=SecuritySeverity.CRITICAL,
                            metadata={
                                "detection_method": "format_specific",
                                "format": "connection_string"
                            }
                        )
                        matches.append(credential_match)
        
        return matches
    
    async def _filter_false_positives(self, matches: List[CredentialMatch]) -> List[SecurityFinding]:
        """Filter out false positive credential matches."""
        filtered_findings = []
        
        for match in matches:
            if not self._is_false_positive(match):
                finding = self._create_finding_from_match(match, "", "credential_detection")
                filtered_findings.append(finding)
        
        return filtered_findings
    
    def _is_false_positive(self, match: CredentialMatch) -> bool:
        """Check if a credential match is likely a false positive."""
        value = match.value.lower()
        
        # Check against known false positive patterns
        for pattern in self._false_positive_patterns:
            if re.search(pattern, value, re.IGNORECASE):
                return True
        
        # Check for common placeholder values
        placeholders = [
            "password", "secret", "key", "token", "example", "sample",
            "test", "demo", "placeholder", "your_password", "your_key",
            "insert_password_here", "change_me", "replace_me"
        ]
        
        if value in placeholders:
            return True
        
        # Check for repeated characters (likely not real credentials)
        if len(set(value)) <= 2 and len(value) > 5:
            return True
        
        # Check for sequential patterns
        if self._is_sequential_pattern(value):
            return True
        
        return False
    
    def _is_sequential_pattern(self, value: str) -> bool:
        """Check if value is a sequential pattern like 'abcdef' or '123456'."""
        if len(value) < 4:
            return False
        
        # Check for ascending sequences
        ascending = all(ord(value[i]) == ord(value[i-1]) + 1 for i in range(1, len(value)))
        
        # Check for descending sequences
        descending = all(ord(value[i]) == ord(value[i-1]) - 1 for i in range(1, len(value)))
        
        return ascending or descending
    
    def _extract_connection_text(self, connection: PowerQueryConnection) -> str:
        """Extract searchable text from connection."""
        text_parts = []
        
        # Add connection description
        if connection.description:
            text_parts.append(connection.description)
        
        # Add source info
        if connection.source_info:
            for key, value in connection.source_info.items():
                if isinstance(value, str):
                    text_parts.append(f"{key}={value}")
        
        return " ".join(text_parts)
    
    def _is_suspicious_variable_name(self, variable_name: str) -> bool:
        """Check if variable name suggests it might contain credentials."""
        suspicious_names = [
            "password", "pwd", "pass", "secret", "key", "token",
            "credential", "auth", "api_key", "access_key", "private_key"
        ]
        
        name_lower = variable_name.lower()
        return any(suspicious in name_lower for suspicious in suspicious_names)
    
    def _calculate_entropy(self, text: str) -> float:
        """Calculate Shannon entropy of text."""
        if not text:
            return 0.0
        
        # Count character frequencies
        char_counts = {}
        for char in text:
            char_counts[char] = char_counts.get(char, 0) + 1
        
        # Calculate entropy
        entropy = 0.0
        text_length = len(text)
        
        for count in char_counts.values():
            probability = count / text_length
            if probability > 0:
                entropy -= probability * (probability.bit_length() - 1)
        
        return entropy
    
    def _looks_like_credential(self, text: str) -> bool:
        """Check if text looks like a credential based on characteristics."""
        if len(text) < 8:
            return False
        
        # Check for mix of character types
        has_upper = any(c.isupper() for c in text)
        has_lower = any(c.islower() for c in text)
        has_digit = any(c.isdigit() for c in text)
        has_special = any(not c.isalnum() for c in text)
        
        char_type_count = sum([has_upper, has_lower, has_digit, has_special])
        
        # Credentials typically have multiple character types
        return char_type_count >= 2
    
    def _is_valid_credential_value(self, value: str) -> bool:
        """Check if value is a valid credential (not empty, not too short, etc.)."""
        if not value or len(value) < self.min_password_length:
            return False
        
        if len(value) > self.max_password_length:
            return False
        
        # Check if it's in weak credentials list
        if value.lower() in self._weak_credentials:
            return False
        
        return True
    
    def _calculate_context_confidence(self, match_text: str, full_text: str) -> float:
        """Calculate confidence based on context."""
        base_confidence = 0.7
        
        # Look for confidence boosters in surrounding text
        context_window = 200
        match_pos = full_text.find(match_text)
        
        if match_pos >= 0:
            start = max(0, match_pos - context_window)
            end = min(len(full_text), match_pos + len(match_text) + context_window)
            context = full_text[start:end].lower()
            
            # Boost confidence for certain keywords
            confidence_boosters = [
                "connection", "database", "server", "authentication",
                "login", "credential", "security", "access"
            ]
            
            for booster in confidence_boosters:
                if booster in context:
                    base_confidence = min(0.95, base_confidence + 0.1)
        
        return base_confidence
    
    def _extract_word_context(self, text: str, word: str) -> str:
        """Extract context around a word."""
        word_pos = text.find(word)
        if word_pos < 0:
            return ""
        
        start = max(0, word_pos - 50)
        end = min(len(text), word_pos + len(word) + 50)
        
        return text[start:end]
    
    def _extract_match_context(self, text: str, match: re.Match) -> str:
        """Extract context around a regex match."""
        start = max(0, match.start() - 50)
        end = min(len(text), match.end() + 50)
        
        return text[start:end]
    
    async def _deduplicate_matches(self, matches: List[CredentialMatch]) -> List[CredentialMatch]:
        """Remove duplicate credential matches."""
        seen_values = set()
        unique_matches = []
        
        # Sort by confidence (highest first)
        sorted_matches = sorted(matches, key=lambda m: m.confidence, reverse=True)
        
        for match in sorted_matches:
            # Create a hash of the credential value for deduplication
            value_hash = hashlib.md5(match.value.encode()).hexdigest()
            
            if value_hash not in seen_values:
                seen_values.add(value_hash)
                unique_matches.append(match)
        
        return unique_matches
    
    def _create_finding_from_match(
        self,
        match: CredentialMatch,
        connection_id: str,
        source_type: str
    ) -> SecurityFinding:
        """Create a SecurityFinding from a CredentialMatch."""
        finding_id = f"cred_{connection_id}_{match.credential_type.lower().replace(' ', '_')}"
        
        # Mask the credential value in the description
        masked_value = self._mask_credential_value(match.value)
        
        description = f"{match.credential_type} detected: {masked_value}"
        
        recommendation = self._get_recommendation_for_credential_type(match.credential_type)
        
        return SecurityFinding(
            finding_id=finding_id,
            severity=match.severity.value,
            category="credentials",
            description=description,
            location=match.location,
            recommendation=recommendation,
            pattern_matched=match.credential_type,
            confidence=match.confidence
        )
    
    def _mask_credential_value(self, value: str) -> str:
        """Mask credential value for safe display."""
        if len(value) <= 8:
            return "*" * len(value)
        
        # Show first 2 and last 2 characters
        return value[:2] + "*" * (len(value) - 4) + value[-2:]
    
    def _get_recommendation_for_credential_type(self, credential_type: str) -> str:
        """Get specific recommendation based on credential type."""
        recommendations = {
            "Password": "Remove hardcoded passwords and use secure credential storage or Windows Authentication",
            "API Key": "Use secure key management services and avoid hardcoding API keys",
            "JWT Token": "Use secure token storage and implement proper token refresh mechanisms",
            "Connection String Password": "Use integrated authentication or secure credential storage",
            "OAuth Token": "Implement secure OAuth flow with proper token storage",
            "Database Password": "Use integrated authentication or secure credential management",
            "High Entropy String": "Review if this is a credential and use secure storage if confirmed",
            "Base64 Encoded Credential": "Avoid encoding credentials in code, use secure storage instead"
        }
        
        return recommendations.get(
            credential_type,
            "Review and remove hardcoded credentials, use secure credential storage"
        )
    
    def _get_credential_patterns(self) -> Dict[str, str]:
        """Get credential-specific regex patterns."""
        return {
            "generic_password": r"(?i)(password|pwd|pass)\s*[=:]\s*[\"']([^\"']{6,})[\"']",
            "api_key": r"(?i)(api[_-]?key|apikey)\s*[=:]\s*[\"']([a-zA-Z0-9]{20,})[\"']",
            "bearer_token": r"(?i)bearer\s+([a-zA-Z0-9\-_\.]{20,})",
            "basic_auth": r"(?i)basic\s+([a-zA-Z0-9+/]{20,}={0,2})",
            "connection_string": r"(?i)(server|host|database)\s*=.*?(password|pwd)\s*=\s*[\"']?([^;\"'\s]+)[\"']?",
        }
    
    def _get_false_positive_patterns(self) -> List[str]:
        """Get patterns that indicate false positives."""
        return [
            r"(?i)(example|sample|test|demo|placeholder|dummy|fake)",
            r"(?i)(your_|insert_|change_|replace_|enter_)",
            r"(?i)(password|secret|key|token)$",  # Just the word itself
            r"^[a-z]+$",  # All lowercase letters only
            r"^[0-9]+$",  # All numbers only
            r"^(.)\1{5,}$",  # Repeated characters
        ]
    
    def _get_weak_credentials(self) -> Set[str]:
        """Get set of known weak/default credentials."""
        return {
            "password", "123456", "password123", "admin", "root", "guest",
            "test", "demo", "sample", "example", "default", "changeme",
            "qwerty", "abc123", "letmein", "welcome", "monkey", "dragon"
        }
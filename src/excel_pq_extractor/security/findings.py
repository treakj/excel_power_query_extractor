"""
Security findings management for Power Query security scanning.

This module provides comprehensive management of security findings including
deduplication, false positive filtering, finding correlation, and
finding lifecycle management.
"""

import hashlib
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple

import structlog

from ..core.exceptions import SecurityScanError
from ..core.models import SecurityFinding, SecuritySeverity
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class FindingStatus(str, Enum):
    """Status of security findings."""
    NEW = "new"
    CONFIRMED = "confirmed"
    FALSE_POSITIVE = "false_positive"
    SUPPRESSED = "suppressed"
    RESOLVED = "resolved"
    IGNORED = "ignored"


class FindingPriority(str, Enum):
    """Priority levels for findings."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class FindingMetadata:
    """Extended metadata for security findings."""
    first_seen: datetime
    last_seen: datetime
    occurrence_count: int = 1
    status: FindingStatus = FindingStatus.NEW
    priority: Optional[FindingPriority] = None
    assigned_to: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    related_findings: List[str] = field(default_factory=list)
    remediation_deadline: Optional[datetime] = None
    business_impact: Optional[str] = None


@dataclass
class EnhancedSecurityFinding:
    """Enhanced security finding with additional metadata."""
    finding: SecurityFinding
    metadata: FindingMetadata
    risk_score: float = 0.0
    context_data: Dict[str, Any] = field(default_factory=dict)
    correlation_data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FindingCorrelation:
    """Correlation between security findings."""
    primary_finding_id: str
    related_finding_id: str
    correlation_type: str
    correlation_strength: float
    correlation_reason: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class SecurityFindingManager:
    """
    Manages security findings throughout their lifecycle.
    
    Provides functionality for:
    - Finding deduplication and merging
    - False positive detection and filtering
    - Finding correlation and grouping
    - Status tracking and lifecycle management
    - Priority assignment and risk scoring
    - Finding enrichment with context data
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize security finding manager.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.logger = get_logger(__name__)
        self._initialized = False
        
        # Finding storage
        self._findings: Dict[str, EnhancedSecurityFinding] = {}
        self._finding_history: List[EnhancedSecurityFinding] = []
        self._correlations: List[FindingCorrelation] = []
        
        # Configuration
        self.enable_deduplication = config_manager.get("security.findings.enable_deduplication", True)
        self.enable_correlation = config_manager.get("security.findings.enable_correlation", True)
        self.enable_false_positive_detection = config_manager.get("security.findings.enable_false_positive_detection", True)
        
        # Deduplication settings
        self.dedup_time_window_hours = config_manager.get("security.findings.dedup_time_window_hours", 24)
        self.dedup_similarity_threshold = config_manager.get("security.findings.dedup_similarity_threshold", 0.8)
        
        # False positive patterns
        self._false_positive_patterns = self._get_false_positive_patterns()
        
        # Risk scoring weights
        self._risk_scoring_weights = self._get_risk_scoring_weights()
    
    async def initialize(self) -> None:
        """Initialize the security finding manager."""
        if self._initialized:
            return
        
        self.logger.info("Initializing security finding manager")
        
        try:
            self._initialized = True
            self.logger.info("Security finding manager initialized successfully")
            
        except Exception as e:
            self.logger.error("Finding manager initialization failed", error=str(e))
            raise SecurityScanError(f"Finding manager initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up finding manager resources."""
        self.logger.info("Cleaning up security finding manager")
        self._findings.clear()
        self._finding_history.clear()
        self._correlations.clear()
        self._initialized = False
    
    async def process_findings(
        self,
        findings: List[SecurityFinding],
        context: Optional[Dict[str, Any]] = None
    ) -> List[EnhancedSecurityFinding]:
        """
        Process and enhance security findings.
        
        Args:
            findings: List of security findings to process
            context: Optional processing context
            
        Returns:
            List of enhanced security findings
        """
        if not self._initialized:
            await self.initialize()
        
        if not findings:
            return []
        
        context = context or {}
        enhanced_findings = []
        
        try:
            # Convert to enhanced findings
            for finding in findings:
                enhanced_finding = await self._create_enhanced_finding(finding, context)
                enhanced_findings.append(enhanced_finding)
            
            # Deduplicate findings
            if self.enable_deduplication:
                enhanced_findings = await self._deduplicate_findings(enhanced_findings)
            
            # Filter false positives
            if self.enable_false_positive_detection:
                enhanced_findings = await self._filter_false_positives(enhanced_findings)
            
            # Calculate risk scores
            for enhanced_finding in enhanced_findings:
                enhanced_finding.risk_score = await self._calculate_risk_score(enhanced_finding)
            
            # Correlate findings
            if self.enable_correlation:
                await self._correlate_findings(enhanced_findings)
            
            # Store findings
            for enhanced_finding in enhanced_findings:
                await self._store_finding(enhanced_finding)
            
            self.logger.info(
                "Findings processing completed",
                original_count=len(findings),
                processed_count=len(enhanced_findings)
            )
            
            return enhanced_findings
            
        except Exception as e:
            self.logger.error("Findings processing failed", error=str(e))
            raise SecurityScanError(f"Findings processing failed: {e}")
    
    async def filter_false_positives(
        self,
        findings: List[SecurityFinding]
    ) -> List[SecurityFinding]:
        """
        Filter out false positive findings.
        
        Args:
            findings: List of findings to filter
            
        Returns:
            List of findings with false positives removed
        """
        if not self.enable_false_positive_detection:
            return findings
        
        filtered_findings = []
        
        for finding in findings:
            if not await self._is_false_positive(finding):
                filtered_findings.append(finding)
            else:
                self.logger.debug(
                    "False positive filtered",
                    finding_id=finding.finding_id,
                    category=finding.category
                )
        
        return filtered_findings
    
    async def get_finding(self, finding_id: str) -> Optional[EnhancedSecurityFinding]:
        """Get a finding by ID."""
        return self._findings.get(finding_id)
    
    async def update_finding_status(
        self,
        finding_id: str,
        status: FindingStatus,
        notes: Optional[str] = None
    ) -> bool:
        """
        Update the status of a finding.
        
        Args:
            finding_id: ID of finding to update
            status: New status
            notes: Optional notes about the status change
            
        Returns:
            True if finding was updated
        """
        enhanced_finding = self._findings.get(finding_id)
        if not enhanced_finding:
            return False
        
        enhanced_finding.metadata.status = status
        enhanced_finding.metadata.last_seen = datetime.now()
        
        if notes:
            enhanced_finding.metadata.notes.append(f"{datetime.now().isoformat()}: {notes}")
        
        self.logger.info(
            "Finding status updated",
            finding_id=finding_id,
            new_status=status.value
        )
        
        return True
    
    async def get_findings_by_status(self, status: FindingStatus) -> List[EnhancedSecurityFinding]:
        """Get all findings with a specific status."""
        return [
            finding for finding in self._findings.values()
            if finding.metadata.status == status
        ]
    
    async def get_findings_by_severity(self, severity: SecuritySeverity) -> List[EnhancedSecurityFinding]:
        """Get all findings with a specific severity."""
        return [
            finding for finding in self._findings.values()
            if finding.finding.severity == severity.value
        ]
    
    async def get_high_risk_findings(self, risk_threshold: float = 7.0) -> List[EnhancedSecurityFinding]:
        """Get findings with high risk scores."""
        return [
            finding for finding in self._findings.values()
            if finding.risk_score >= risk_threshold
        ]
    
    async def get_correlated_findings(self, finding_id: str) -> List[EnhancedSecurityFinding]:
        """Get findings correlated with a specific finding."""
        related_ids = set()
        
        for correlation in self._correlations:
            if correlation.primary_finding_id == finding_id:
                related_ids.add(correlation.related_finding_id)
            elif correlation.related_finding_id == finding_id:
                related_ids.add(correlation.primary_finding_id)
        
        return [
            self._findings[finding_id] for finding_id in related_ids
            if finding_id in self._findings
        ]
    
    async def _create_enhanced_finding(
        self,
        finding: SecurityFinding,
        context: Dict[str, Any]
    ) -> EnhancedSecurityFinding:
        """Create an enhanced finding from a basic finding."""
        now = datetime.now()
        
        # Check if we've seen this finding before
        existing_finding = await self._find_similar_finding(finding)
        
        if existing_finding:
            # Update existing finding
            existing_finding.metadata.last_seen = now
            existing_finding.metadata.occurrence_count += 1
            return existing_finding
        else:
            # Create new enhanced finding
            metadata = FindingMetadata(
                first_seen=now,
                last_seen=now,
                occurrence_count=1,
                status=FindingStatus.NEW
            )
            
            # Set priority based on severity
            priority_map = {
                SecuritySeverity.LOW.value: FindingPriority.LOW,
                SecuritySeverity.MEDIUM.value: FindingPriority.MEDIUM,
                SecuritySeverity.HIGH.value: FindingPriority.HIGH,
                SecuritySeverity.CRITICAL.value: FindingPriority.CRITICAL
            }
            metadata.priority = priority_map.get(finding.severity, FindingPriority.MEDIUM)
            
            enhanced_finding = EnhancedSecurityFinding(
                finding=finding,
                metadata=metadata,
                context_data=context.copy()
            )
            
            return enhanced_finding
    
    async def _find_similar_finding(
        self,
        finding: SecurityFinding
    ) -> Optional[EnhancedSecurityFinding]:
        """Find a similar existing finding for deduplication."""
        if not self.enable_deduplication:
            return None
        
        # Create finding signature for comparison
        finding_signature = self._create_finding_signature(finding)
        
        # Look for similar findings within time window
        cutoff_time = datetime.now() - timedelta(hours=self.dedup_time_window_hours)
        
        for enhanced_finding in self._findings.values():
            if enhanced_finding.metadata.last_seen < cutoff_time:
                continue
            
            existing_signature = self._create_finding_signature(enhanced_finding.finding)
            similarity = self._calculate_signature_similarity(finding_signature, existing_signature)
            
            if similarity >= self.dedup_similarity_threshold:
                return enhanced_finding
        
        return None
    
    def _create_finding_signature(self, finding: SecurityFinding) -> str:
        """Create a signature for finding comparison."""
        # Create a hash based on key finding attributes
        signature_data = f"{finding.category}|{finding.severity}|{finding.pattern_matched or ''}|{finding.location}"
        return hashlib.md5(signature_data.encode()).hexdigest()
    
    def _calculate_signature_similarity(self, sig1: str, sig2: str) -> float:
        """Calculate similarity between two finding signatures."""
        if sig1 == sig2:
            return 1.0
        
        # Simple similarity calculation - in practice, this could be more sophisticated
        common_chars = sum(1 for a, b in zip(sig1, sig2) if a == b)
        return common_chars / max(len(sig1), len(sig2))
    
    async def _deduplicate_findings(
        self,
        findings: List[EnhancedSecurityFinding]
    ) -> List[EnhancedSecurityFinding]:
        """Deduplicate findings within the current batch."""
        if not findings:
            return findings
        
        unique_findings = []
        seen_signatures = set()
        
        for finding in findings:
            signature = self._create_finding_signature(finding.finding)
            
            if signature not in seen_signatures:
                seen_signatures.add(signature)
                unique_findings.append(finding)
            else:
                # Merge with existing finding
                for existing in unique_findings:
                    if self._create_finding_signature(existing.finding) == signature:
                        existing.metadata.occurrence_count += finding.metadata.occurrence_count
                        break
        
        self.logger.debug(
            "Findings deduplicated",
            original_count=len(findings),
            unique_count=len(unique_findings)
        )
        
        return unique_findings
    
    async def _filter_false_positives(
        self,
        findings: List[EnhancedSecurityFinding]
    ) -> List[EnhancedSecurityFinding]:
        """Filter false positives from enhanced findings."""
        filtered_findings = []
        
        for enhanced_finding in findings:
            if not await self._is_false_positive(enhanced_finding.finding):
                filtered_findings.append(enhanced_finding)
            else:
                enhanced_finding.metadata.status = FindingStatus.FALSE_POSITIVE
                self.logger.debug(
                    "False positive detected",
                    finding_id=enhanced_finding.finding.finding_id
                )
        
        return filtered_findings
    
    async def _is_false_positive(self, finding: SecurityFinding) -> bool:
        """Check if a finding is likely a false positive."""
        # Check against false positive patterns
        for pattern_type, patterns in self._false_positive_patterns.items():
            for pattern in patterns:
                if self._pattern_matches_finding(pattern, finding):
                    return True
        
        # Check confidence threshold
        if finding.confidence < 0.3:
            return True
        
        # Additional false positive logic could go here
        
        return False
    
    def _pattern_matches_finding(self, pattern: Dict[str, Any], finding: SecurityFinding) -> bool:
        """Check if a false positive pattern matches a finding."""
        # Check category
        if "category" in pattern and finding.category != pattern["category"]:
            return False
        
        # Check description pattern
        if "description_pattern" in pattern:
            import re
            if not re.search(pattern["description_pattern"], finding.description, re.IGNORECASE):
                return False
        
        # Check location pattern
        if "location_pattern" in pattern:
            import re
            if not re.search(pattern["location_pattern"], finding.location, re.IGNORECASE):
                return False
        
        return True
    
    async def _calculate_risk_score(self, enhanced_finding: EnhancedSecurityFinding) -> float:
        """Calculate risk score for a finding."""
        finding = enhanced_finding.finding
        metadata = enhanced_finding.metadata
        
        # Base score from severity
        severity_scores = {
            SecuritySeverity.LOW.value: 2.0,
            SecuritySeverity.MEDIUM.value: 5.0,
            SecuritySeverity.HIGH.value: 8.0,
            SecuritySeverity.CRITICAL.value: 10.0
        }
        
        base_score = severity_scores.get(finding.severity, 5.0)
        
        # Apply weights
        weights = self._risk_scoring_weights
        
        # Confidence factor
        confidence_factor = finding.confidence * weights["confidence"]
        
        # Occurrence factor
        occurrence_factor = min(metadata.occurrence_count * weights["occurrence"], weights["max_occurrence"])
        
        # Category factor
        category_factor = weights["categories"].get(finding.category, 1.0)
        
        # Calculate final score
        risk_score = base_score * confidence_factor * category_factor + occurrence_factor
        
        # Normalize to 0-10 scale
        risk_score = min(10.0, max(0.0, risk_score))
        
        return round(risk_score, 2)
    
    async def _correlate_findings(self, findings: List[EnhancedSecurityFinding]) -> None:
        """Correlate findings to identify relationships."""
        if not self.enable_correlation or len(findings) < 2:
            return
        
        for i, finding1 in enumerate(findings):
            for j, finding2 in enumerate(findings[i+1:], i+1):
                correlation = await self._analyze_finding_correlation(finding1, finding2)
                
                if correlation and correlation.correlation_strength >= 0.5:
                    self._correlations.append(correlation)
                    
                    # Update finding metadata
                    finding1.metadata.related_findings.append(finding2.finding.finding_id)
                    finding2.metadata.related_findings.append(finding1.finding.finding_id)
    
    async def _analyze_finding_correlation(
        self,
        finding1: EnhancedSecurityFinding,
        finding2: EnhancedSecurityFinding
    ) -> Optional[FindingCorrelation]:
        """Analyze correlation between two findings."""
        f1, f2 = finding1.finding, finding2.finding
        
        correlation_strength = 0.0
        correlation_reasons = []
        
        # Same category correlation
        if f1.category == f2.category:
            correlation_strength += 0.3
            correlation_reasons.append("same_category")
        
        # Same location correlation
        if f1.location == f2.location:
            correlation_strength += 0.4
            correlation_reasons.append("same_location")
        
        # Similar pattern correlation
        if f1.pattern_matched and f2.pattern_matched:
            if f1.pattern_matched == f2.pattern_matched:
                correlation_strength += 0.5
                correlation_reasons.append("same_pattern")
        
        # Severity correlation
        if f1.severity == f2.severity:
            correlation_strength += 0.2
            correlation_reasons.append("same_severity")
        
        if correlation_strength >= 0.5:
            return FindingCorrelation(
                primary_finding_id=f1.finding_id,
                related_finding_id=f2.finding_id,
                correlation_type="similarity",
                correlation_strength=correlation_strength,
                correlation_reason=", ".join(correlation_reasons)
            )
        
        return None
    
    async def _store_finding(self, enhanced_finding: EnhancedSecurityFinding) -> None:
        """Store an enhanced finding."""
        finding_id = enhanced_finding.finding.finding_id
        self._findings[finding_id] = enhanced_finding
        
        # Add to history
        self._finding_history.append(enhanced_finding)
        
        # Limit history size
        max_history = self.config.get("security.findings.max_history_size", 10000)
        if len(self._finding_history) > max_history:
            self._finding_history = self._finding_history[-max_history:]
    
    def _get_false_positive_patterns(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get false positive detection patterns."""
        return {
            "test_data": [
                {
                    "category": "credentials",
                    "description_pattern": r"(?i)(test|example|sample|demo|placeholder)"
                },
                {
                    "category": "credentials",
                    "location_pattern": r"(?i)(test|example|sample|demo)"
                }
            ],
            "documentation": [
                {
                    "description_pattern": r"(?i)(documentation|readme|help|guide)"
                },
                {
                    "location_pattern": r"(?i)(doc|readme|help|example)"
                }
            ],
            "low_confidence": [
                {
                    "confidence_threshold": 0.3
                }
            ]
        }
    
    def _get_risk_scoring_weights(self) -> Dict[str, Any]:
        """Get risk scoring weights."""
        return {
            "confidence": 1.0,
            "occurrence": 0.1,
            "max_occurrence": 2.0,
            "categories": {
                "credentials": 1.5,
                "connection_security": 1.2,
                "m_code_security": 1.1,
                "data_privacy": 1.3,
                "privacy_compliance": 1.2
            }
        }
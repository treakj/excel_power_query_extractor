"""
Anomaly detection for Power Query security scanning.

This module provides machine learning-based anomaly detection to identify
unusual patterns, behaviors, and potential security threats in Power Query
connections and M code that may not be caught by traditional rule-based scanning.
"""

import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple

import structlog

from ..core.exceptions import SecurityScanError
from ..core.models import PowerQueryConnection, MCodeAST, SecurityFinding, SecuritySeverity
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger


logger = get_logger(__name__)


class AnomalyType(str, Enum):
    """Types of anomalies that can be detected."""
    STATISTICAL = "statistical"
    BEHAVIORAL = "behavioral"
    PATTERN = "pattern"
    TEMPORAL = "temporal"
    STRUCTURAL = "structural"


class AnomalySeverity(str, Enum):
    """Severity levels for anomalies."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class AnomalyFeature:
    """Represents a feature used for anomaly detection."""
    name: str
    value: float
    weight: float = 1.0
    description: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AnomalyResult:
    """Result of anomaly detection."""
    anomaly_id: str
    anomaly_type: AnomalyType
    severity: AnomalySeverity
    confidence: float
    description: str
    features: List[AnomalyFeature] = field(default_factory=list)
    baseline_data: Dict[str, Any] = field(default_factory=dict)
    detected_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BaselineProfile:
    """Baseline profile for anomaly detection."""
    profile_id: str
    created_at: datetime
    updated_at: datetime
    sample_count: int
    features: Dict[str, Dict[str, float]] = field(default_factory=dict)  # feature_name -> {mean, std, min, max}
    patterns: Dict[str, int] = field(default_factory=dict)  # pattern -> count
    metadata: Dict[str, Any] = field(default_factory=dict)


class AnomalyDetector:
    """
    Machine learning-based anomaly detector for Power Query security.
    
    Provides anomaly detection for:
    - Unusual connection patterns
    - Abnormal M code structures
    - Statistical outliers in security metrics
    - Behavioral anomalies in data access patterns
    - Temporal anomalies in usage patterns
    - Structural anomalies in query complexity
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize anomaly detector.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.logger = get_logger(__name__)
        self._initialized = False
        
        # Baseline profiles
        self._baseline_profiles: Dict[str, BaselineProfile] = {}
        
        # Configuration
        self.enable_statistical_detection = config_manager.get("security.anomaly.enable_statistical", True)
        self.enable_behavioral_detection = config_manager.get("security.anomaly.enable_behavioral", True)
        self.enable_pattern_detection = config_manager.get("security.anomaly.enable_pattern", True)
        self.enable_temporal_detection = config_manager.get("security.anomaly.enable_temporal", True)
        
        # Detection thresholds
        self.statistical_threshold = config_manager.get("security.anomaly.statistical_threshold", 2.0)
        self.behavioral_threshold = config_manager.get("security.anomaly.behavioral_threshold", 0.8)
        self.pattern_threshold = config_manager.get("security.anomaly.pattern_threshold", 0.7)
        self.temporal_threshold = config_manager.get("security.anomaly.temporal_threshold", 0.9)
        
        # Baseline settings
        self.baseline_window_days = config_manager.get("security.anomaly.baseline_window_days", 30)
        self.min_baseline_samples = config_manager.get("security.anomaly.min_baseline_samples", 10)
        self.update_baseline_frequency = config_manager.get("security.anomaly.update_baseline_frequency", 24)  # hours
        
        # Feature weights
        self._feature_weights = self._get_feature_weights()
    
    async def initialize(self) -> None:
        """Initialize the anomaly detector."""
        if self._initialized:
            return
        
        self.logger.info("Initializing anomaly detector")
        
        try:
            # Load existing baseline profiles
            await self._load_baseline_profiles()
            
            self._initialized = True
            self.logger.info(
                "Anomaly detector initialized",
                baseline_profiles=len(self._baseline_profiles),
                enabled_detectors=[
                    "statistical" if self.enable_statistical_detection else None,
                    "behavioral" if self.enable_behavioral_detection else None,
                    "pattern" if self.enable_pattern_detection else None,
                    "temporal" if self.enable_temporal_detection else None
                ]
            )
            
        except Exception as e:
            self.logger.error("Anomaly detector initialization failed", error=str(e))
            raise SecurityScanError(f"Anomaly detector initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up anomaly detector resources."""
        self.logger.info("Cleaning up anomaly detector")
        
        # Save baseline profiles before cleanup
        await self._save_baseline_profiles()
        
        self._baseline_profiles.clear()
        self._initialized = False
    
    async def detect_anomalies(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        context: Optional[Dict[str, Any]] = None
    ) -> List[AnomalyResult]:
        """
        Detect anomalies in connections and M code.
        
        Args:
            connections: List of Power Query connections
            parsed_code: List of parsed M code
            context: Optional detection context
            
        Returns:
            List of detected anomalies
        """
        if not self._initialized:
            await self.initialize()
        
        anomalies = []
        context = context or {}
        
        try:
            # Extract features from connections and code
            features = await self._extract_features(connections, parsed_code)
            
            # Statistical anomaly detection
            if self.enable_statistical_detection:
                statistical_anomalies = await self._detect_statistical_anomalies(features, context)
                anomalies.extend(statistical_anomalies)
            
            # Behavioral anomaly detection
            if self.enable_behavioral_detection:
                behavioral_anomalies = await self._detect_behavioral_anomalies(connections, parsed_code, context)
                anomalies.extend(behavioral_anomalies)
            
            # Pattern anomaly detection
            if self.enable_pattern_detection:
                pattern_anomalies = await self._detect_pattern_anomalies(connections, parsed_code, context)
                anomalies.extend(pattern_anomalies)
            
            # Temporal anomaly detection
            if self.enable_temporal_detection:
                temporal_anomalies = await self._detect_temporal_anomalies(connections, parsed_code, context)
                anomalies.extend(temporal_anomalies)
            
            # Update baseline profiles with new data
            await self._update_baseline_profiles(features, connections, parsed_code)
            
            self.logger.info(
                "Anomaly detection completed",
                total_anomalies=len(anomalies),
                connections_analyzed=len(connections),
                code_analyzed=len(parsed_code)
            )
            
            return anomalies
            
        except Exception as e:
            self.logger.error("Anomaly detection failed", error=str(e))
            raise SecurityScanError(f"Anomaly detection failed: {e}")
    
    async def _extract_features(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> List[AnomalyFeature]:
        """Extract features for anomaly detection."""
        features = []
        
        # Connection-based features
        if connections:
            # Connection count
            features.append(AnomalyFeature(
                name="connection_count",
                value=float(len(connections)),
                description="Total number of connections"
            ))
            
            # Connection types distribution
            connection_types = Counter(conn.connection_type for conn in connections)
            for conn_type, count in connection_types.items():
                features.append(AnomalyFeature(
                    name=f"connection_type_{conn_type}",
                    value=float(count),
                    description=f"Count of {conn_type} connections"
                ))
            
            # Average connection name length
            if connections:
                avg_name_length = statistics.mean(len(conn.name) for conn in connections)
                features.append(AnomalyFeature(
                    name="avg_connection_name_length",
                    value=avg_name_length,
                    description="Average connection name length"
                ))
        
        # M code-based features
        if parsed_code:
            # Code complexity metrics
            total_functions = sum(len(ast.functions_used) for ast in parsed_code)
            total_variables = sum(len(ast.variables) for ast in parsed_code)
            total_steps = sum(len(ast.steps) for ast in parsed_code)
            
            features.extend([
                AnomalyFeature(
                    name="total_functions_used",
                    value=float(total_functions),
                    description="Total number of functions used"
                ),
                AnomalyFeature(
                    name="total_variables",
                    value=float(total_variables),
                    description="Total number of variables"
                ),
                AnomalyFeature(
                    name="total_steps",
                    value=float(total_steps),
                    description="Total number of processing steps"
                )
            ])
            
            # Average code length
            if parsed_code:
                avg_code_length = statistics.mean(len(ast.raw_code) for ast in parsed_code)
                features.append(AnomalyFeature(
                    name="avg_code_length",
                    value=avg_code_length,
                    description="Average M code length"
                ))
            
            # Function usage patterns
            all_functions = []
            for ast in parsed_code:
                all_functions.extend(ast.functions_used)
            
            function_counts = Counter(all_functions)
            for func, count in function_counts.most_common(10):  # Top 10 functions
                features.append(AnomalyFeature(
                    name=f"function_usage_{func}",
                    value=float(count),
                    description=f"Usage count of {func} function"
                ))
        
        return features
    
    async def _detect_statistical_anomalies(
        self,
        features: List[AnomalyFeature],
        context: Dict[str, Any]
    ) -> List[AnomalyResult]:
        """Detect statistical anomalies using z-score analysis."""
        anomalies = []
        
        # Get baseline profile
        baseline = self._get_or_create_baseline_profile("statistical")
        
        if baseline.sample_count < self.min_baseline_samples:
            self.logger.debug("Insufficient baseline samples for statistical detection")
            return anomalies
        
        for feature in features:
            if feature.name in baseline.features:
                baseline_stats = baseline.features[feature.name]
                mean = baseline_stats["mean"]
                std = baseline_stats["std"]
                
                if std > 0:  # Avoid division by zero
                    z_score = abs((feature.value - mean) / std)
                    
                    if z_score > self.statistical_threshold:
                        severity = self._calculate_anomaly_severity(z_score, self.statistical_threshold)
                        confidence = min(0.95, z_score / (self.statistical_threshold * 2))
                        
                        anomaly = AnomalyResult(
                            anomaly_id=f"stat_{feature.name}_{int(datetime.now().timestamp())}",
                            anomaly_type=AnomalyType.STATISTICAL,
                            severity=severity,
                            confidence=confidence,
                            description=f"Statistical anomaly in {feature.name}: value {feature.value:.2f} deviates from baseline (mean: {mean:.2f}, std: {std:.2f})",
                            features=[feature],
                            baseline_data={
                                "mean": mean,
                                "std": std,
                                "z_score": z_score
                            },
                            metadata={
                                "threshold": self.statistical_threshold,
                                "baseline_samples": baseline.sample_count
                            }
                        )
                        
                        anomalies.append(anomaly)
        
        return anomalies
    
    async def _detect_behavioral_anomalies(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        context: Dict[str, Any]
    ) -> List[AnomalyResult]:
        """Detect behavioral anomalies in usage patterns."""
        anomalies = []
        
        # Analyze connection patterns
        connection_patterns = self._analyze_connection_patterns(connections)
        
        # Analyze code patterns
        code_patterns = self._analyze_code_patterns(parsed_code)
        
        # Compare with baseline behavioral patterns
        baseline = self._get_or_create_baseline_profile("behavioral")
        
        # Check for unusual connection behaviors
        for pattern_name, pattern_value in connection_patterns.items():
            if pattern_name in baseline.patterns:
                baseline_frequency = baseline.patterns[pattern_name] / baseline.sample_count
                current_frequency = pattern_value
                
                deviation = abs(current_frequency - baseline_frequency)
                
                if deviation > self.behavioral_threshold:
                    severity = self._calculate_anomaly_severity(deviation, self.behavioral_threshold)
                    confidence = min(0.9, deviation / self.behavioral_threshold)
                    
                    anomaly = AnomalyResult(
                        anomaly_id=f"behav_{pattern_name}_{int(datetime.now().timestamp())}",
                        anomaly_type=AnomalyType.BEHAVIORAL,
                        severity=severity,
                        confidence=confidence,
                        description=f"Behavioral anomaly in {pattern_name}: frequency {current_frequency:.2f} deviates from baseline {baseline_frequency:.2f}",
                        baseline_data={
                            "baseline_frequency": baseline_frequency,
                            "current_frequency": current_frequency,
                            "deviation": deviation
                        },
                        metadata={
                            "pattern_type": "connection",
                            "threshold": self.behavioral_threshold
                        }
                    )
                    
                    anomalies.append(anomaly)
        
        return anomalies
    
    async def _detect_pattern_anomalies(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        context: Dict[str, Any]
    ) -> List[AnomalyResult]:
        """Detect pattern-based anomalies."""
        anomalies = []
        
        # Detect unusual M code patterns
        for ast in parsed_code:
            code_signature = self._generate_code_signature(ast)
            
            # Check if this is an unusual code pattern
            if self._is_unusual_pattern(code_signature):
                anomaly = AnomalyResult(
                    anomaly_id=f"pattern_{ast.connection_id}_{int(datetime.now().timestamp())}",
                    anomaly_type=AnomalyType.PATTERN,
                    severity=AnomalySeverity.MEDIUM,
                    confidence=0.7,
                    description=f"Unusual M code pattern detected in {ast.connection_id}",
                    metadata={
                        "code_signature": code_signature,
                        "connection_id": ast.connection_id
                    }
                )
                
                anomalies.append(anomaly)
        
        # Detect unusual connection patterns
        for connection in connections:
            conn_signature = self._generate_connection_signature(connection)
            
            if self._is_unusual_pattern(conn_signature):
                anomaly = AnomalyResult(
                    anomaly_id=f"pattern_{connection.connection_id}_{int(datetime.now().timestamp())}",
                    anomaly_type=AnomalyType.PATTERN,
                    severity=AnomalySeverity.MEDIUM,
                    confidence=0.7,
                    description=f"Unusual connection pattern detected in {connection.name}",
                    metadata={
                        "connection_signature": conn_signature,
                        "connection_id": connection.connection_id
                    }
                )
                
                anomalies.append(anomaly)
        
        return anomalies
    
    async def _detect_temporal_anomalies(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        context: Dict[str, Any]
    ) -> List[AnomalyResult]:
        """Detect temporal anomalies in timing patterns."""
        anomalies = []
        
        # This is a simplified implementation
        # In practice, this would analyze timing patterns, refresh schedules, etc.
        
        current_hour = datetime.now().hour
        
        # Check if analysis is happening at unusual times
        if current_hour < 6 or current_hour > 22:  # Outside normal business hours
            anomaly = AnomalyResult(
                anomaly_id=f"temporal_unusual_time_{int(datetime.now().timestamp())}",
                anomaly_type=AnomalyType.TEMPORAL,
                severity=AnomalySeverity.LOW,
                confidence=0.6,
                description=f"Analysis performed at unusual time: {current_hour}:00",
                metadata={
                    "analysis_hour": current_hour,
                    "unusual_time": True
                }
            )
            
            anomalies.append(anomaly)
        
        return anomalies
    
    def _analyze_connection_patterns(self, connections: List[PowerQueryConnection]) -> Dict[str, float]:
        """Analyze patterns in connections."""
        patterns = {}
        
        if not connections:
            return patterns
        
        # Connection type distribution
        type_counts = Counter(conn.connection_type for conn in connections)
        total_connections = len(connections)
        
        for conn_type, count in type_counts.items():
            patterns[f"connection_type_{conn_type}_frequency"] = count / total_connections
        
        # Average name length
        avg_name_length = statistics.mean(len(conn.name) for conn in connections)
        patterns["avg_connection_name_length"] = avg_name_length
        
        # Connections with descriptions ratio
        with_descriptions = sum(1 for conn in connections if conn.description)
        patterns["connections_with_descriptions_ratio"] = with_descriptions / total_connections
        
        return patterns
    
    def _analyze_code_patterns(self, parsed_code: List[MCodeAST]) -> Dict[str, float]:
        """Analyze patterns in M code."""
        patterns = {}
        
        if not parsed_code:
            return patterns
        
        total_code = len(parsed_code)
        
        # Average complexity metrics
        avg_functions = statistics.mean(len(ast.functions_used) for ast in parsed_code)
        avg_variables = statistics.mean(len(ast.variables) for ast in parsed_code)
        avg_steps = statistics.mean(len(ast.steps) for ast in parsed_code)
        
        patterns.update({
            "avg_functions_per_query": avg_functions,
            "avg_variables_per_query": avg_variables,
            "avg_steps_per_query": avg_steps
        })
        
        # Function usage patterns
        all_functions = []
        for ast in parsed_code:
            all_functions.extend(ast.functions_used)
        
        if all_functions:
            function_counts = Counter(all_functions)
            total_function_usage = sum(function_counts.values())
            
            # Top function usage frequencies
            for func, count in function_counts.most_common(5):
                patterns[f"function_{func}_frequency"] = count / total_function_usage
        
        return patterns
    
    def _generate_code_signature(self, ast: MCodeAST) -> str:
        """Generate a signature for M code."""
        # Create a signature based on code structure
        signature_data = {
            "function_count": len(ast.functions_used),
            "variable_count": len(ast.variables),
            "step_count": len(ast.steps),
            "code_length": len(ast.raw_code),
            "functions": sorted(ast.functions_used)[:10],  # Top 10 functions
            "data_sources": sorted(ast.data_sources)
        }
        
        signature_str = json.dumps(signature_data, sort_keys=True)
        return hashlib.md5(signature_str.encode()).hexdigest()
    
    def _generate_connection_signature(self, connection: PowerQueryConnection) -> str:
        """Generate a signature for a connection."""
        signature_data = {
            "connection_type": connection.connection_type,
            "has_description": bool(connection.description),
            "name_length": len(connection.name),
            "source_info_keys": sorted(connection.source_info.keys()) if connection.source_info else [],
            "has_m_code": bool(connection.m_code_raw)
        }
        
        signature_str = json.dumps(signature_data, sort_keys=True)
        return hashlib.md5(signature_str.encode()).hexdigest()
    
    def _is_unusual_pattern(self, signature: str) -> bool:
        """Check if a signature represents an unusual pattern."""
        # This is a simplified implementation
        # In practice, this would compare against known patterns
        
        baseline = self._get_or_create_baseline_profile("patterns")
        
        if signature in baseline.patterns:
            # Known pattern
            return False
        
        # Unknown pattern - could be unusual
        return baseline.sample_count > self.min_baseline_samples
    
    def _calculate_anomaly_severity(self, score: float, threshold: float) -> AnomalySeverity:
        """Calculate anomaly severity based on score."""
        if score > threshold * 3:
            return AnomalySeverity.CRITICAL
        elif score > threshold * 2:
            return AnomalySeverity.HIGH
        elif score > threshold * 1.5:
            return AnomalySeverity.MEDIUM
        else:
            return AnomalySeverity.LOW
    
    def _get_or_create_baseline_profile(self, profile_type: str) -> BaselineProfile:
        """Get or create a baseline profile."""
        if profile_type not in self._baseline_profiles:
            self._baseline_profiles[profile_type] = BaselineProfile(
                profile_id=profile_type,
                created_at=datetime.now(),
                updated_at=datetime.now(),
                sample_count=0
            )
        
        return self._baseline_profiles[profile_type]
    
    async def _update_baseline_profiles(
        self,
        features: List[AnomalyFeature],
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> None:
        """Update baseline profiles with new data."""
        # Update statistical baseline
        statistical_baseline = self._get_or_create_baseline_profile("statistical")
        
        for feature in features:
            if feature.name not in statistical_baseline.features:
                statistical_baseline.features[feature.name] = {
                    "mean": feature.value,
                    "std": 0.0,
                    "min": feature.value,
                    "max": feature.value,
                    "values": [feature.value]
                }
            else:
                stats = statistical_baseline.features[feature.name]
                values = stats.get("values", [])
                values.append(feature.value)
                
                # Keep only recent values
                if len(values) > 1000:
                    values = values[-1000:]
                
                stats["values"] = values
                stats["mean"] = statistics.mean(values)
                stats["std"] = statistics.stdev(values) if len(values) > 1 else 0.0
                stats["min"] = min(values)
                stats["max"] = max(values)
        
        statistical_baseline.sample_count += 1
        statistical_baseline.updated_at = datetime.now()
        
        # Update behavioral baseline
        behavioral_baseline = self._get_or_create_baseline_profile("behavioral")
        
        connection_patterns = self._analyze_connection_patterns(connections)
        code_patterns = self._analyze_code_patterns(parsed_code)
        
        all_patterns = {**connection_patterns, **code_patterns}
        
        for pattern_name, pattern_value in all_patterns.items():
            if pattern_name not in behavioral_baseline.patterns:
                behavioral_baseline.patterns[pattern_name] = 0
            
            behavioral_baseline.patterns[pattern_name] += 1
        
        behavioral_baseline.sample_count += 1
        behavioral_baseline.updated_at = datetime.now()
        
        # Update pattern baseline
        pattern_baseline = self._get_or_create_baseline_profile("patterns")
        
        for connection in connections:
            signature = self._generate_connection_signature(connection)
            pattern_baseline.patterns[signature] = pattern_baseline.patterns.get(signature, 0) + 1
        
        for ast in parsed_code:
            signature = self._generate_code_signature(ast)
            pattern_baseline.patterns[signature] = pattern_baseline.patterns.get(signature, 0) + 1
        
        pattern_baseline.sample_count += 1
        pattern_baseline.updated_at = datetime.now()
    
    async def _load_baseline_profiles(self) -> None:
        """Load baseline profiles from storage."""
        # This is a placeholder implementation
        # In practice, this would load from persistent storage
        self.logger.debug("Loading baseline profiles from storage")
    
    async def _save_baseline_profiles(self) -> None:
        """Save baseline profiles to storage."""
        # This is a placeholder implementation
        # In practice, this would save to persistent storage
        self.logger.debug("Saving baseline profiles to storage")
    
    def _get_feature_weights(self) -> Dict[str, float]:
        """Get feature weights for anomaly detection."""
        return {
            "connection_count": 1.0,
            "avg_connection_name_length": 0.5,
            "total_functions_used": 1.2,
            "total_variables": 1.0,
            "total_steps": 1.1,
            "avg_code_length": 0.8,
            "function_usage": 1.3,
            "connection_type_frequency": 0.9
        }
"""
Code quality analyzer for M language code in Power Query.

This module provides comprehensive code quality analysis for M language code,
including complexity metrics, maintainability assessment, performance analysis,
and best practice compliance checking.
"""

import re
import math
from typing import Dict, List, Set, Tuple, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

import structlog

from ..core.exceptions import ParsingError
from ..core.models import MCodeAST, PowerQueryConnection
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from ..parsers.m_function_library import get_function_performance_impact, has_security_considerations, PerformanceImpact


logger = get_logger(__name__)


class QualityIssueType(str, Enum):
    """Types of code quality issues."""
    COMPLEXITY = "complexity"
    PERFORMANCE = "performance"
    MAINTAINABILITY = "maintainability"
    SECURITY = "security"
    BEST_PRACTICE = "best_practice"
    NAMING = "naming"
    DOCUMENTATION = "documentation"


class QualitySeverity(str, Enum):
    """Severity levels for quality issues."""
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class QualityIssue:
    """Represents a code quality issue."""
    issue_type: QualityIssueType
    severity: QualitySeverity
    title: str
    description: str
    location: Dict[str, Any]
    suggestion: str
    metric_value: Optional[float] = None
    threshold: Optional[float] = None


@dataclass
class QualityMetrics:
    """Code quality metrics for M language code."""
    # Complexity metrics
    cyclomatic_complexity: float = 0.0
    cognitive_complexity: float = 0.0
    nesting_depth: int = 0
    function_count: int = 0
    variable_count: int = 0
    
    # Size metrics
    lines_of_code: int = 0
    logical_lines: int = 0
    comment_lines: int = 0
    blank_lines: int = 0
    
    # Maintainability metrics
    maintainability_index: float = 0.0
    code_duplication: float = 0.0
    naming_consistency: float = 0.0
    
    # Performance metrics
    performance_score: float = 0.0
    high_impact_functions: int = 0
    buffer_usage: int = 0
    
    # Security metrics
    security_score: float = 0.0
    security_issues: int = 0
    external_connections: int = 0
    
    # Best practice metrics
    best_practice_score: float = 0.0
    documentation_coverage: float = 0.0
    error_handling_coverage: float = 0.0
    
    # Overall quality score (0-100)
    overall_quality_score: float = 0.0


class QualityAnalyzer:
    """
    Analyzer for M language code quality.
    
    Provides comprehensive quality analysis including:
    - Complexity scoring based on nested operations
    - Performance bottleneck identification
    - Best practice compliance checking
    - Code maintainability metrics
    - Security pattern detection
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize quality analyzer.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        
        # Quality thresholds (configurable)
        self.thresholds = {
            'cyclomatic_complexity': 10.0,
            'cognitive_complexity': 15.0,
            'nesting_depth': 4,
            'function_count': 20,
            'lines_of_code': 200,
            'maintainability_index': 70.0,
            'performance_score': 70.0,
            'security_score': 80.0,
            'best_practice_score': 80.0
        }
        
        # Patterns for various quality checks
        self._complexity_patterns = {
            'if_statements': re.compile(r'\bif\b', re.IGNORECASE),
            'try_statements': re.compile(r'\btry\b', re.IGNORECASE),
            'logical_operators': re.compile(r'\b(and|or)\b', re.IGNORECASE),
            'nested_functions': re.compile(r'\w+\s*\([^)]*\w+\s*\([^)]*\)', re.MULTILINE),
        }
        
        self._performance_patterns = {
            'buffer_usage': re.compile(r'Table\.Buffer\s*\(', re.IGNORECASE),
            'join_operations': re.compile(r'Table\.(Join|NestedJoin)\s*\(', re.IGNORECASE),
            'group_operations': re.compile(r'Table\.Group\s*\(', re.IGNORECASE),
            'pivot_operations': re.compile(r'Table\.(Pivot|Unpivot)\s*\(', re.IGNORECASE),
        }
        
        self._security_patterns = {
            'hardcoded_credentials': re.compile(r'(password|pwd|secret|key)\s*=\s*"[^"]*"', re.IGNORECASE),
            'web_connections': re.compile(r'Web\.Contents\s*\(', re.IGNORECASE),
            'database_connections': re.compile(r'(Sql|Oracle|MySql|PostgreSQL)\.Database\s*\(', re.IGNORECASE),
            'file_access': re.compile(r'(File|Folder)\.Contents\s*\(', re.IGNORECASE),
        }
        
        self._best_practice_patterns = {
            'error_handling': re.compile(r'\btry\b.*?\botherwise\b', re.IGNORECASE | re.DOTALL),
            'comments': re.compile(r'//.*$|/\*.*?\*/', re.MULTILINE | re.DOTALL),
            'meaningful_names': re.compile(r'\b[A-Za-z_][A-Za-z0-9_]{2,}\b'),
            'magic_numbers': re.compile(r'\b\d{2,}\b'),
        }
        
        # Naming conventions
        self._naming_patterns = {
            'camel_case': re.compile(r'^[a-z][a-zA-Z0-9]*$'),
            'pascal_case': re.compile(r'^[A-Z][a-zA-Z0-9]*$'),
            'snake_case': re.compile(r'^[a-z][a-z0-9_]*$'),
            'screaming_snake': re.compile(r'^[A-Z][A-Z0-9_]*$'),
        }
    
    async def initialize(self) -> None:
        """Initialize the quality analyzer."""
        if self._initialized:
            return
        
        logger.info("Initializing quality analyzer")
        
        try:
            # Load configuration overrides if available
            if hasattr(self.config, 'quality_thresholds'):
                self.thresholds.update(self.config.quality_thresholds)
            
            self._initialized = True
            logger.info("Quality analyzer initialized successfully")
            
        except Exception as e:
            logger.error("Quality analyzer initialization failed", error=str(e))
            raise ParsingError(f"Quality analyzer initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up analyzer resources."""
        logger.info("Cleaning up quality analyzer")
        self._initialized = False
    
    async def analyze_quality(
        self, 
        ast: MCodeAST, 
        connection: PowerQueryConnection
    ) -> Tuple[QualityMetrics, List[QualityIssue]]:
        """
        Analyze code quality for M language code.
        
        Args:
            ast: Parsed M code AST
            connection: Power Query connection information
            
        Returns:
            Tuple of quality metrics and list of quality issues
            
        Raises:
            ParsingError: If analysis fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Analyzing code quality", connection_id=ast.connection_id)
        
        try:
            metrics = QualityMetrics()
            issues = []
            
            # Analyze different aspects of code quality
            self._analyze_complexity(ast, metrics, issues)
            self._analyze_size_metrics(ast, metrics, issues)
            self._analyze_maintainability(ast, metrics, issues)
            self._analyze_performance(ast, metrics, issues)
            self._analyze_security(ast, metrics, issues)
            self._analyze_best_practices(ast, metrics, issues)
            self._analyze_naming_conventions(ast, metrics, issues)
            self._analyze_documentation(ast, metrics, issues)
            
            # Calculate overall quality score
            metrics.overall_quality_score = self._calculate_overall_score(metrics)
            
            logger.debug(
                "Quality analysis completed",
                connection_id=ast.connection_id,
                overall_score=metrics.overall_quality_score,
                issue_count=len(issues),
                critical_issues=len([i for i in issues if i.severity == QualitySeverity.CRITICAL])
            )
            
            return metrics, issues
            
        except Exception as e:
            logger.error("Quality analysis failed", connection_id=ast.connection_id, error=str(e))
            raise ParsingError(f"Quality analysis failed: {e}")
    
    def _analyze_complexity(self, ast: MCodeAST, metrics: QualityMetrics, issues: List[QualityIssue]) -> None:
        """Analyze code complexity metrics."""
        code = ast.raw_code
        
        # Cyclomatic complexity
        complexity_score = 1  # Base complexity
        
        # Count decision points
        if_count = len(self._complexity_patterns['if_statements'].findall(code))
        try_count = len(self._complexity_patterns['try_statements'].findall(code))
        logical_count = len(self._complexity_patterns['logical_operators'].findall(code))
        
        complexity_score += if_count + try_count + logical_count
        metrics.cyclomatic_complexity = complexity_score
        
        # Cognitive complexity (more sophisticated measure)
        cognitive_score = self._calculate_cognitive_complexity(code)
        metrics.cognitive_complexity = cognitive_score
        
        # Nesting depth
        nesting_depth = self._calculate_nesting_depth(code)
        metrics.nesting_depth = nesting_depth
        
        # Function and variable counts
        metrics.function_count = len(ast.functions_used)
        metrics.variable_count = len(ast.variables)
        
        # Check thresholds and create issues
        if complexity_score > self.thresholds['cyclomatic_complexity']:
            issues.append(QualityIssue(
                issue_type=QualityIssueType.COMPLEXITY,
                severity=QualitySeverity.HIGH if complexity_score > 20 else QualitySeverity.MEDIUM,
                title="High Cyclomatic Complexity",
                description=f"Cyclomatic complexity is {complexity_score}, which exceeds the threshold of {self.thresholds['cyclomatic_complexity']}",
                location={'type': 'overall'},
                suggestion="Consider breaking down complex logic into smaller, more manageable functions",
                metric_value=complexity_score,
                threshold=self.thresholds['cyclomatic_complexity']
            ))
        
        if cognitive_score > self.thresholds['cognitive_complexity']:
            issues.append(QualityIssue(
                issue_type=QualityIssueType.COMPLEXITY,
                severity=QualitySeverity.HIGH,
                title="High Cognitive Complexity",
                description=f"Cognitive complexity is {cognitive_score}, making the code hard to understand",
                location={'type': 'overall'},
                suggestion="Simplify nested conditions and reduce the number of decision points",
                metric_value=cognitive_score,
                threshold=self.thresholds['cognitive_complexity']
            ))
        
        if nesting_depth > self.thresholds['nesting_depth']:
            issues.append(QualityIssue(
                issue_type=QualityIssueType.COMPLEXITY,
                severity=QualitySeverity.MEDIUM,
                title="Deep Nesting",
                description=f"Maximum nesting depth is {nesting_depth}, which may impact readability",
                location={'type': 'overall'},
                suggestion="Consider extracting nested logic into separate functions or using early returns",
                metric_value=nesting_depth,
                threshold=self.thresholds['nesting_depth']
            ))
    
    def _calculate_cognitive_complexity(self, code: str) -> float:
        """Calculate cognitive complexity score."""
        score = 0.0
        
        # Nested structures increase complexity exponentially
        nesting_level = 0
        
        for line in code.split('\n'):
            line = line.strip().lower()
            
            # Increase nesting for control structures
            if any(keyword in line for keyword in ['if', 'try', 'let']):
                nesting_level += 1
                score += nesting_level
            
            # Logical operators add complexity
            if 'and' in line or 'or' in line:
                score += 1
            
            # Decrease nesting (simplified)
            if line.startswith('in ') or line == 'otherwise':
                nesting_level = max(0, nesting_level - 1)
        
        return score
    
    def _calculate_nesting_depth(self, code: str) -> int:
        """Calculate maximum nesting depth."""
        max_depth = 0
        current_depth = 0
        
        for char in code:
            if char in '([{':
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif char in ')]}':
                current_depth = max(0, current_depth - 1)
        
        return max_depth
    
    def _analyze_size_metrics(self, ast: MCodeAST, metrics: QualityMetrics, issues: List[QualityIssue]) -> None:
        """Analyze code size metrics."""
        lines = ast.raw_code.split('\n')
        
        metrics.lines_of_code = len(lines)
        metrics.blank_lines = len([line for line in lines if not line.strip()])
        metrics.comment_lines = len([line for line in lines if line.strip().startswith('//')])
        metrics.logical_lines = metrics.lines_of_code - metrics.blank_lines - metrics.comment_lines
        
        # Check size thresholds
        if metrics.lines_of_code > self.thresholds['lines_of_code']:
            issues.append(QualityIssue(
                issue_type=QualityIssueType.MAINTAINABILITY,
                severity=QualitySeverity.MEDIUM,
                title="Large Code Size",
                description=f"Code has {metrics.lines_of_code} lines, which may impact maintainability",
                location={'type': 'overall'},
                suggestion="Consider breaking down the query into smaller, more focused queries",
                metric_value=metrics.lines_of_code,
                threshold=self.thresholds['lines_of_code']
            ))
    
    def _analyze_maintainability(self, ast: MCodeAST, metrics: QualityMetrics, issues: List[QualityIssue]) -> None:
        """Analyze code maintainability metrics."""
        # Calculate maintainability index (simplified version of Microsoft's formula)
        halstead_volume = self._calculate_halstead_volume(ast)
        cyclomatic_complexity = metrics.cyclomatic_complexity
        lines_of_code = metrics.logical_lines
        
        # Simplified maintainability index calculation
        if lines_of_code > 0:
            maintainability_index = max(0, 
                171 - 5.2 * math.log(halstead_volume) - 0.23 * cyclomatic_complexity - 16.2 * math.log(lines_of_code)
            )
        else:
            maintainability_index = 100
        
        metrics.maintainability_index = maintainability_index
        
        # Code duplication analysis (simplified)
        duplication_score = self._analyze_code_duplication(ast.raw_code)
        metrics.code_duplication = duplication_score
        
        # Naming consistency
        naming_score = self._analyze_naming_consistency(ast)
        metrics.naming_consistency = naming_score
        
        # Check maintainability threshold
        if maintainability_index < self.thresholds['maintainability_index']:
            issues.append(QualityIssue(
                issue_type=QualityIssueType.MAINTAINABILITY,
                severity=QualitySeverity.HIGH,
                title="Low Maintainability Index",
                description=f"Maintainability index is {maintainability_index:.1f}, indicating potential maintenance difficulties",
                location={'type': 'overall'},
                suggestion="Reduce complexity, improve naming, and add documentation to improve maintainability",
                metric_value=maintainability_index,
                threshold=self.thresholds['maintainability_index']
            ))
    
    def _calculate_halstead_volume(self, ast: MCodeAST) -> float:
        """Calculate Halstead volume (simplified)."""
        # Count unique operators and operands
        operators = set()
        operands = set()
        
        # Simple pattern-based counting
        operator_patterns = ['+', '-', '*', '/', '=', '<>', '<', '>', '<=', '>=', 'and', 'or', 'not']
        for op in operator_patterns:
            if op in ast.raw_code.lower():
                operators.add(op)
        
        # Count variables and functions as operands
        operands.update(ast.variables)
        operands.update(ast.functions_used)
        
        # Halstead volume = (N1 + N2) * log2(n1 + n2)
        # Where N1, N2 are total operators/operands, n1, n2 are unique operators/operands
        n1, n2 = len(operators), len(operands)
        if n1 + n2 > 0:
            return (n1 + n2) * math.log2(n1 + n2)
        return 1.0
    
    def _analyze_code_duplication(self, code: str) -> float:
        """Analyze code duplication (simplified)."""
        lines = [line.strip() for line in code.split('\n') if line.strip()]
        if len(lines) < 2:
            return 0.0
        
        # Count duplicate lines
        line_counts = {}
        for line in lines:
            line_counts[line] = line_counts.get(line, 0) + 1
        
        duplicate_lines = sum(count - 1 for count in line_counts.values() if count > 1)
        return (duplicate_lines / len(lines)) * 100 if lines else 0.0
    
    def _analyze_naming_consistency(self, ast: MCodeAST) -> float:
        """Analyze naming consistency."""
        all_names = ast.variables + ast.functions_used
        if not all_names:
            return 100.0
        
        # Check naming patterns
        pattern_scores = {}
        for pattern_name, pattern in self._naming_patterns.items():
            matches = sum(1 for name in all_names if pattern.match(name))
            pattern_scores[pattern_name] = matches / len(all_names)
        
        # Return the highest consistency score
        return max(pattern_scores.values()) * 100 if pattern_scores else 0.0
    
    def _analyze_performance(self, ast: MCodeAST, metrics: QualityMetrics, issues: List[QualityIssue]) -> None:
        """Analyze performance-related metrics."""
        code = ast.raw_code
        
        # Count high-impact functions
        high_impact_count = 0
        for func_name in ast.functions_used:
            impact = get_function_performance_impact(func_name)
            if impact in [PerformanceImpact.HIGH, PerformanceImpact.VERY_HIGH]:
                high_impact_count += 1
        
        metrics.high_impact_functions = high_impact_count
        
        # Count buffer usage
        buffer_count = len(self._performance_patterns['buffer_usage'].findall(code))
        metrics.buffer_usage = buffer_count
        
        # Calculate performance score
        performance_score = 100.0
        
        # Penalize high-impact functions without buffering
        if high_impact_count > 0 and buffer_count == 0:
            performance_score -= high_impact_count * 10
        
        # Penalize complex operations
        join_count = len(self._performance_patterns['join_operations'].findall(code))
        group_count = len(self._performance_patterns['group_operations'].findall(code))
        pivot_count = len(self._performance_patterns['pivot_operations'].findall(code))
        
        performance_score -= (join_count + group_count + pivot_count) * 5
        
        metrics.performance_score = max(0, performance_score)
        
        # Create performance issues
        if high_impact_count > 3:
            issues.append(QualityIssue(
                issue_type=QualityIssueType.PERFORMANCE,
                severity=QualitySeverity.HIGH,
                title="Multiple High-Impact Functions",
                description=f"Query uses {high_impact_count} high-impact functions that may affect performance",
                location={'type': 'overall'},
                suggestion="Consider using Table.Buffer() to cache intermediate results or optimize query logic",
                metric_value=high_impact_count
            ))
        
        if join_count > 2:
            issues.append(QualityIssue(
                issue_type=QualityIssueType.PERFORMANCE,
                severity=QualitySeverity.MEDIUM,
                title="Multiple Join Operations",
                description=f"Query contains {join_count} join operations which may impact performance",
                location={'type': 'overall'},
                suggestion="Consider consolidating joins or using nested joins where appropriate"
            ))
    
    def _analyze_security(self, ast: MCodeAST, metrics: QualityMetrics, issues: List[QualityIssue]) -> None:
        """Analyze security-related metrics."""
        code = ast.raw_code
        security_issues = 0
        
        # Check for hardcoded credentials
        if self._security_patterns['hardcoded_credentials'].search(code):
            security_issues += 1
            issues.append(QualityIssue(
                issue_type=QualityIssueType.SECURITY,
                severity=QualitySeverity.CRITICAL,
                title="Hardcoded Credentials",
                description="Code contains hardcoded credentials which pose a security risk",
                location={'type': 'code_pattern'},
                suggestion="Use parameter-based authentication or secure credential storage"
            ))
        
        # Count external connections
        external_connections = 0
        for pattern in self._security_patterns.values():
            external_connections += len(pattern.findall(code))
        
        metrics.external_connections = external_connections
        
        # Check for security-sensitive functions
        for func_name in ast.functions_used:
            if has_security_considerations(func_name):
                security_issues += 1
        
        metrics.security_issues = security_issues
        
        # Calculate security score
        security_score = 100.0 - (security_issues * 20)
        metrics.security_score = max(0, security_score)
        
        if external_connections > 3:
            issues.append(QualityIssue(
                issue_type=QualityIssueType.SECURITY,
                severity=QualitySeverity.MEDIUM,
                title="Multiple External Connections",
                description=f"Query has {external_connections} external connections which may pose security risks",
                location={'type': 'overall'},
                suggestion="Review external connections and ensure proper security measures are in place"
            ))
    
    def _analyze_best_practices(self, ast: MCodeAST, metrics: QualityMetrics, issues: List[QualityIssue]) -> None:
        """Analyze best practice compliance."""
        code = ast.raw_code
        
        # Error handling coverage
        try_count = len(self._complexity_patterns['try_statements'].findall(code))
        error_handling_count = len(self._best_practice_patterns['error_handling'].findall(code))
        
        if try_count > 0:
            error_handling_coverage = (error_handling_count / try_count) * 100
        else:
            error_handling_coverage = 100.0  # No try statements, so no issue
        
        metrics.error_handling_coverage = error_handling_coverage
        
        # Check for magic numbers
        magic_numbers = self._best_practice_patterns['magic_numbers'].findall(code)
        if len(magic_numbers) > 3:
            issues.append(QualityIssue(
                issue_type=QualityIssueType.BEST_PRACTICE,
                severity=QualitySeverity.LOW,
                title="Magic Numbers",
                description=f"Code contains {len(magic_numbers)} magic numbers which reduce readability",
                location={'type': 'overall'},
                suggestion="Consider defining constants or parameters for numeric values"
            ))
        
        # Calculate best practice score
        best_practice_score = 100.0
        
        if error_handling_coverage < 50:
            best_practice_score -= 20
            issues.append(QualityIssue(
                issue_type=QualityIssueType.BEST_PRACTICE,
                severity=QualitySeverity.MEDIUM,
                title="Insufficient Error Handling",
                description="Many try statements lack proper otherwise clauses",
                location={'type': 'overall'},
                suggestion="Add otherwise clauses to handle potential errors gracefully"
            ))
        
        metrics.best_practice_score = best_practice_score
    
    def _analyze_naming_conventions(self, ast: MCodeAST, metrics: QualityMetrics, issues: List[QualityIssue]) -> None:
        """Analyze naming convention compliance."""
        inconsistent_names = []
        
        # Check variable names
        for var_name in ast.variables:
            if not any(pattern.match(var_name) for pattern in self._naming_patterns.values()):
                inconsistent_names.append(var_name)
        
        if inconsistent_names:
            issues.append(QualityIssue(
                issue_type=QualityIssueType.NAMING,
                severity=QualitySeverity.LOW,
                title="Inconsistent Naming Convention",
                description=f"Variables with inconsistent naming: {', '.join(inconsistent_names[:5])}",
                location={'type': 'variables'},
                suggestion="Use consistent naming conventions (camelCase, PascalCase, or snake_case)"
            ))
    
    def _analyze_documentation(self, ast: MCodeAST, metrics: QualityMetrics, issues: List[QualityIssue]) -> None:
        """Analyze documentation coverage."""
        code = ast.raw_code
        
        # Count comments
        comment_matches = self._best_practice_patterns['comments'].findall(code)
        comment_lines = len([c for c in comment_matches if c.strip()])
        
        # Calculate documentation coverage
        total_lines = len([line for line in code.split('\n') if line.strip()])
        if total_lines > 0:
            documentation_coverage = (comment_lines / total_lines) * 100
        else:
            documentation_coverage = 0.0
        
        metrics.documentation_coverage = documentation_coverage
        
        if documentation_coverage < 10 and total_lines > 20:
            issues.append(QualityIssue(
                issue_type=QualityIssueType.DOCUMENTATION,
                severity=QualitySeverity.LOW,
                title="Low Documentation Coverage",
                description=f"Only {documentation_coverage:.1f}% of code is documented",
                location={'type': 'overall'},
                suggestion="Add comments to explain complex logic and business rules"
            ))
    
    def _calculate_overall_score(self, metrics: QualityMetrics) -> float:
        """Calculate overall quality score."""
        # Weighted average of different quality aspects
        weights = {
            'complexity': 0.25,
            'maintainability': 0.25,
            'performance': 0.20,
            'security': 0.20,
            'best_practices': 0.10
        }
        
        # Normalize complexity scores (lower is better)
        complexity_score = max(0, 100 - (metrics.cyclomatic_complexity * 5))
        
        # Combine scores
        overall_score = (
            weights['complexity'] * complexity_score +
            weights['maintainability'] * metrics.maintainability_index +
            weights['performance'] * metrics.performance_score +
            weights['security'] * metrics.security_score +
            weights['best_practices'] * metrics.best_practice_score
        )
        
        return min(100, max(0, overall_score))
    
    def get_quality_recommendations(
        self, 
        metrics: QualityMetrics, 
        issues: List[QualityIssue]
    ) -> List[Dict[str, Any]]:
        """
        Get quality improvement recommendations.
        
        Args:
            metrics: Quality metrics
            issues: List of quality issues
            
        Returns:
            List of recommendation dictionaries
        """
        recommendations = []
        
        # Priority recommendations based on critical issues
        critical_issues = [i for i in issues if i.severity == QualitySeverity.CRITICAL]
        for issue in critical_issues:
            recommendations.append({
                'priority': 'critical',
                'category': issue.issue_type.value,
                'title': issue.title,
                'description': issue.description,
                'action': issue.suggestion
            })
        
        # General recommendations based on metrics
        if metrics.overall_quality_score < 60:
            recommendations.append({
                'priority': 'high',
                'category': 'general',
                'title': 'Overall Quality Improvement',
                'description': f'Overall quality score is {metrics.overall_quality_score:.1f}',
                'action': 'Focus on reducing complexity, improving performance, and following best practices'
            })
        
        if metrics.cyclomatic_complexity > 15:
            recommendations.append({
                'priority': 'medium',
                'category': 'complexity',
                'title': 'Reduce Complexity',
                'description': 'High cyclomatic complexity makes code hard to maintain',
                'action': 'Break down complex logic into smaller, focused functions'
            })
        
        if metrics.performance_score < 70:
            recommendations.append({
                'priority': 'medium',
                'category': 'performance',
                'title': 'Optimize Performance',
                'description': 'Performance score indicates potential bottlenecks',
                'action': 'Consider using buffering, optimizing joins, and reducing high-impact operations'
            })
        
        return recommendations
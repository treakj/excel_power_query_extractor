"""
M language function analyzer for Excel Power Query Extractor.

This module provides analysis of M language functions, including
function detection, parameter analysis, and function catalog management.
"""

from typing import Dict, List, Optional, Set, Any
import re

import structlog

from ..core.exceptions import ParsingError
from ..core.models import MCodeFunction, MCodeAST
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from .m_function_library import (
    get_function_library, 
    get_function_info, 
    is_builtin_function,
    get_function_category,
    get_function_performance_impact,
    has_security_considerations,
    MFunctionLibrary,
    FunctionCategory,
    PerformanceImpact
)


logger = get_logger(__name__)


class FunctionUsageInfo:
    """Information about function usage in M code."""
    
    def __init__(self, name: str, count: int = 1):
        self.name = name
        self.count = count
        self.locations: List[Dict[str, Any]] = []
        self.parameters_used: Set[str] = set()
        self.is_builtin = is_builtin_function(name)
        self.category = get_function_category(name)
        self.performance_impact = get_function_performance_impact(name)
        self.has_security_risks = has_security_considerations(name)


class FunctionAnalyzer:
    """
    Analyzer for M language functions and their usage.
    
    Provides comprehensive analysis of M functions including
    built-in function detection, custom function identification,
    and parameter analysis.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize function analyzer.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        self._function_library: MFunctionLibrary = get_function_library()
        
        # Pattern for detecting function calls in M code
        self._function_call_pattern = re.compile(
            r'([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)\s*\(',
            re.MULTILINE
        )
        
        # Pattern for detecting custom function definitions
        self._custom_function_pattern = re.compile(
            r'(\w+)\s*=\s*\([^)]*\)\s*=>\s*',
            re.MULTILINE
        )
        
        # Pattern for detecting let expressions with function definitions
        self._let_function_pattern = re.compile(
            r'let\s+(\w+)\s*=\s*\([^)]*\)\s*=>\s*',
            re.MULTILINE | re.IGNORECASE
        )
    
    async def initialize(self) -> None:
        """Initialize the function analyzer and load function catalog."""
        if self._initialized:
            return
        
        logger.info("Initializing function analyzer")
        
        try:
            # Function library is already initialized
            stats = self._function_library.get_statistics()
            logger.info(
                "Function analyzer initialized successfully",
                total_functions=stats['total_functions'],
                categories=stats['categories']
            )
            
            self._initialized = True
            
        except Exception as e:
            logger.error("Function analyzer initialization failed", error=str(e))
            raise ParsingError(f"Function analyzer initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up analyzer resources."""
        logger.info("Cleaning up function analyzer")
        self._initialized = False
    
    async def analyze_functions(self, ast: MCodeAST) -> List[MCodeFunction]:
        """
        Analyze functions used in M code AST.
        
        Args:
            ast: Parsed M code AST
            
        Returns:
            List of MCodeFunction objects with analysis results
            
        Raises:
            ParsingError: If analysis fails
        """
        if not self._initialized:
            await self.initialize()
        
        logger.debug("Analyzing functions", connection_id=ast.connection_id)
        
        try:
            functions = []
            function_usage = self._analyze_function_usage(ast.raw_code)
            
            # Convert usage info to MCodeFunction objects
            for usage in function_usage.values():
                func_def = get_function_info(usage.name)
                if func_def:
                    # Built-in function
                    functions.append(func_def.to_mcode_function())
                else:
                    # Unknown or custom function
                    custom_function = MCodeFunction(
                        name=usage.name,
                        parameters=[],
                        return_type=None,
                        description=f"Custom or unknown function: {usage.name}",
                        is_custom=True
                    )
                    functions.append(custom_function)
            
            logger.debug(
                "Function analysis completed",
                connection_id=ast.connection_id,
                function_count=len(functions),
                builtin_count=len([f for f in functions if not f.is_custom]),
                custom_count=len([f for f in functions if f.is_custom])
            )
            
            return functions
            
        except Exception as e:
            logger.error("Function analysis failed", connection_id=ast.connection_id, error=str(e))
            raise ParsingError(f"Function analysis failed: {e}")
    
    def _analyze_function_usage(self, m_code: str) -> Dict[str, FunctionUsageInfo]:
        """
        Analyze function usage in M code.
        
        Args:
            m_code: M language code
            
        Returns:
            Dictionary mapping function names to usage information
        """
        usage_info = {}
        
        # Find all function calls
        for match in self._function_call_pattern.finditer(m_code):
            func_name = match.group(1)
            
            if func_name not in usage_info:
                usage_info[func_name] = FunctionUsageInfo(func_name)
            else:
                usage_info[func_name].count += 1
            
            # Record location information
            line_num = m_code[:match.start()].count('\n') + 1
            col_num = match.start() - m_code.rfind('\n', 0, match.start())
            
            usage_info[func_name].locations.append({
                'line': line_num,
                'column': col_num,
                'context': self._get_context_around_match(m_code, match)
            })
        
        return usage_info
    
    def _get_context_around_match(self, text: str, match: re.Match, context_lines: int = 2) -> str:
        """
        Get context lines around a regex match.
        
        Args:
            text: Full text
            match: Regex match object
            context_lines: Number of lines before and after to include
            
        Returns:
            Context string
        """
        lines = text.split('\n')
        match_line = text[:match.start()].count('\n')
        
        start_line = max(0, match_line - context_lines)
        end_line = min(len(lines), match_line + context_lines + 1)
        
        context_lines_list = lines[start_line:end_line]
        return '\n'.join(context_lines_list)
    
    async def detect_custom_functions(self, ast: MCodeAST) -> List[MCodeFunction]:
        """
        Detect custom function definitions in M code.
        
        Args:
            ast: Parsed M code AST
            
        Returns:
            List of custom MCodeFunction objects
        """
        try:
            custom_functions = []
            
            # Look for custom function patterns
            for pattern in [self._custom_function_pattern, self._let_function_pattern]:
                for match in pattern.finditer(ast.raw_code):
                    func_name = match.group(1)
                    
                    # Extract function signature and body
                    func_info = self._extract_function_info(ast.raw_code, match)
                    
                    custom_function = MCodeFunction(
                        name=func_name,
                        parameters=func_info.get('parameters', []),
                        return_type=func_info.get('return_type'),
                        description=f"Custom function: {func_name}",
                        is_custom=True
                    )
                    custom_functions.append(custom_function)
            
            logger.debug(
                "Custom function detection completed",
                connection_id=ast.connection_id,
                custom_function_count=len(custom_functions)
            )
            
            return custom_functions
            
        except Exception as e:
            logger.error("Custom function detection failed", connection_id=ast.connection_id, error=str(e))
            raise ParsingError(f"Custom function detection failed: {e}")
    
    def _extract_function_info(self, m_code: str, match: re.Match) -> Dict[str, Any]:
        """
        Extract function information from a match.
        
        Args:
            m_code: M language code
            match: Regex match for function definition
            
        Returns:
            Dictionary with function information
        """
        # This is a simplified extraction - in a full implementation,
        # we would parse the function signature more thoroughly
        
        func_start = match.end()
        
        # Try to find the parameter list
        param_start = m_code.find('(', match.start())
        param_end = m_code.find(')', param_start) if param_start != -1 else -1
        
        parameters = []
        if param_start != -1 and param_end != -1:
            param_text = m_code[param_start + 1:param_end].strip()
            if param_text:
                # Simple parameter parsing - split by comma
                parameters = [p.strip() for p in param_text.split(',')]
        
        return {
            'parameters': parameters,
            'return_type': None,  # Would need more sophisticated analysis
            'body_start': func_start
        }
    
    def get_function_info(self, function_name: str) -> Optional[MCodeFunction]:
        """
        Get information about a specific M function.
        
        Args:
            function_name: Name of the function
            
        Returns:
            MCodeFunction object with function information
            
        Raises:
            ParsingError: If function is not found
        """
        func_def = get_function_info(function_name)
        if func_def:
            return func_def.to_mcode_function()
        
        raise ParsingError(f"Function not found in catalog: {function_name}")
    
    def get_function_categories(self) -> Dict[str, List[str]]:
        """
        Get functions organized by category.
        
        Returns:
            Dictionary mapping categories to function names
        """
        categories = {}
        
        for category in self._function_library.get_categories():
            functions = self._function_library.get_functions_by_category(category)
            categories[category.value] = [f.name for f in functions]
        
        return categories
    
    def get_security_sensitive_functions(self) -> List[str]:
        """
        Get list of functions with security considerations.
        
        Returns:
            List of function names with security risks
        """
        sensitive_functions = self._function_library.get_security_sensitive_functions()
        return [f.name for f in sensitive_functions]
    
    def get_high_performance_impact_functions(self) -> List[str]:
        """
        Get list of functions with high performance impact.
        
        Returns:
            List of function names with high performance impact
        """
        high_impact_functions = self._function_library.get_high_performance_impact_functions()
        return [f.name for f in high_impact_functions]
    
    def analyze_function_complexity(self, ast: MCodeAST) -> Dict[str, Any]:
        """
        Analyze function usage complexity and patterns.
        
        Args:
            ast: Parsed M code AST
            
        Returns:
            Dictionary with complexity analysis
        """
        try:
            usage_info = self._analyze_function_usage(ast.raw_code)
            
            # Calculate complexity metrics
            total_functions = len(usage_info)
            total_calls = sum(info.count for info in usage_info.values())
            
            # Categorize functions
            builtin_functions = [name for name, info in usage_info.items() if info.is_builtin]
            custom_functions = [name for name, info in usage_info.items() if not info.is_builtin]
            
            # Performance impact analysis
            high_impact_calls = sum(
                info.count for info in usage_info.values()
                if info.performance_impact in [PerformanceImpact.HIGH, PerformanceImpact.VERY_HIGH]
            )
            
            # Security risk analysis
            security_risk_calls = sum(
                info.count for info in usage_info.values()
                if info.has_security_risks
            )
            
            # Category distribution
            category_distribution = {}
            for info in usage_info.values():
                if info.category:
                    category = info.category.value
                    if category not in category_distribution:
                        category_distribution[category] = 0
                    category_distribution[category] += info.count
            
            complexity_analysis = {
                'total_unique_functions': total_functions,
                'total_function_calls': total_calls,
                'builtin_functions': len(builtin_functions),
                'custom_functions': len(custom_functions),
                'high_performance_impact_calls': high_impact_calls,
                'security_risk_calls': security_risk_calls,
                'category_distribution': category_distribution,
                'most_used_functions': sorted(
                    [(name, info.count) for name, info in usage_info.items()],
                    key=lambda x: x[1],
                    reverse=True
                )[:10],
                'complexity_score': self._calculate_complexity_score(usage_info)
            }
            
            return complexity_analysis
            
        except Exception as e:
            logger.error("Function complexity analysis failed", connection_id=ast.connection_id, error=str(e))
            raise ParsingError(f"Function complexity analysis failed: {e}")
    
    def _calculate_complexity_score(self, usage_info: Dict[str, FunctionUsageInfo]) -> float:
        """
        Calculate a complexity score based on function usage.
        
        Args:
            usage_info: Function usage information
            
        Returns:
            Complexity score (0-100)
        """
        if not usage_info:
            return 0.0
        
        # Base score from number of unique functions
        unique_functions_score = min(len(usage_info) * 2, 30)
        
        # Score from total function calls
        total_calls = sum(info.count for info in usage_info.values())
        calls_score = min(total_calls * 0.5, 25)
        
        # Score from high-impact functions
        high_impact_score = sum(
            info.count * 3 for info in usage_info.values()
            if info.performance_impact in [PerformanceImpact.HIGH, PerformanceImpact.VERY_HIGH]
        )
        high_impact_score = min(high_impact_score, 25)
        
        # Score from custom functions (higher complexity)
        custom_score = sum(
            info.count * 2 for info in usage_info.values()
            if not info.is_builtin
        )
        custom_score = min(custom_score, 20)
        
        total_score = unique_functions_score + calls_score + high_impact_score + custom_score
        return min(total_score, 100.0)
    
    def get_function_recommendations(self, ast: MCodeAST) -> List[Dict[str, Any]]:
        """
        Get recommendations for function usage optimization.
        
        Args:
            ast: Parsed M code AST
            
        Returns:
            List of recommendation dictionaries
        """
        try:
            recommendations = []
            usage_info = self._analyze_function_usage(ast.raw_code)
            
            # Check for high-impact functions
            for name, info in usage_info.items():
                if info.performance_impact == PerformanceImpact.VERY_HIGH:
                    recommendations.append({
                        'type': 'performance',
                        'severity': 'high',
                        'function': name,
                        'message': f"Function '{name}' has very high performance impact. Consider optimization or caching.",
                        'suggestion': "Consider using Table.Buffer() to cache results if this function is called multiple times."
                    })
                elif info.performance_impact == PerformanceImpact.HIGH and info.count > 5:
                    recommendations.append({
                        'type': 'performance',
                        'severity': 'medium',
                        'function': name,
                        'message': f"Function '{name}' is called {info.count} times and has high performance impact.",
                        'suggestion': "Consider refactoring to reduce the number of calls or use buffering."
                    })
            
            # Check for security risks
            for name, info in usage_info.items():
                if info.has_security_risks:
                    recommendations.append({
                        'type': 'security',
                        'severity': 'high',
                        'function': name,
                        'message': f"Function '{name}' has security considerations.",
                        'suggestion': "Review security implications and ensure proper authentication/authorization."
                    })
            
            # Check for deprecated functions
            deprecated_functions = self._function_library.get_deprecated_functions()
            deprecated_names = {f.name for f in deprecated_functions}
            
            for name, info in usage_info.items():
                if name in deprecated_names:
                    recommendations.append({
                        'type': 'deprecation',
                        'severity': 'medium',
                        'function': name,
                        'message': f"Function '{name}' is deprecated.",
                        'suggestion': "Consider using alternative functions or updating to newer syntax."
                    })
            
            return recommendations
            
        except Exception as e:
            logger.error("Function recommendations failed", connection_id=ast.connection_id, error=str(e))
            return []
"""
Parser orchestrator for M language code analysis.

This module provides a unified interface for all M language parsing and analysis
components, integrating the parser, function analyzer, dependency analyzer,
quality analyzer, and performance optimizer.
"""

import asyncio
import time
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field

import structlog

from ..core.exceptions import (
    ParsingError, DependencyAnalysisError, SecurityScanError,
    MemoryError, TimeoutError, ConfigurationError
)
from ..core.models import (
    MCodeAST, PowerQueryConnection, DependencyGraph, 
    ConsolidatedReport, ExcelMetadata, SecurityReport, SecurityFinding
)
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from ..analyzers.dependency_analyzer import DependencyAnalyzer
from ..analyzers.security_analyzer import SecurityAnalyzer
from ..analyzers.quality_analyzer import QualityAnalyzer, QualityMetrics, QualityIssue
from .m_code_parser import MCodeParser
from .function_analyzer import FunctionAnalyzer
from .performance_optimizer import PerformanceOptimizer, ErrorRecoveryParser


logger = get_logger(__name__)


@dataclass
class AnalysisResult:
    """Complete analysis result for M language code."""
    ast: MCodeAST
    quality_metrics: QualityMetrics
    quality_issues: List[QualityIssue]
    function_analysis: List[Any]
    dependency_info: Optional[DependencyGraph] = None
    security_findings: List[SecurityFinding] = field(default_factory=list)
    performance_metrics: Dict[str, Any] = field(default_factory=dict)
    analysis_time: float = 0.0
    success: bool = True
    error_message: Optional[str] = None


class MCodeParserOrchestrator:
    """
    Orchestrator for comprehensive M language code analysis.
    
    This class coordinates all parsing and analysis components to provide
    a unified interface for M language code analysis with proper error
    handling, performance optimization, and result consolidation.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize the parser orchestrator.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        
        # Initialize components
        self._parser = MCodeParser(config_manager)
        self._function_analyzer = FunctionAnalyzer(config_manager)
        self._dependency_analyzer = DependencyAnalyzer(config_manager)
        self._security_analyzer = SecurityAnalyzer(config_manager)
        self._quality_analyzer = QualityAnalyzer(config_manager)
        self._performance_optimizer = PerformanceOptimizer(config_manager)
        
        # Error recovery parser
        self._error_recovery_parser = ErrorRecoveryParser(self._parser.parse_code)
        
        # Analysis options
        self.enable_quality_analysis = getattr(config_manager, 'enable_quality_analysis', True)
        self.enable_dependency_analysis = getattr(config_manager, 'enable_dependency_analysis', True)
        self.enable_security_analysis = getattr(config_manager, 'enable_security_analysis', True)
        self.enable_performance_optimization = getattr(config_manager, 'enable_performance_optimization', True)
        self.enable_error_recovery = getattr(config_manager, 'enable_error_recovery', True)
        
        # Performance settings
        self.max_concurrent_analyses = getattr(config_manager, 'max_concurrent_analyses', 5)
        self.analysis_timeout_seconds = getattr(config_manager, 'analysis_timeout_seconds', 300)
    
    async def initialize(self) -> None:
        """Initialize all analysis components."""
        if self._initialized:
            return
        
        logger.info("Initializing M code parser orchestrator")
        
        try:
            # Initialize all components
            await asyncio.gather(
                self._parser.initialize(),
                self._function_analyzer.initialize(),
                self._dependency_analyzer.initialize(),
                self._security_analyzer.initialize(),
                self._quality_analyzer.initialize()
            )
            
            self._initialized = True
            logger.info("M code parser orchestrator initialized successfully")
            
        except Exception as e:
            logger.error("Parser orchestrator initialization failed", error=str(e))
            raise ConfigurationError(f"Parser orchestrator initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up all components."""
        logger.info("Cleaning up M code parser orchestrator")
        
        try:
            await asyncio.gather(
                self._parser.cleanup(),
                self._function_analyzer.cleanup(),
                self._dependency_analyzer.cleanup(),
                self._security_analyzer.cleanup(),
                self._quality_analyzer.cleanup(),
                self._performance_optimizer.cleanup(),
                return_exceptions=True
            )
            
            self._initialized = False
            logger.info("M code parser orchestrator cleanup completed")
            
        except Exception as e:
            logger.error("Parser orchestrator cleanup failed", error=str(e))
    
    async def analyze_single_connection(
        self, 
        connection: PowerQueryConnection
    ) -> AnalysisResult:
        """
        Analyze a single Power Query connection.
        
        Args:
            connection: Power Query connection to analyze
            
        Returns:
            Complete analysis result
        """
        if not self._initialized:
            await self.initialize()
        
        start_time = time.time()
        
        logger.debug("Starting single connection analysis", connection_id=connection.connection_id)
        
        try:
            # Parse M code with performance optimization and error recovery
            ast = await self._parse_with_optimization_and_recovery(
                connection.m_code_raw, 
                connection.connection_id
            )
            
            # Run parallel analyses
            analysis_tasks = []
            
            # Function analysis (always enabled)
            analysis_tasks.append(
                self._safe_function_analysis(ast)
            )
            
            # Optional analyses
            if self.enable_quality_analysis:
                analysis_tasks.append(
                    self._safe_quality_analysis(ast, connection)
                )
            
            if self.enable_security_analysis:
                analysis_tasks.append(
                    self._safe_security_analysis(connection)
                )
            
            # Execute analyses in parallel
            analysis_results = await asyncio.gather(*analysis_tasks, return_exceptions=True)
            
            # Process results
            function_analysis = []
            quality_metrics = QualityMetrics()
            quality_issues = []
            security_findings = []
            
            for i, result in enumerate(analysis_results):
                if isinstance(result, Exception):
                    logger.warning(f"Analysis {i} failed", error=str(result))
                    continue
                
                if i == 0:  # Function analysis
                    function_analysis = result
                elif i == 1 and self.enable_quality_analysis:  # Quality analysis
                    quality_metrics, quality_issues = result
                elif i == 2 and self.enable_security_analysis:  # Security analysis
                    security_findings = result
            
            # Get performance metrics
            performance_metrics = {}
            if self.enable_performance_optimization:
                performance_metrics = self._performance_optimizer.get_performance_report()
            
            analysis_time = time.time() - start_time
            
            result = AnalysisResult(
                ast=ast,
                quality_metrics=quality_metrics,
                quality_issues=quality_issues,
                function_analysis=function_analysis,
                security_findings=security_findings,
                performance_metrics=performance_metrics,
                analysis_time=analysis_time,
                success=True
            )
            
            logger.debug(
                "Single connection analysis completed",
                connection_id=connection.connection_id,
                analysis_time=analysis_time,
                quality_score=quality_metrics.overall_quality_score,
                issue_count=len(quality_issues)
            )
            
            return result
            
        except Exception as e:
            analysis_time = time.time() - start_time
            logger.error(
                "Single connection analysis failed",
                connection_id=connection.connection_id,
                error=str(e),
                analysis_time=analysis_time
            )
            
            # Return failed result with minimal AST
            return AnalysisResult(
                ast=MCodeAST(
                    connection_id=connection.connection_id,
                    raw_code=connection.m_code_raw,
                    parsed_tree={},
                    variables=[],
                    functions_used=[],
                    data_sources=[],
                    parameters=[],
                    steps=[]
                ),
                quality_metrics=QualityMetrics(),
                quality_issues=[],
                function_analysis=[],
                analysis_time=analysis_time,
                success=False,
                error_message=str(e)
            )
    
    async def analyze_multiple_connections(
        self, 
        connections: List[PowerQueryConnection]
    ) -> Tuple[List[AnalysisResult], Optional[DependencyGraph]]:
        """
        Analyze multiple Power Query connections with dependency analysis.
        
        Args:
            connections: List of Power Query connections to analyze
            
        Returns:
            Tuple of analysis results and dependency graph
        """
        if not self._initialized:
            await self.initialize()
        
        logger.info("Starting multiple connection analysis", connection_count=len(connections))
        
        # Analyze individual connections in batches
        semaphore = asyncio.Semaphore(self.max_concurrent_analyses)
        
        async def analyze_with_semaphore(connection):
            async with semaphore:
                return await self.analyze_single_connection(connection)
        
        # Process connections in batches for memory efficiency
        batch_size = min(self.max_concurrent_analyses, 10)
        all_results = []
        
        for i in range(0, len(connections), batch_size):
            batch = connections[i:i + batch_size]
            
            logger.debug(f"Processing batch {i // batch_size + 1}", batch_size=len(batch))
            
            batch_tasks = [analyze_with_semaphore(conn) for conn in batch]
            batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
            
            # Handle exceptions in batch results
            for j, result in enumerate(batch_results):
                if isinstance(result, Exception):
                    logger.error(
                        "Connection analysis failed in batch",
                        connection_id=batch[j].connection_id,
                        error=str(result)
                    )
                    # Create failed result
                    failed_result = AnalysisResult(
                        ast=MCodeAST(
                            connection_id=batch[j].connection_id,
                            raw_code=batch[j].m_code_raw,
                            parsed_tree={},
                            variables=[],
                            functions_used=[],
                            data_sources=[],
                            parameters=[],
                            steps=[]
                        ),
                        quality_metrics=QualityMetrics(),
                        quality_issues=[],
                        function_analysis=[],
                        success=False,
                        error_message=str(result)
                    )
                    all_results.append(failed_result)
                else:
                    all_results.append(result)
        
        # Perform dependency analysis if enabled
        dependency_graph = None
        if self.enable_dependency_analysis:
            try:
                dependency_graph = await self._dependency_analyzer.analyze_dependencies(connections)
                
                # Update results with dependency information
                for result in all_results:
                    result.dependency_info = dependency_graph
                
            except Exception as e:
                logger.error("Dependency analysis failed", error=str(e))
        
        logger.info(
            "Multiple connection analysis completed",
            total_connections=len(connections),
            successful_analyses=len([r for r in all_results if r.success]),
            failed_analyses=len([r for r in all_results if not r.success])
        )
        
        return all_results, dependency_graph
    
    async def create_consolidated_report(
        self, 
        metadata: ExcelMetadata,
        connections: List[PowerQueryConnection],
        analysis_results: List[AnalysisResult],
        dependency_graph: Optional[DependencyGraph] = None
    ) -> ConsolidatedReport:
        """
        Create a consolidated analysis report.
        
        Args:
            metadata: Excel file metadata
            connections: List of Power Query connections
            analysis_results: List of analysis results
            dependency_graph: Optional dependency graph
            
        Returns:
            Consolidated report
        """
        logger.debug("Creating consolidated report")
        
        try:
            # Extract parsed ASTs
            parsed_code = [result.ast for result in analysis_results if result.success]
            
            # Aggregate security findings
            all_security_findings = []
            for result in analysis_results:
                all_security_findings.extend(result.security_findings)
            
            # Create security report
            security_report = None
            if all_security_findings:
                # Calculate risk score based on findings
                risk_score = min(10.0, len(all_security_findings) * 2.0)
                
                security_report = SecurityReport(
                    findings=all_security_findings,
                    risk_score=risk_score,
                    patterns_used=["hardcoded_credentials", "external_connections", "file_access"]
                )
            
            # Calculate statistics
            statistics = {
                'total_connections': len(connections),
                'successful_analyses': len([r for r in analysis_results if r.success]),
                'failed_analyses': len([r for r in analysis_results if not r.success]),
                'average_quality_score': sum(r.quality_metrics.overall_quality_score for r in analysis_results if r.success) / max(1, len([r for r in analysis_results if r.success])),
                'total_quality_issues': sum(len(r.quality_issues) for r in analysis_results),
                'total_security_findings': len(all_security_findings),
                'average_analysis_time': sum(r.analysis_time for r in analysis_results) / max(1, len(analysis_results)),
                'total_functions_used': len(set().union(*(r.ast.functions_used for r in analysis_results if r.success))),
                'total_variables': len(set().union(*(r.ast.variables for r in analysis_results if r.success))),
                'has_circular_dependencies': bool(dependency_graph and dependency_graph.cycles)
            }
            
            # Create consolidated report
            report = ConsolidatedReport(
                metadata=metadata,
                queries=connections,
                parsed_code=parsed_code,
                dependencies=dependency_graph,
                security=security_report,
                statistics=statistics
            )
            
            logger.debug(
                "Consolidated report created",
                total_queries=len(connections),
                successful_analyses=statistics['successful_analyses'],
                average_quality_score=statistics['average_quality_score']
            )
            
            return report
            
        except Exception as e:
            logger.error("Failed to create consolidated report", error=str(e))
            raise ParsingError(f"Failed to create consolidated report: {e}")
    
    async def _parse_with_optimization_and_recovery(
        self, 
        m_code: str, 
        connection_id: str
    ) -> MCodeAST:
        """Parse M code with performance optimization and error recovery."""
        try:
            if self.enable_performance_optimization:
                return await self._performance_optimizer.optimized_parse(
                    m_code, connection_id, self._parser.parse_code
                )
            else:
                return await self._parser.parse_code(m_code, connection_id)
                
        except Exception as e:
            if self.enable_error_recovery:
                logger.warning(
                    "Primary parsing failed, attempting error recovery",
                    connection_id=connection_id,
                    error=str(e)
                )
                return await self._error_recovery_parser.parse_with_recovery(m_code, connection_id)
            else:
                raise
    
    async def _safe_function_analysis(self, ast: MCodeAST) -> List[Any]:
        """Safely perform function analysis."""
        try:
            return await self._function_analyzer.analyze_functions(ast)
        except Exception as e:
            logger.warning("Function analysis failed", connection_id=ast.connection_id, error=str(e))
            return []
    
    async def _safe_quality_analysis(
        self, 
        ast: MCodeAST, 
        connection: PowerQueryConnection
    ) -> Tuple[QualityMetrics, List[QualityIssue]]:
        """Safely perform quality analysis."""
        try:
            return await self._quality_analyzer.analyze_quality(ast, connection)
        except Exception as e:
            logger.warning("Quality analysis failed", connection_id=ast.connection_id, error=str(e))
            return QualityMetrics(), []
    
    async def _safe_security_analysis(self, connection: PowerQueryConnection) -> List[SecurityFinding]:
        """Safely perform security analysis."""
        try:
            findings = await self._security_analyzer.scan_connection(connection)
            return findings
        except Exception as e:
            logger.warning("Security analysis failed", connection_id=connection.connection_id, error=str(e))
            return []
    
    def get_analysis_statistics(self) -> Dict[str, Any]:
        """Get comprehensive analysis statistics."""
        stats = {}
        
        if self.enable_performance_optimization:
            stats['performance'] = self._performance_optimizer.get_performance_report()
        
        # Add component-specific statistics
        stats['configuration'] = {
            'enable_quality_analysis': self.enable_quality_analysis,
            'enable_dependency_analysis': self.enable_dependency_analysis,
            'enable_security_analysis': self.enable_security_analysis,
            'enable_performance_optimization': self.enable_performance_optimization,
            'enable_error_recovery': self.enable_error_recovery,
            'max_concurrent_analyses': self.max_concurrent_analyses,
            'analysis_timeout_seconds': self.analysis_timeout_seconds
        }
        
        return stats
    
    async def validate_performance_requirements(
        self, 
        test_connections: List[PowerQueryConnection]
    ) -> Dict[str, Any]:
        """
        Validate that the parser meets performance requirements.
        
        Args:
            test_connections: Test connections for performance validation
            
        Returns:
            Performance validation results
        """
        logger.info("Validating performance requirements")
        
        # Test with different file sizes
        performance_results = {
            'small_files': [],  # < 10KB
            'medium_files': [],  # 10KB - 100KB
            'large_files': [],  # 100KB - 1MB
            'very_large_files': []  # > 1MB
        }
        
        for connection in test_connections:
            code_size = len(connection.m_code_raw)
            
            start_time = time.time()
            try:
                result = await self.analyze_single_connection(connection)
                parse_time = time.time() - start_time
                
                test_result = {
                    'connection_id': connection.connection_id,
                    'code_size': code_size,
                    'parse_time': parse_time,
                    'success': result.success,
                    'meets_requirement': parse_time < 5.0  # 5 second requirement
                }
                
                # Categorize by size
                if code_size < 10000:
                    performance_results['small_files'].append(test_result)
                elif code_size < 100000:
                    performance_results['medium_files'].append(test_result)
                elif code_size < 1000000:
                    performance_results['large_files'].append(test_result)
                else:
                    performance_results['very_large_files'].append(test_result)
                    
            except Exception as e:
                logger.error(
                    "Performance test failed",
                    connection_id=connection.connection_id,
                    error=str(e)
                )
        
        # Calculate summary statistics
        all_results = []
        for category_results in performance_results.values():
            all_results.extend(category_results)
        
        if all_results:
            avg_time = sum(r['parse_time'] for r in all_results) / len(all_results)
            max_time = max(r['parse_time'] for r in all_results)
            success_rate = sum(1 for r in all_results if r['success']) / len(all_results)
            requirement_compliance = sum(1 for r in all_results if r['meets_requirement']) / len(all_results)
        else:
            avg_time = max_time = success_rate = requirement_compliance = 0.0
        
        summary = {
            'total_tests': len(all_results),
            'average_parse_time': avg_time,
            'max_parse_time': max_time,
            'success_rate': success_rate,
            'requirement_compliance_rate': requirement_compliance,
            'meets_1mb_5s_requirement': requirement_compliance >= 0.95,  # 95% compliance
            'detailed_results': performance_results
        }
        
        logger.info(
            "Performance validation completed",
            total_tests=summary['total_tests'],
            avg_time=summary['average_parse_time'],
            compliance_rate=summary['requirement_compliance_rate']
        )
        
        return summary
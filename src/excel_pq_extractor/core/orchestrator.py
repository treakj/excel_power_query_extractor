"""
Orchestration Manager for Excel Power Query Extractor.

This module provides the central coordination logic for the entire processing
workflow, managing the flow between extraction, parsing, analysis, and reporting.
"""

import asyncio
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import structlog

from .exceptions import (
    ExcelPQExtractorError,
    FileValidationError,
    ExtractionError,
    ParsingError,
    DependencyAnalysisError,
    SecurityScanError,
    ReportGenerationError,
    TimeoutError,
    MemoryError,
)
from .models import (
    ConsolidatedReport,
    ExcelMetadata,
    FileInput,
    ProcessingOptions,
    ProcessingResult,
    PowerQueryConnection,
    MCodeAST,
    DependencyGraph,
    SecurityReport,
)
from .validator import InputValidator
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from ..utils.memory import MemoryManager
from ..utils.cache import CacheManager
from ..extractors.excel_extractor import ExcelExtractor
from ..parsers.m_code_parser import MCodeParser
from ..analyzers.dependency_analyzer import DependencyAnalyzer
from ..analyzers.security_analyzer import SecurityAnalyzer
from ..reporters.report_manager import ReportManager


logger = get_logger(__name__)


class OrchestrationManager:
    """
    Central orchestration manager for Excel Power Query processing.
    
    Coordinates the entire workflow from file input to report generation,
    managing all components and handling errors, timeouts, and resource limits.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize the orchestration manager.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.validator = InputValidator(config_manager)
        self.memory_manager = MemoryManager(
            max_memory_mb=config_manager.get("processing.max_memory_mb", 2048)
        )
        self.cache_manager = CacheManager(config_manager)
        
        # Initialize component managers (will be created during initialize())
        self.excel_extractor: Optional[ExcelExtractor] = None
        self.m_parser: Optional[MCodeParser] = None
        self.dependency_analyzer: Optional[DependencyAnalyzer] = None
        self.security_analyzer: Optional[SecurityAnalyzer] = None
        self.report_manager: Optional[ReportManager] = None
        
        # Processing state
        self._initialized = False
        self._active_tasks: Dict[str, asyncio.Task] = {}
    
    async def initialize(self) -> None:
        """Initialize all components and resources."""
        if self._initialized:
            return
        
        logger.info("Initializing orchestration manager")
        
        try:
            # Initialize memory monitoring
            await self.memory_manager.start_monitoring()
            
            # Initialize cache
            await self.cache_manager.initialize()
            
            # Initialize component managers
            self.excel_extractor = ExcelExtractor(self.config)
            self.m_parser = MCodeParser(self.config)
            self.dependency_analyzer = DependencyAnalyzer(self.config)
            self.security_analyzer = SecurityAnalyzer(self.config)
            self.report_manager = ReportManager(self.config)
            
            # Initialize all components
            await asyncio.gather(
                self.excel_extractor.initialize(),
                self.m_parser.initialize(),
                self.dependency_analyzer.initialize(),
                self.security_analyzer.initialize(),
                self.report_manager.initialize(),
            )
            
            self._initialized = True
            logger.info("Orchestration manager initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize orchestration manager", error=str(e))
            raise ExcelPQExtractorError(f"Initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up resources and stop background tasks."""
        logger.info("Cleaning up orchestration manager")
        
        # Cancel active tasks
        for task_id, task in self._active_tasks.items():
            if not task.done():
                logger.info(f"Cancelling active task: {task_id}")
                task.cancel()
        
        # Wait for tasks to complete
        if self._active_tasks:
            await asyncio.gather(*self._active_tasks.values(), return_exceptions=True)
        
        # Cleanup components
        if self._initialized:
            cleanup_tasks = []
            
            if self.excel_extractor:
                cleanup_tasks.append(self.excel_extractor.cleanup())
            if self.m_parser:
                cleanup_tasks.append(self.m_parser.cleanup())
            if self.dependency_analyzer:
                cleanup_tasks.append(self.dependency_analyzer.cleanup())
            if self.security_analyzer:
                cleanup_tasks.append(self.security_analyzer.cleanup())
            if self.report_manager:
                cleanup_tasks.append(self.report_manager.cleanup())
            
            if cleanup_tasks:
                await asyncio.gather(*cleanup_tasks, return_exceptions=True)
        
        # Cleanup infrastructure
        await self.cache_manager.cleanup()
        await self.memory_manager.stop_monitoring()
        
        self._initialized = False
        logger.info("Orchestration manager cleanup completed")
    
    async def process_file(
        self,
        file_path: Path,
        options: Optional[ProcessingOptions] = None
    ) -> ProcessingResult:
        """
        Process a single Excel file through the complete workflow.
        
        Args:
            file_path: Path to the Excel file to process
            options: Processing options and configuration
            
        Returns:
            ProcessingResult with success status and data or error information
        """
        if not self._initialized:
            await self.initialize()
        
        # Use default options if none provided
        if options is None:
            options = ProcessingOptions()
        
        start_time = time.time()
        task_id = f"process_{file_path.name}_{int(start_time)}"
        
        logger.info(
            "Starting file processing",
            file_path=str(file_path),
            task_id=task_id,
            options=options.dict()
        )
        
        try:
            # Create and track processing task
            task = asyncio.create_task(
                self._process_file_internal(file_path, options)
            )
            self._active_tasks[task_id] = task
            
            # Execute with timeout
            timeout = options.timeout_seconds
            result = await asyncio.wait_for(task, timeout=timeout)
            
            processing_time = time.time() - start_time
            
            logger.info(
                "File processing completed",
                file_path=str(file_path),
                task_id=task_id,
                processing_time=processing_time,
                success=result.success
            )
            
            return ProcessingResult(
                success=result.success,
                file_path=str(file_path),
                processing_time=processing_time,
                data=result.data,
                error_message=result.error_message,
                warnings=result.warnings
            )
            
        except asyncio.TimeoutError:
            error_msg = f"Processing timeout after {options.timeout_seconds} seconds"
            logger.error("File processing timeout", file_path=str(file_path), task_id=task_id)
            
            return ProcessingResult(
                success=False,
                file_path=str(file_path),
                processing_time=time.time() - start_time,
                error_message=error_msg
            )
            
        except Exception as e:
            error_msg = f"Processing failed: {str(e)}"
            logger.error(
                "File processing failed",
                file_path=str(file_path),
                task_id=task_id,
                error=str(e)
            )
            
            return ProcessingResult(
                success=False,
                file_path=str(file_path),
                processing_time=time.time() - start_time,
                error_message=error_msg
            )
            
        finally:
            # Remove completed task
            self._active_tasks.pop(task_id, None)
    
    async def _process_file_internal(
        self,
        file_path: Path,
        options: ProcessingOptions
    ) -> ProcessingResult:
        """Internal file processing implementation."""
        warnings = []
        
        try:
            # Step 1: Validate input file
            logger.debug("Validating input file", file_path=str(file_path))
            file_input = await self.validator.validate_file(file_path, options)
            
            # Step 2: Extract Excel data
            logger.debug("Extracting Excel data", file_path=str(file_path))
            metadata, connections = await self._extract_excel_data(file_input)
            
            if not connections:
                warnings.append("No Power Query connections found in file")
            
            # Step 3: Parse M code
            logger.debug("Parsing M code", connection_count=len(connections))
            parsed_code = await self._parse_m_code(connections)
            
            # Step 4: Analyze dependencies (if enabled)
            dependencies = None
            if options.include_dependency_analysis and parsed_code:
                logger.debug("Analyzing dependencies")
                dependencies = await self._analyze_dependencies(parsed_code)
            
            # Step 5: Security scan (if enabled)
            security_report = None
            if options.include_security_scan:
                logger.debug("Performing security scan")
                security_report = await self._perform_security_scan(connections, parsed_code)
            
            # Step 6: Generate consolidated report
            logger.debug("Generating consolidated report")
            report = ConsolidatedReport(
                metadata=metadata,
                queries=connections,
                parsed_code=parsed_code,
                dependencies=dependencies,
                security=security_report,
                statistics=self._calculate_statistics(connections, parsed_code, dependencies),
                processing_options=options
            )
            
            return ProcessingResult(
                success=True,
                file_path=str(file_path),
                processing_time=0.0,  # Will be set by caller
                data=report,
                warnings=warnings
            )
            
        except Exception as e:
            logger.error("Internal processing failed", error=str(e))
            raise
    
    async def _extract_excel_data(
        self,
        file_input: FileInput
    ) -> tuple[ExcelMetadata, List[PowerQueryConnection]]:
        """Extract Excel metadata and Power Query connections."""
        try:
            # Check cache first
            cache_key = f"excel_data_{file_input.checksum}"
            cached_data = await self.cache_manager.get(cache_key)
            
            if cached_data:
                logger.debug("Using cached Excel data")
                return cached_data["metadata"], cached_data["connections"]
            
            # Extract fresh data
            metadata = await self.excel_extractor.extract_metadata(file_input.file_path)
            connections = await self.excel_extractor.extract_connections(file_input.file_path)
            
            # Cache the results
            cache_data = {"metadata": metadata, "connections": connections}
            await self.cache_manager.set(cache_key, cache_data)
            
            return metadata, connections
            
        except Exception as e:
            raise ExtractionError(f"Excel data extraction failed: {e}", str(file_input.file_path))
    
    async def _parse_m_code(
        self,
        connections: List[PowerQueryConnection]
    ) -> List[MCodeAST]:
        """Parse M code from Power Query connections."""
        try:
            parsed_code = []
            
            for connection in connections:
                if connection.m_code_raw:
                    try:
                        ast = await self.m_parser.parse_code(
                            connection.m_code_raw,
                            connection.connection_id
                        )
                        parsed_code.append(ast)
                    except Exception as e:
                        logger.warning(
                            "Failed to parse M code for connection",
                            connection_id=connection.connection_id,
                            error=str(e)
                        )
            
            return parsed_code
            
        except Exception as e:
            raise ParsingError(f"M code parsing failed: {e}")
    
    async def _analyze_dependencies(
        self,
        parsed_code: List[MCodeAST]
    ) -> DependencyGraph:
        """Analyze query dependencies."""
        try:
            return await self.dependency_analyzer.build_dependency_graph(parsed_code)
        except Exception as e:
            raise DependencyAnalysisError(f"Dependency analysis failed: {e}")
    
    async def _perform_security_scan(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST]
    ) -> SecurityReport:
        """Perform security vulnerability scan."""
        try:
            return await self.security_analyzer.scan_all(connections, parsed_code)
        except Exception as e:
            raise SecurityScanError(f"Security scan failed: {e}")
    
    def _calculate_statistics(
        self,
        connections: List[PowerQueryConnection],
        parsed_code: List[MCodeAST],
        dependencies: Optional[DependencyGraph]
    ) -> Dict[str, Any]:
        """Calculate processing statistics."""
        stats = {
            "total_connections": len(connections),
            "parsed_queries": len(parsed_code),
            "connection_types": {},
            "functions_used": set(),
            "data_sources": set(),
        }
        
        # Count connection types
        for conn in connections:
            conn_type = conn.connection_type
            stats["connection_types"][conn_type] = stats["connection_types"].get(conn_type, 0) + 1
        
        # Aggregate functions and data sources
        for ast in parsed_code:
            stats["functions_used"].update(ast.functions_used)
            stats["data_sources"].update(ast.data_sources)
        
        # Convert sets to lists for JSON serialization
        stats["functions_used"] = list(stats["functions_used"])
        stats["data_sources"] = list(stats["data_sources"])
        
        # Add dependency statistics
        if dependencies:
            stats["dependency_stats"] = {
                "total_nodes": len(dependencies.nodes),
                "total_edges": len(dependencies.edges),
                "cycles_detected": len(dependencies.cycles),
                "root_queries": len(dependencies.root_queries),
                "leaf_queries": len(dependencies.leaf_queries),
            }
        
        return stats
    
    async def process_batch(
        self,
        file_paths: List[Path],
        options: Optional[ProcessingOptions] = None
    ) -> List[ProcessingResult]:
        """
        Process multiple Excel files concurrently.
        
        Args:
            file_paths: List of file paths to process
            options: Processing options
            
        Returns:
            List of processing results
        """
        if not self._initialized:
            await self.initialize()
        
        if options is None:
            options = ProcessingOptions()
        
        logger.info("Starting batch processing", file_count=len(file_paths))
        
        # Create semaphore to limit concurrent processing
        max_concurrent = self.config.get("processing.concurrent_files", 5)
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def process_with_semaphore(file_path: Path) -> ProcessingResult:
            async with semaphore:
                return await self.process_file(file_path, options)
        
        # Process all files concurrently
        tasks = [process_with_semaphore(path) for path in file_paths]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Convert exceptions to failed results
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append(
                    ProcessingResult(
                        success=False,
                        file_path=str(file_paths[i]),
                        processing_time=0.0,
                        error_message=f"Processing failed: {result}"
                    )
                )
            else:
                processed_results.append(result)
        
        successful = sum(1 for r in processed_results if r.success)
        logger.info(
            "Batch processing completed",
            total_files=len(file_paths),
            successful=successful,
            failed=len(file_paths) - successful
        )
        
        return processed_results
"""
Comprehensive Report Generator Example for Excel Power Query Extractor.

This example demonstrates the full capabilities of the report generation system,
including multiple formats, customization, performance optimization, and advanced features.
"""

import asyncio
from datetime import datetime
from pathlib import Path

from src.excel_pq_extractor.core.models import (
    ConsolidatedReport, ExcelMetadata, FileInput, PowerQueryConnection,
    MCodeAST, DependencyGraph, QueryDependency, SecurityReport, SecurityFinding,
    ProcessingOptions
)
from src.excel_pq_extractor.reporters import (
    ReportManager, ReportCustomization, ReportFilter, BrandingConfig, ContentConfig,
    FilterPresets, BrandingThemes, ProgressInfo
)
from src.excel_pq_extractor.utils.config import ConfigurationManager


async def create_sample_data() -> ConsolidatedReport:
    """Create sample consolidated report data for demonstration."""
    
    # Create file input
    file_input = FileInput(
        file_path=Path("examples/sample_workbook.xlsx"),
        file_size=2048000,  # 2MB
        file_type=".xlsx",
        checksum="abc123def456",
        timestamp=datetime.now()
    )
    
    # Create metadata
    metadata = ExcelMetadata(
        file_info=file_input,
        workbook_properties={"title": "Sample Workbook", "subject": "Power Query Analysis"},
        worksheet_count=5,
        worksheet_names=["Sales", "Products", "Customers", "Orders", "Dashboard"],
        has_macros=True,
        has_external_connections=True,
        creation_date=datetime(2024, 1, 15),
        last_modified=datetime(2024, 8, 1),
        author="Data Analyst",
        application="Microsoft Excel"
    )
    
    # Create sample queries
    queries = [
        PowerQueryConnection(
            connection_id="query_001",
            name="Sales_Data_Import",
            description="Import sales data from SQL Server database",
            connection_type="query",
            source_info={"server": "sql-server-01", "database": "SalesDB"},
            last_refresh=datetime(2024, 8, 1, 9, 30),
            refresh_status="success",
            m_code_raw='''let
    Source = Sql.Database("sql-server-01", "SalesDB"),
    Sales = Source{[Schema="dbo",Item="Sales"]}[Data],
    FilteredRows = Table.SelectRows(Sales, each [SaleDate] >= #date(2024, 1, 1)),
    AddedColumns = Table.AddColumn(FilteredRows, "Year", each Date.Year([SaleDate]))
in
    AddedColumns'''
        ),
        PowerQueryConnection(
            connection_id="query_002",
            name="Product_Lookup",
            description="Product master data from Excel file",
            connection_type="table",
            source_info={"file": "products.xlsx", "sheet": "Products"},
            last_refresh=datetime(2024, 8, 1, 9, 35),
            refresh_status="success",
            m_code_raw='''let
    Source = Excel.Workbook(File.Contents("C:\\Data\\products.xlsx"), null, true),
    Products_Sheet = Source{[Item="Products",Kind="Sheet"]}[Data],
    PromotedHeaders = Table.PromoteHeaders(Products_Sheet, [PromoteAllScalars=true])
in
    PromotedHeaders'''
        ),
        PowerQueryConnection(
            connection_id="query_003",
            name="Sales_Analysis",
            description="Combined sales analysis with product information",
            connection_type="query",
            source_info={"dependencies": ["query_001", "query_002"]},
            last_refresh=datetime(2024, 8, 1, 9, 40),
            refresh_status="success",
            m_code_raw='''let
    Sales = Sales_Data_Import,
    Products = Product_Lookup,
    MergedTables = Table.NestedJoin(Sales, {"ProductID"}, Products, {"ProductID"}, "Products", JoinKind.LeftOuter),
    ExpandedProducts = Table.ExpandTableColumn(MergedTables, "Products", {"ProductName", "Category"}, {"ProductName", "Category"}),
    GroupedData = Table.Group(ExpandedProducts, {"Category", "Year"}, {{"TotalSales", each List.Sum([SalesAmount]), type number}})
in
    GroupedData'''
        )
    ]
    
    # Create parsed code AST
    parsed_code = [
        MCodeAST(
            connection_id="query_001",
            raw_code=queries[0].m_code_raw,
            variables=["Source", "Sales", "FilteredRows", "AddedColumns"],
            functions_used=["Sql.Database", "Table.SelectRows", "Table.AddColumn", "Date.Year"],
            data_sources=["sql-server-01.SalesDB.dbo.Sales"],
            parameters=[],
            steps=[
                {"step_name": "Source", "expression": 'Sql.Database("sql-server-01", "SalesDB")'},
                {"step_name": "Sales", "expression": 'Source{[Schema="dbo",Item="Sales"]}[Data]'},
                {"step_name": "FilteredRows", "expression": 'Table.SelectRows(Sales, each [SaleDate] >= #date(2024, 1, 1))'},
                {"step_name": "AddedColumns", "expression": 'Table.AddColumn(FilteredRows, "Year", each Date.Year([SaleDate]))'}
            ]
        ),
        MCodeAST(
            connection_id="query_002",
            raw_code=queries[1].m_code_raw,
            variables=["Source", "Products_Sheet", "PromotedHeaders"],
            functions_used=["Excel.Workbook", "File.Contents", "Table.PromoteHeaders"],
            data_sources=["C:\\Data\\products.xlsx"],
            parameters=[],
            steps=[
                {"step_name": "Source", "expression": 'Excel.Workbook(File.Contents("C:\\Data\\products.xlsx"), null, true)'},
                {"step_name": "Products_Sheet", "expression": 'Source{[Item="Products",Kind="Sheet"]}[Data]'},
                {"step_name": "PromotedHeaders", "expression": 'Table.PromoteHeaders(Products_Sheet, [PromoteAllScalars=true])'}
            ]
        ),
        MCodeAST(
            connection_id="query_003",
            raw_code=queries[2].m_code_raw,
            variables=["Sales", "Products", "MergedTables", "ExpandedProducts", "GroupedData"],
            functions_used=["Table.NestedJoin", "Table.ExpandTableColumn", "Table.Group", "List.Sum"],
            data_sources=["Sales_Data_Import", "Product_Lookup"],
            parameters=[],
            steps=[
                {"step_name": "Sales", "expression": "Sales_Data_Import"},
                {"step_name": "Products", "expression": "Product_Lookup"},
                {"step_name": "MergedTables", "expression": 'Table.NestedJoin(Sales, {"ProductID"}, Products, {"ProductID"}, "Products", JoinKind.LeftOuter)'},
                {"step_name": "ExpandedProducts", "expression": 'Table.ExpandTableColumn(MergedTables, "Products", {"ProductName", "Category"}, {"ProductName", "Category"})'},
                {"step_name": "GroupedData", "expression": 'Table.Group(ExpandedProducts, {"Category", "Year"}, {{"TotalSales", each List.Sum([SalesAmount]), type number}})'}
            ]
        )
    ]
    
    # Create dependency graph
    dependencies = DependencyGraph(
        nodes=["query_001", "query_002", "query_003"],
        edges=[
            QueryDependency(source_query="query_001", target_query="query_003", dependency_type="reference", strength=0.8),
            QueryDependency(source_query="query_002", target_query="query_003", dependency_type="reference", strength=0.6)
        ],
        cycles=[],
        root_queries=["query_001", "query_002"],
        leaf_queries=["query_003"],
        depth_levels={"query_001": 0, "query_002": 0, "query_003": 1}
    )
    
    # Create security findings
    security_findings = [
        SecurityFinding(
            finding_id="SEC_001",
            severity="medium",
            category="hardcoded_credentials",
            description="Hardcoded file path detected in M code",
            location="query_002:line_2",
            recommendation="Use parameters or environment variables for file paths",
            pattern_matched="C:\\\\Data\\\\products.xlsx",
            confidence=0.85
        ),
        SecurityFinding(
            finding_id="SEC_002",
            severity="low",
            category="data_exposure",
            description="Direct database connection without encryption specification",
            location="query_001:line_2",
            recommendation="Ensure SSL/TLS encryption is enabled for database connections",
            pattern_matched="Sql.Database",
            confidence=0.70
        )
    ]
    
    security_report = SecurityReport(
        findings=security_findings,
        risk_score=3.2,
        scan_timestamp=datetime.now(),
        patterns_used=["hardcoded_paths", "database_connections"]
    )
    
    # Create processing options
    processing_options = ProcessingOptions(
        include_security_scan=True,
        include_dependency_analysis=True,
        include_performance_analysis=True,
        output_formats=["json", "html", "excel", "pdf", "csv", "markdown"],
        max_file_size_mb=50,
        timeout_seconds=1800,
        enable_caching=True
    )
    
    # Create statistics
    statistics = {
        "processing_time_seconds": 45.2,
        "queries_processed": 3,
        "functions_analyzed": 12,
        "data_sources_identified": 3,
        "security_patterns_checked": 25,
        "memory_usage_mb": 128.5,
        "cache_hits": 8,
        "cache_misses": 4
    }
    
    # Create consolidated report
    return ConsolidatedReport(
        metadata=metadata,
        queries=queries,
        parsed_code=parsed_code,
        dependencies=dependencies,
        security=security_report,
        statistics=statistics,
        generation_timestamp=datetime.now(),
        processing_options=processing_options
    )


def progress_callback(progress: ProgressInfo) -> None:
    """Progress callback function for demonstration."""
    print(f"Progress: {progress.progress_percentage:.1f}% - {progress.current_step}")
    if progress.estimated_remaining:
        print(f"  Estimated remaining: {progress.estimated_remaining:.1f} seconds")
    if progress.memory_usage_mb:
        print(f"  Memory usage: {progress.memory_usage_mb:.1f} MB")


async def demonstrate_basic_report_generation():
    """Demonstrate basic report generation in multiple formats."""
    print("=== Basic Report Generation Demo ===")
    
    # Create configuration
    config = ConfigurationManager()
    
    # Initialize report manager
    report_manager = ReportManager(config)
    await report_manager.initialize()
    
    try:
        # Create sample data
        data = await create_sample_data()
        
        # Generate reports in all formats
        formats = ["json", "html", "excel", "pdf", "csv", "markdown"]
        results = await report_manager.generate_reports(
            data=data,
            formats=formats,
            output_prefix="basic_demo",
            progress_callback=progress_callback
        )
        
        print(f"\nGenerated {len(results)} reports:")
        for format_name, output_path in results.items():
            print(f"  {format_name.upper()}: {output_path}")
        
    finally:
        await report_manager.cleanup()


async def demonstrate_customized_reports():
    """Demonstrate customized report generation with filtering and branding."""
    print("\n=== Customized Report Generation Demo ===")
    
    # Create configuration
    config = ConfigurationManager()
    
    # Initialize report manager
    report_manager = ReportManager(config)
    await report_manager.initialize()
    
    try:
        # Create sample data
        data = await create_sample_data()
        
        # Create custom branding
        branding = BrandingThemes.corporate_blue()
        branding.company_name = "Acme Corporation"
        branding.company_website = "https://www.acme.com"
        
        # Create content configuration
        content = ContentConfig(
            include_executive_summary=True,
            include_detailed_queries=False,  # Exclude detailed queries for executive report
            summary_level="brief",
            max_queries_in_summary=10,
            include_charts=True
        )
        
        # Create filter for high-risk items only
        filters = FilterPresets.high_risk_only()
        
        # Create customization
        customization = ReportCustomization(
            filters=filters,
            branding=branding,
            content=content,
            language="en",
            output_filename_template="executive_report_{timestamp}"
        )
        
        # Generate customized reports
        results = await report_manager.generate_reports(
            data=data,
            formats=["pdf", "html"],
            output_prefix="executive",
            customization=customization,
            progress_callback=progress_callback
        )
        
        print(f"\nGenerated {len(results)} customized reports:")
        for format_name, output_path in results.items():
            print(f"  {format_name.upper()}: {output_path}")
        
    finally:
        await report_manager.cleanup()


async def demonstrate_multilingual_reports():
    """Demonstrate multi-language report generation."""
    print("\n=== Multi-language Report Generation Demo ===")
    
    # Create configuration
    config = ConfigurationManager()
    
    # Initialize report manager
    report_manager = ReportManager(config)
    await report_manager.initialize()
    
    try:
        # Create sample data
        data = await create_sample_data()
        
        # Generate reports in different languages
        languages = ["en", "pt-br"]
        
        for language in languages:
            # Create language-specific customization
            customization = ReportCustomization(
                language=language,
                output_filename_template=f"report_{language}_{{timestamp}}"
            )
            
            # Generate reports
            results = await report_manager.generate_reports(
                data=data,
                formats=["html", "markdown"],
                output_prefix=f"multilingual_{language}",
                customization=customization
            )
            
            print(f"\nGenerated reports in {language.upper()}:")
            for format_name, output_path in results.items():
                print(f"  {format_name.upper()}: {output_path}")
        
    finally:
        await report_manager.cleanup()


async def demonstrate_comparison_reports():
    """Demonstrate comparison report generation."""
    print("\n=== Comparison Report Generation Demo ===")
    
    # Create configuration
    config = ConfigurationManager()
    
    # Initialize report manager
    report_manager = ReportManager(config)
    await report_manager.initialize()
    
    try:
        # Create "before" data
        data_before = await create_sample_data()
        
        # Create "after" data with modifications
        data_after = await create_sample_data()
        
        # Modify the "after" data to simulate changes
        # Add a new query
        new_query = PowerQueryConnection(
            connection_id="query_004",
            name="Customer_Analysis",
            description="New customer analysis query",
            connection_type="query",
            source_info={"dependencies": ["query_001"]},
            last_refresh=datetime.now(),
            refresh_status="success",
            m_code_raw="let Source = Sales_Data_Import in Source"
        )
        data_after.queries.append(new_query)
        
        # Modify existing query
        data_after.queries[0].m_code_raw += "\n// Added comment for demonstration"
        
        # Add security finding
        new_finding = SecurityFinding(
            finding_id="SEC_003",
            severity="high",
            category="sql_injection",
            description="Potential SQL injection vulnerability detected",
            location="query_004:line_1",
            recommendation="Use parameterized queries",
            confidence=0.90
        )
        data_after.security.findings.append(new_finding)
        data_after.security.risk_score = 6.8
        
        # Generate comparison reports
        results = await report_manager.generate_comparison_report(
            data_before=data_before,
            data_after=data_after,
            formats=["html", "markdown", "json"],
            output_prefix="comparison_demo"
        )
        
        print(f"\nGenerated {len(results)} comparison reports:")
        for format_name, output_path in results.items():
            print(f"  {format_name.upper()}: {output_path}")
        
    finally:
        await report_manager.cleanup()


async def demonstrate_performance_optimization():
    """Demonstrate performance optimization features."""
    print("\n=== Performance Optimization Demo ===")
    
    # Create configuration with performance settings
    config = ConfigurationManager()
    
    # Initialize report manager
    report_manager = ReportManager(config)
    await report_manager.initialize()
    
    try:
        # Create larger sample data for performance testing
        data = await create_sample_data()
        
        # Duplicate queries to simulate larger dataset
        original_queries = data.queries.copy()
        for i in range(10):  # Create 30 total queries
            for j, query in enumerate(original_queries):
                new_query = PowerQueryConnection(
                    connection_id=f"query_{i:03d}_{j:03d}",
                    name=f"{query.name}_Copy_{i}_{j}",
                    description=f"Copy {i}.{j} of {query.description}",
                    connection_type=query.connection_type,
                    source_info=query.source_info.copy(),
                    last_refresh=query.last_refresh,
                    refresh_status=query.refresh_status,
                    m_code_raw=query.m_code_raw
                )
                data.queries.append(new_query)
        
        print(f"Processing {len(data.queries)} queries with performance optimization...")
        
        # Generate reports with performance optimization
        start_time = datetime.now()
        
        results = await report_manager.generate_reports(
            data=data,
            formats=["json", "csv", "html"],
            output_prefix="performance_demo",
            progress_callback=progress_callback
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        print(f"\nPerformance optimization completed in {processing_time:.2f} seconds")
        print(f"Generated {len(results)} reports:")
        for format_name, output_path in results.items():
            file_size = output_path.stat().st_size / 1024  # KB
            print(f"  {format_name.upper()}: {output_path} ({file_size:.1f} KB)")
        
    finally:
        await report_manager.cleanup()


async def demonstrate_configuration_validation():
    """Demonstrate configuration validation."""
    print("\n=== Configuration Validation Demo ===")
    
    # Create configuration
    config = ConfigurationManager()
    
    # Initialize report manager
    report_manager = ReportManager(config)
    await report_manager.initialize()
    
    try:
        # Validate configuration
        validation_results = await report_manager.validate_configuration()
        
        print("Configuration Validation Results:")
        print(f"  Valid: {validation_results['valid']}")
        print(f"  Supported formats: {validation_results['info']['supported_formats']}")
        print(f"  Template directory: {validation_results['info']['template_dir']}")
        print(f"  Output directory: {validation_results['info']['output_dir']}")
        
        if validation_results['errors']:
            print("  Errors:")
            for error in validation_results['errors']:
                print(f"    - {error}")
        
        if validation_results['warnings']:
            print("  Warnings:")
            for warning in validation_results['warnings']:
                print(f"    - {warning}")
        
        # Get reporter information
        reporter_info = report_manager.get_reporter_info()
        print("\nReporter Information:")
        for format_name, info in reporter_info.items():
            print(f"  {format_name.upper()}:")
            print(f"    Class: {info['class']}")
            print(f"    Initialized: {info['initialized']}")
        
    finally:
        await report_manager.cleanup()


async def main():
    """Main demonstration function."""
    print("Excel Power Query Extractor - Comprehensive Report Generator Demo")
    print("=" * 70)
    
    # Create output directory
    output_dir = Path("output/demo")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        # Run all demonstrations
        await demonstrate_basic_report_generation()
        await demonstrate_customized_reports()
        await demonstrate_multilingual_reports()
        await demonstrate_comparison_reports()
        await demonstrate_performance_optimization()
        await demonstrate_configuration_validation()
        
        print(f"\n{'=' * 70}")
        print("Demo completed successfully!")
        print(f"All reports have been generated in: {output_dir.absolute()}")
        print("\nKey features demonstrated:")
        print("✓ Multiple output formats (JSON, HTML, Excel, PDF, CSV, Markdown)")
        print("✓ Template-based customization with Jinja2")
        print("✓ Branding and styling customization")
        print("✓ Content filtering and selection")
        print("✓ Multi-language support (EN, PT-BR)")
        print("✓ Performance optimization with streaming and parallel processing")
        print("✓ Progress tracking and monitoring")
        print("✓ Comparison report generation")
        print("✓ Configuration validation")
        print("✓ Comprehensive error handling and logging")
        
    except Exception as e:
        print(f"\nDemo failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
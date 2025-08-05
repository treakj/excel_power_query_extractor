"""
Example usage of the Comprehensive Dependency Analyzer.

This example demonstrates how to use the enhanced dependency analyzer
to analyze Power Query dependencies with advanced features like
circular dependency detection, impact analysis, and optimization recommendations.
"""

import asyncio
from datetime import datetime
from pathlib import Path

from src.excel_pq_extractor.analyzers.dependency_analyzer import ComprehensiveDependencyAnalyzer
from src.excel_pq_extractor.analyzers.dependency_performance import PerformanceOptimizer, IncrementalAnalyzer
from src.excel_pq_extractor.core.models import PowerQueryConnection
from src.excel_pq_extractor.utils.config import ConfigurationManager
from src.excel_pq_extractor.utils.cache import CacheManager


async def main():
    """Main example function."""
    print("=== Comprehensive Dependency Analysis Example ===\n")
    
    # Initialize configuration and cache
    config_manager = ConfigurationManager()
    cache_manager = CacheManager()
    
    # Create analyzer with performance optimization
    analyzer = ComprehensiveDependencyAnalyzer(config_manager, cache_manager)
    performance_optimizer = PerformanceOptimizer(config_manager)
    incremental_analyzer = IncrementalAnalyzer(performance_optimizer)
    
    # Sample Power Query connections
    connections = create_sample_connections()
    
    print(f"Analyzing {len(connections)} Power Query connections...\n")
    
    # 1. Basic Comprehensive Analysis
    print("1. Performing comprehensive dependency analysis...")
    start_time = datetime.now()
    
    graph, nodes = await analyzer.analyze_comprehensive_dependencies(connections)
    
    analysis_time = (datetime.now() - start_time).total_seconds()
    print(f"   Analysis completed in {analysis_time:.2f} seconds")
    print(f"   Found {len(graph.nodes)} queries with {len(graph.edges)} dependencies")
    print(f"   Detected {len(graph.cycles)} circular dependencies")
    print(f"   Root queries: {len(graph.root_queries)}")
    print(f"   Leaf queries: {len(graph.leaf_queries)}\n")
    
    # 2. Circular Dependency Analysis
    print("2. Analyzing circular dependencies...")
    circular_deps = await analyzer._detect_enhanced_circular_dependencies(graph, nodes)
    
    if circular_deps:
        for i, cycle_info in enumerate(circular_deps):
            print(f"   Circular Dependency {i+1}:")
            print(f"     Path: {' -> '.join(cycle_info.cycle_path)}")
            print(f"     Severity: {cycle_info.severity}")
            print(f"     Impact Score: {cycle_info.impact_score:.2f}")
            print(f"     Affected Queries: {len(cycle_info.affected_queries)}")
            
            if cycle_info.breaking_suggestions:
                print(f"     Breaking Suggestions:")
                for suggestion in cycle_info.breaking_suggestions[:2]:  # Show first 2
                    print(f"       - {suggestion['description']}")
            print()
    else:
        print("   No circular dependencies found.\n")
    
    # 3. Impact Analysis
    print("3. Performing impact analysis...")
    
    # Analyze impact for a key query
    key_query = "ProcessedData" if "ProcessedData" in nodes else list(nodes.keys())[0]
    impact_analysis = await analyzer.analyze_dependency_impact(graph, nodes, key_query)
    
    print(f"   Impact Analysis for '{key_query}':")
    print(f"     Direct Dependents: {len(impact_analysis.direct_dependents)}")
    print(f"     Indirect Dependents: {len(impact_analysis.indirect_dependents)}")
    print(f"     Total Affected: {impact_analysis.total_affected_queries}")
    print(f"     Risk Level: {impact_analysis.risk_level}")
    print(f"     Performance Impact: {impact_analysis.performance_impact}")
    print(f"     Breaking Change Risk: {impact_analysis.breaking_change_risk:.2f}")
    
    if impact_analysis.optimization_opportunities:
        print(f"     Optimization Opportunities:")
        for opp in impact_analysis.optimization_opportunities[:2]:
            print(f"       - {opp['description']}")
    print()
    
    # 4. Node Health and Performance Metrics
    print("4. Analyzing node health and performance...")
    
    high_complexity_nodes = [
        name for name, node in nodes.items() 
        if node.complexity_score > 0.5
    ]
    
    low_health_nodes = [
        name for name, node in nodes.items()
        if node.health_score < 0.8
    ]
    
    print(f"   High Complexity Queries ({len(high_complexity_nodes)}):")
    for name in high_complexity_nodes[:3]:  # Show first 3
        node = nodes[name]
        print(f"     - {name}: Complexity={node.complexity_score:.2f}, Health={node.health_score:.2f}")
    
    if low_health_nodes:
        print(f"   Low Health Queries ({len(low_health_nodes)}):")
        for name in low_health_nodes[:3]:
            node = nodes[name]
            print(f"     - {name}: Health={node.health_score:.2f}")
            if node.optimization_opportunities:
                print(f"       Recommendations: {node.optimization_opportunities[0]}")
    print()
    
    # 5. Optimization Recommendations
    print("5. Generating optimization recommendations...")
    
    optimizations = await analyzer.generate_dependency_optimizations(graph, nodes)
    
    if optimizations:
        print(f"   Found {len(optimizations)} optimization opportunities:")
        for i, opt in enumerate(optimizations[:3]):  # Show first 3
            print(f"     {i+1}. {opt.optimization_type.replace('_', ' ').title()}")
            print(f"        Description: {opt.description}")
            print(f"        Benefit: {opt.estimated_benefit}")
            print(f"        Complexity: {opt.implementation_complexity}")
            print(f"        Risk: {opt.risk_level}")
            print()
    else:
        print("   No optimization opportunities found.\n")
    
    # 6. Visualization Data Generation
    print("6. Generating visualization data...")
    
    viz_data = await analyzer.generate_visualization_data(graph, nodes)
    
    print(f"   Visualization data generated:")
    print(f"     Nodes: {len(viz_data['nodes'])}")
    print(f"     Edges: {len(viz_data['edges'])}")
    print(f"     Clusters: {len(viz_data['clusters'])}")
    print(f"     Layout Types: {list(viz_data['layouts'].keys())}")
    
    metrics = viz_data['metrics']
    print(f"     Graph Metrics:")
    print(f"       - Max Depth: {metrics['max_depth']}")
    print(f"       - Average Complexity: {metrics['average_complexity']:.2f}")
    print(f"       - Average Health: {metrics['average_health']:.2f}")
    print()
    
    # 7. Export Capabilities
    print("7. Demonstrating export capabilities...")
    
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    # Export to different formats
    await analyzer.export_to_graphml(graph, nodes, str(output_dir / "dependencies.graphml"))
    await analyzer.export_to_dot(graph, nodes, str(output_dir / "dependencies.dot"))
    
    print(f"   Exported dependency graph to:")
    print(f"     - GraphML: {output_dir / 'dependencies.graphml'}")
    print(f"     - DOT: {output_dir / 'dependencies.dot'}")
    print()
    
    # 8. Performance Optimization Demo
    print("8. Demonstrating performance optimization...")
    
    # Show cache statistics
    cache_stats = performance_optimizer.cache.get_stats()
    print(f"   Cache Statistics:")
    print(f"     Entries: {cache_stats['entries']}")
    print(f"     Size: {cache_stats['size_mb']:.2f} MB")
    print(f"     Utilization: {cache_stats['utilization']:.1%}")
    
    # Show performance summary
    perf_summary = performance_optimizer.get_performance_summary()
    if perf_summary:
        print(f"   Performance Summary:")
        print(f"     Total Operations: {perf_summary.get('total_operations', 0)}")
        print(f"     Total Time: {perf_summary.get('total_time', 0):.2f}s")
        print(f"     Average Time: {perf_summary.get('average_time', 0):.2f}s")
    print()
    
    # 9. Incremental Analysis Demo
    print("9. Demonstrating incremental analysis...")
    
    # Simulate a change
    modified_connections = connections.copy()
    if modified_connections:
        # Modify the first connection
        modified_connections[0].m_code_raw += "\n// Modified for incremental test"
    
    # Perform incremental analysis
    start_time = datetime.now()
    incremental_graph, incremental_nodes = await incremental_analyzer.incremental_update(
        modified_connections, analyzer
    )
    incremental_time = (datetime.now() - start_time).total_seconds()
    
    print(f"   Incremental analysis completed in {incremental_time:.2f} seconds")
    print(f"   (Compare to full analysis: {analysis_time:.2f} seconds)")
    print()
    
    print("=== Analysis Complete ===")
    
    # Cleanup
    await analyzer.cleanup()


def create_sample_connections():
    """Create sample Power Query connections for demonstration."""
    return [
        PowerQueryConnection(
            connection_id="conn1",
            name="SourceData",
            connection_type="table",
            last_refresh=datetime.now(),
            m_code_raw="""
            let
                Source = Excel.Workbook(File.Contents("C:\\data\\sales.xlsx")),
                SalesTable = Source{[Item="Sales",Kind="Sheet"]}[Data],
                PromotedHeaders = Table.PromoteHeaders(SalesTable, [PromoteAllScalars=true]),
                ChangedType = Table.TransformColumnTypes(PromotedHeaders,{
                    {"Date", type date}, 
                    {"Amount", type number}, 
                    {"Customer", type text},
                    {"Product", type text}
                })
            in
                ChangedType
            """
        ),
        PowerQueryConnection(
            connection_id="conn2",
            name="ProcessedData", 
            connection_type="table",
            last_refresh=datetime.now(),
            m_code_raw="""
            let
                Source = SourceData,
                FilteredRows = Table.SelectRows(Source, each [Amount] > 100),
                AddedCategory = Table.AddColumn(FilteredRows, "Category", each 
                    if [Amount] > 1000 then "High Value"
                    else if [Amount] > 500 then "Medium Value"
                    else "Low Value"
                ),
                AddedQuarter = Table.AddColumn(AddedCategory, "Quarter", each 
                    "Q" & Number.ToText(Date.QuarterOfYear([Date]))
                )
            in
                AddedQuarter
            """
        ),
        PowerQueryConnection(
            connection_id="conn3",
            name="CustomerSummary",
            connection_type="table",
            last_refresh=datetime.now(),
            m_code_raw="""
            let
                Source = ProcessedData,
                GroupedByCustomer = Table.Group(Source, {"Customer"}, {
                    {"TotalAmount", each List.Sum([Amount]), type number},
                    {"OrderCount", each Table.RowCount(_), Int64.Type},
                    {"AvgAmount", each List.Average([Amount]), type number}
                }),
                SortedByTotal = Table.Sort(GroupedByCustomer, {{"TotalAmount", Order.Descending}})
            in
                SortedByTotal
            """
        ),
        PowerQueryConnection(
            connection_id="conn4",
            name="ProductAnalysis",
            connection_type="table", 
            last_refresh=datetime.now(),
            m_code_raw="""
            let
                Source = ProcessedData,
                GroupedByProduct = Table.Group(Source, {"Product", "Category"}, {
                    {"Revenue", each List.Sum([Amount]), type number},
                    {"Units", each Table.RowCount(_), Int64.Type}
                }),
                AddedMargin = Table.AddColumn(GroupedByProduct, "EstimatedMargin", each 
                    [Revenue] * 0.3
                )
            in
                AddedMargin
            """
        ),
        PowerQueryConnection(
            connection_id="conn5",
            name="Dashboard",
            connection_type="table",
            last_refresh=datetime.now(),
            m_code_raw="""
            let
                CustomerData = CustomerSummary,
                ProductData = ProductAnalysis,
                TopCustomers = Table.FirstN(CustomerData, 10),
                TopProducts = Table.FirstN(Table.Sort(ProductData, {{"Revenue", Order.Descending}}), 10),
                CombinedMetrics = Table.FromRecords({
                    [Metric = "Total Customers", Value = Table.RowCount(CustomerData)],
                    [Metric = "Total Products", Value = Table.RowCount(ProductData)],
                    [Metric = "Top Customer Revenue", Value = List.Max(CustomerData[TotalAmount])],
                    [Metric = "Top Product Revenue", Value = List.Max(ProductData[Revenue])]
                })
            in
                CombinedMetrics
            """
        ),
        PowerQueryConnection(
            connection_id="conn6",
            name="CircularA",
            connection_type="table",
            last_refresh=datetime.now(),
            m_code_raw="""
            let
                Source = CircularB,
                AddedColumn = Table.AddColumn(Source, "FromA", each "ProcessedByA")
            in
                AddedColumn
            """
        ),
        PowerQueryConnection(
            connection_id="conn7",
            name="CircularB",
            connection_type="table",
            last_refresh=datetime.now(),
            m_code_raw="""
            let
                Source = CircularA,
                AddedColumn = Table.AddColumn(Source, "FromB", each "ProcessedByB")
            in
                AddedColumn
            """
        )
    ]


if __name__ == "__main__":
    asyncio.run(main())
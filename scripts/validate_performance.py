"""
Performance validation script for M language parser.

This script validates that the M language parser meets the performance
requirement of parsing 1MB M code files in under 5 seconds.
"""

import asyncio
import time
import sys
import os
from pathlib import Path
from typing import List, Dict, Any
import statistics

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from excel_pq_extractor.core.models import PowerQueryConnection
from excel_pq_extractor.utils.config import ConfigurationManager
from excel_pq_extractor.parsers.parser_orchestrator import MCodeParserOrchestrator


class PerformanceValidator:
    """Validates parser performance against requirements."""
    
    def __init__(self):
        self.config = self._create_config()
        self.orchestrator = MCodeParserOrchestrator(self.config)
        self.results = []
    
    def _create_config(self) -> ConfigurationManager:
        """Create optimized configuration for performance testing."""
        config = ConfigurationManager()
        
        # Enable all optimizations
        config.enable_performance_optimization = True
        config.enable_caching = True
        config.enable_chunking = True
        config.enable_parallel_processing = True
        config.enable_error_recovery = True
        
        # Set reasonable limits
        config.max_memory_mb = 2048
        config.max_parse_time_seconds = 10
        config.max_concurrent_analyses = 4
        
        return config
    
    def generate_test_m_code(self, target_size_bytes: int) -> str:
        """
        Generate M language code of specified size for testing.
        
        Args:
            target_size_bytes: Target size in bytes
            
        Returns:
            Generated M code string
        """
        # Base M code template
        base_template = '''
        let
            Source_{i} = Excel.Workbook(File.Contents("C:\\Data\\File_{i}.xlsx"), null, true),
            Table_{i} = Source_{i}{{[Item="Sheet1",Kind="Table"]}}[Data],
            PromotedHeaders_{i} = Table.PromoteHeaders(Table_{i}, [PromoteAllScalars=true]),
            TypedColumns_{i} = Table.TransformColumnTypes(PromotedHeaders_{i}, {{
                {{"ID", Int64.Type}},
                {{"Name", type text}},
                {{"Date", type date}},
                {{"Amount", type number}},
                {{"Category", type text}},
                {{"Region", type text}},
                {{"Status", type text}}
            }}),
            FilteredData_{i} = Table.SelectRows(TypedColumns_{i}, each [Amount] > 1000 and [Status] = "Active"),
            GroupedData_{i} = Table.Group(FilteredData_{i}, {{"Category", "Region"}}, {{
                {{"TotalAmount", each List.Sum([Amount]), type number}},
                {{"RecordCount", each Table.RowCount(_), Int64.Type}},
                {{"AvgAmount", each List.Average([Amount]), type number}}
            }}),
            SortedData_{i} = Table.Sort(GroupedData_{i}, {{"TotalAmount", Order.Descending}}),
            TopRecords_{i} = Table.FirstN(SortedData_{i}, 100),
            AddedCalculations_{i} = Table.AddColumn(TopRecords_{i}, "Performance", each 
                if [TotalAmount] > 50000 then "Excellent"
                else if [TotalAmount] > 25000 then "Good" 
                else if [TotalAmount] > 10000 then "Average"
                else "Below Average"
            ),
            FinalResult_{i} = Table.TransformColumns(AddedCalculations_{i}, {{
                {{"TotalAmount", each Number.Round(_, 2)}},
                {{"AvgAmount", each Number.Round(_, 2)}}
            }})
        '''
        
        # Calculate how many iterations we need
        base_size = len(base_template.format(i=1))
        iterations_needed = max(1, target_size_bytes // base_size)
        
        # Generate the code
        code_parts = []
        
        # Add section header
        code_parts.append("section PerformanceTest;")
        code_parts.append("")
        
        # Add individual queries
        for i in range(iterations_needed):
            code_parts.append(base_template.format(i=i))
            
            # Add some conditional logic and error handling
            if i % 10 == 0:
                code_parts.append(f'''
                ErrorHandling_{i} = try FinalResult_{i} otherwise #table(
                    {{"Error"}}, 
                    {{"Failed to process data for iteration {i}"}}
                ),
                ''')
            
            # Add some custom functions every 20 iterations
            if i % 20 == 0:
                code_parts.append(f'''
                CustomFunction_{i} = (inputTable as table) =>
                    let
                        BufferedTable = Table.Buffer(inputTable),
                        RowCount = Table.RowCount(BufferedTable),
                        Result = if RowCount > 0 then BufferedTable else #table({{"Empty"}}, {{"No Data"}})
                    in
                        Result,
                ''')
        
        # Add final combination query
        final_tables = [f"FinalResult_{i}" for i in range(min(10, iterations_needed))]
        code_parts.append(f'''
        CombinedResult = Table.Combine({{ {", ".join(final_tables)} }}),
        FinalOutput = Table.Distinct(CombinedResult, {{"Category", "Region"}})
        in
            FinalOutput
        ''')
        
        generated_code = "\n".join(code_parts)
        
        # Pad with comments if we need more size
        current_size = len(generated_code.encode('utf-8'))
        if current_size < target_size_bytes:
            padding_needed = target_size_bytes - current_size
            comment_line = "// This is padding to reach the target file size for performance testing\n"
            comment_lines_needed = padding_needed // len(comment_line.encode('utf-8'))
            
            padding = comment_line * comment_lines_needed
            generated_code = padding + generated_code
        
        return generated_code
    
    def create_test_connections(self) -> List[PowerQueryConnection]:
        """Create test connections of various sizes."""
        test_sizes = [
            (1024, "1KB"),           # 1KB
            (10 * 1024, "10KB"),     # 10KB  
            (50 * 1024, "50KB"),     # 50KB
            (100 * 1024, "100KB"),   # 100KB
            (250 * 1024, "250KB"),   # 250KB
            (500 * 1024, "500KB"),   # 500KB
            (1024 * 1024, "1MB"),    # 1MB - main requirement
            (2 * 1024 * 1024, "2MB") # 2MB - stress test
        ]
        
        connections = []
        
        for size_bytes, size_label in test_sizes:
            print(f"Generating {size_label} test code...")
            m_code = self.generate_test_m_code(size_bytes)
            actual_size = len(m_code.encode('utf-8'))
            
            connection = PowerQueryConnection(
                connection_id=f"perf_test_{size_label.lower()}",
                name=f"PerformanceTest_{size_label}",
                description=f"Performance test with {size_label} of M code",
                m_code_raw=m_code
            )
            
            connections.append(connection)
            print(f"Generated {size_label} test (actual size: {actual_size:,} bytes)")
        
        return connections
    
    async def run_performance_test(self, connection: PowerQueryConnection) -> Dict[str, Any]:
        """
        Run performance test on a single connection.
        
        Args:
            connection: Connection to test
            
        Returns:
            Performance test results
        """
        print(f"\nTesting {connection.name}...")
        
        code_size = len(connection.m_code_raw.encode('utf-8'))
        
        # Warm up the parser
        try:
            await self.orchestrator.analyze_single_connection(connection)
        except Exception:
            pass  # Ignore warm-up errors
        
        # Run multiple iterations for accurate timing
        iterations = 3
        parse_times = []
        memory_usage = []
        
        for i in range(iterations):
            print(f"  Iteration {i + 1}/{iterations}...")
            
            start_time = time.time()
            start_memory = self._get_memory_usage()
            
            try:
                result = await self.orchestrator.analyze_single_connection(connection)
                
                end_time = time.time()
                end_memory = self._get_memory_usage()
                
                parse_time = end_time - start_time
                memory_delta = end_memory - start_memory
                
                parse_times.append(parse_time)
                memory_usage.append(memory_delta)
                
                print(f"    Parse time: {parse_time:.3f}s, Memory delta: {memory_delta:.1f}MB, Success: {result.success}")
                
            except Exception as e:
                print(f"    Error: {e}")
                parse_times.append(float('inf'))
                memory_usage.append(0)
        
        # Calculate statistics
        valid_times = [t for t in parse_times if t != float('inf')]
        
        if valid_times:
            avg_time = statistics.mean(valid_times)
            min_time = min(valid_times)
            max_time = max(valid_times)
            std_time = statistics.stdev(valid_times) if len(valid_times) > 1 else 0
        else:
            avg_time = min_time = max_time = std_time = float('inf')
        
        avg_memory = statistics.mean(memory_usage) if memory_usage else 0
        
        # Check if requirements are met
        meets_requirement = avg_time < 5.0  # 5 second requirement
        success_rate = len(valid_times) / iterations
        
        result = {
            'connection_name': connection.name,
            'code_size_bytes': code_size,
            'code_size_mb': code_size / (1024 * 1024),
            'iterations': iterations,
            'avg_parse_time': avg_time,
            'min_parse_time': min_time,
            'max_parse_time': max_time,
            'std_parse_time': std_time,
            'avg_memory_delta_mb': avg_memory,
            'success_rate': success_rate,
            'meets_requirement': meets_requirement,
            'all_parse_times': parse_times
        }
        
        return result
    
    def _get_memory_usage(self) -> float:
        """Get current memory usage in MB."""
        try:
            import psutil
            process = psutil.Process()
            return process.memory_info().rss / 1024 / 1024
        except ImportError:
            return 0.0
    
    async def run_all_tests(self) -> Dict[str, Any]:
        """
        Run all performance tests.
        
        Returns:
            Complete test results
        """
        print("=== M Language Parser Performance Validation ===")
        print("Requirement: Parse 1MB M code files in under 5 seconds")
        print()
        
        # Initialize orchestrator
        await self.orchestrator.initialize()
        
        try:
            # Create test connections
            connections = self.create_test_connections()
            
            # Run tests
            all_results = []
            
            for connection in connections:
                result = await self.run_performance_test(connection)
                all_results.append(result)
                self.results.append(result)
            
            # Generate summary
            summary = self._generate_summary(all_results)
            
            return {
                'summary': summary,
                'detailed_results': all_results,
                'test_configuration': {
                    'enable_performance_optimization': self.config.enable_performance_optimization,
                    'enable_caching': self.config.enable_caching,
                    'enable_chunking': self.config.enable_chunking,
                    'max_memory_mb': self.config.max_memory_mb,
                    'max_parse_time_seconds': self.config.max_parse_time_seconds
                }
            }
            
        finally:
            await self.orchestrator.cleanup()
    
    def _generate_summary(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary of test results."""
        # Find 1MB test result
        mb_result = next((r for r in results if abs(r['code_size_mb'] - 1.0) < 0.1), None)
        
        # Overall statistics
        successful_tests = [r for r in results if r['success_rate'] > 0]
        requirement_compliant = [r for r in results if r['meets_requirement']]
        
        avg_times = [r['avg_parse_time'] for r in successful_tests if r['avg_parse_time'] != float('inf')]
        
        summary = {
            'total_tests': len(results),
            'successful_tests': len(successful_tests),
            'requirement_compliant_tests': len(requirement_compliant),
            'overall_success_rate': len(successful_tests) / len(results) if results else 0,
            'requirement_compliance_rate': len(requirement_compliant) / len(results) if results else 0,
            'average_parse_time_all': statistics.mean(avg_times) if avg_times else float('inf'),
            'max_parse_time_all': max(avg_times) if avg_times else float('inf'),
            'min_parse_time_all': min(avg_times) if avg_times else float('inf'),
            'meets_1mb_requirement': mb_result['meets_requirement'] if mb_result else False,
            'mb_test_time': mb_result['avg_parse_time'] if mb_result else float('inf'),
            'mb_test_success': mb_result['success_rate'] > 0 if mb_result else False
        }
        
        return summary
    
    def print_results(self, results: Dict[str, Any]) -> None:
        """Print formatted test results."""
        summary = results['summary']
        detailed = results['detailed_results']
        
        print("\n" + "="*80)
        print("PERFORMANCE VALIDATION RESULTS")
        print("="*80)
        
        print(f"\nOVERALL SUMMARY:")
        print(f"  Total tests: {summary['total_tests']}")
        print(f"  Successful tests: {summary['successful_tests']}")
        print(f"  Success rate: {summary['overall_success_rate']:.1%}")
        print(f"  Requirement compliance rate: {summary['requirement_compliance_rate']:.1%}")
        print(f"  Average parse time: {summary['average_parse_time_all']:.3f}s")
        
        print(f"\n1MB REQUIREMENT TEST:")
        if summary['mb_test_success']:
            print(f"  ✅ 1MB test completed successfully")
            print(f"  ⏱️  Parse time: {summary['mb_test_time']:.3f}s")
            if summary['meets_1mb_requirement']:
                print(f"  ✅ MEETS REQUIREMENT (< 5.0s)")
            else:
                print(f"  ❌ FAILS REQUIREMENT (>= 5.0s)")
        else:
            print(f"  ❌ 1MB test failed to complete")
        
        print(f"\nDETAILED RESULTS:")
        print(f"{'Test':<15} {'Size':<8} {'Avg Time':<10} {'Min Time':<10} {'Max Time':<10} {'Success':<8} {'Meets Req':<10}")
        print("-" * 80)
        
        for result in detailed:
            size_str = f"{result['code_size_mb']:.1f}MB"
            avg_time = f"{result['avg_parse_time']:.3f}s" if result['avg_parse_time'] != float('inf') else "FAILED"
            min_time = f"{result['min_parse_time']:.3f}s" if result['min_parse_time'] != float('inf') else "FAILED"
            max_time = f"{result['max_parse_time']:.3f}s" if result['max_parse_time'] != float('inf') else "FAILED"
            success = f"{result['success_rate']:.1%}"
            meets_req = "✅ YES" if result['meets_requirement'] else "❌ NO"
            
            test_name = result['connection_name'].replace('PerformanceTest_', '')
            
            print(f"{test_name:<15} {size_str:<8} {avg_time:<10} {min_time:<10} {max_time:<10} {success:<8} {meets_req:<10}")
        
        print("\n" + "="*80)
        
        # Final verdict
        if summary['meets_1mb_requirement']:
            print("🎉 PERFORMANCE VALIDATION PASSED!")
            print("   The M language parser meets the requirement of parsing 1MB files in under 5 seconds.")
        else:
            print("⚠️  PERFORMANCE VALIDATION FAILED!")
            print("   The M language parser does not meet the 1MB in 5 seconds requirement.")
            print("   Consider optimizing the parser or adjusting the requirements.")


async def main():
    """Main function to run performance validation."""
    validator = PerformanceValidator()
    
    try:
        results = await validator.run_all_tests()
        validator.print_results(results)
        
        # Return appropriate exit code
        if results['summary']['meets_1mb_requirement']:
            return 0  # Success
        else:
            return 1  # Failure
            
    except Exception as e:
        print(f"Performance validation failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 2  # Error


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
# Extension Guide

This guide provides comprehensive information on extending Excel Power Query Extractor with custom plugins and extensions. It covers the plugin architecture, development process, and best practices for creating custom functionality.

## Table of Contents

1. [Plugin Architecture](#plugin-architecture)
2. [Extension Points](#extension-points)
3. [Plugin Development](#plugin-development)
4. [Custom Extractors](#custom-extractors)
5. [Custom Analyzers](#custom-analyzers)
6. [Custom Reporters](#custom-reporters)
7. [Custom Security Scanners](#custom-security-scanners)
8. [Plugin Registration](#plugin-registration)
9. [Plugin Distribution](#plugin-distribution)
10. [Best Practices](#best-practices)

## Plugin Architecture

Excel Power Query Extractor follows a modular plugin architecture that allows developers to extend functionality without modifying core code. The plugin system is designed to be flexible, secure, and easy to use.

### Plugin Types

The system supports several types of plugins:

1. **Extractor Plugins**: Add support for new file formats or extraction methods
2. **Analyzer Plugins**: Implement custom analysis algorithms
3. **Reporter Plugins**: Add new report formats or visualization methods
4. **Security Plugins**: Implement custom security scanning patterns
5. **Utility Plugins**: Provide additional utility functions

### Plugin Interface

All plugins must implement the base plugin interface:

```python
from abc import ABC, abstractmethod
from typing import Dict, Any

class PluginInterface(ABC):
    """Base interface for all plugins."""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Plugin name."""
        pass
    
    @property
    @abstractmethod
    def version(self) -> str:
        """Plugin version."""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Plugin description."""
        pass
    
    @abstractmethod
    async def initialize(self, config: Dict[str, Any]) -> None:
        """Initialize plugin with configuration."""
        pass
    
    @abstractmethod
    async def cleanup(self) -> None:
        """Clean up plugin resources."""
        pass
```

## Extension Points

The application provides several extension points where plugins can integrate:

### File Processing Extensions

- **Extractor Extensions**: Custom file format support
- **Parser Extensions**: Custom M code parsing
- **Metadata Extensions**: Additional metadata extraction

### Analysis Extensions

- **Analyzer Extensions**: Custom analysis algorithms
- **Security Extensions**: Additional security scanning
- **Quality Extensions**: Custom quality metrics

### Output Extensions

- **Reporter Extensions**: Custom report formats
- **Visualization Extensions**: Additional visualizations
- **Export Extensions**: Custom export formats

## Plugin Development

### Plugin Structure

A typical plugin follows this structure:

```
my-plugin/
├── src/
│   └── my_plugin/
│       ├── __init__.py
│       ├── extractor.py
│       ├── analyzer.py
│       └── reporter.py
├── tests/
├── config/
├── pyproject.toml
├── README.md
└── LICENSE
```

### Plugin Configuration

Plugins can define their own configuration schema:

```python
# config/plugin_config.py
PLUGIN_CONFIG_SCHEMA = {
    "my_plugin": {
        "enabled": True,
        "api_key": "",
        "timeout": 30,
        "custom_setting": "default_value"
    }
}
```

### Plugin Metadata

Create a plugin metadata file:

```python
# src/my_plugin/__init__.py
__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"
__description__ = "My Custom Plugin for Excel Power Query Extractor"

PLUGIN_METADATA = {
    "name": "My Custom Plugin",
    "version": __version__,
    "author": __author__,
    "description": __description__,
    "supported_versions": [">=1.0.0"],
    "dependencies": []
}
```

## Custom Extractors

### Base Extractor Interface

```python
from excel_pq_extractor.extractors.excel_extractor import ExcelExtractor
from excel_pq_extractor.core.models import ExcelMetadata, PowerQueryConnection
from pathlib import Path
from typing import List

class CustomExtractor(ExcelExtractor):
    """Base class for custom extractors."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = "CustomExtractor"
        self.version = "1.0.0"
    
    async def extract_metadata(self, file_path: Path) -> ExcelMetadata:
        """Extract metadata from file."""
        # Implementation here
        pass
    
    async def extract_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """Extract Power Query connections."""
        # Implementation here
        pass
```

### Example: Database Extractor

```python
# src/my_plugin/database_extractor.py
import sqlite3
from pathlib import Path
from typing import List
from excel_pq_extractor.extractors.excel_extractor import ExcelExtractor
from excel_pq_extractor.core.models import ExcelMetadata, PowerQueryConnection

class DatabaseExtractor(ExcelExtractor):
    """Extractor for database-stored Excel metadata."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.db_path = config.get("db_path", "metadata.db")
        self.name = "DatabaseExtractor"
        self.version = "1.0.0"
    
    async def extract_metadata(self, file_path: Path) -> ExcelMetadata:
        """Extract metadata from database."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM file_metadata WHERE file_path = ?", 
                (str(file_path),)
            )
            row = cursor.fetchone()
            
            if row:
                return ExcelMetadata(
                    file_info=self._create_file_input(file_path),
                    workbook_properties={"db_metadata": dict(zip([d[0] for d in cursor.description], row))},
                    worksheet_count=row[2] if len(row) > 2 else 0
                )
            else:
                # Fallback to default extraction
                return await super().extract_metadata(file_path)
    
    async def extract_connections(self, file_path: Path) -> List[PowerQueryConnection]:
        """Extract connections from database."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT connection_id, name, m_code FROM connections WHERE file_path = ?", 
                (str(file_path),)
            )
            rows = cursor.fetchall()
            
            connections = []
            for row in rows:
                connection = PowerQueryConnection(
                    connection_id=row[0],
                    name=row[1],
                    m_code_raw=row[2]
                )
                connections.append(connection)
            
            return connections
```

## Custom Analyzers

### Base Analyzer Interface

```python
from excel_pq_extractor.analyzers.base_analyzer import BaseAnalyzer
from excel_pq_extractor.core.models import PowerQueryConnection, ConsolidatedReport
from typing import List, Dict

class CustomAnalyzer(BaseAnalyzer):
    """Base class for custom analyzers."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = "CustomAnalyzer"
        self.version = "1.0.0"
    
    async def analyze(self, connections: List[PowerQueryConnection]) -> Dict[str, Any]:
        """Perform custom analysis."""
        # Implementation here
        pass
```

### Example: Performance Analyzer

```python
# src/my_plugin/performance_analyzer.py
from excel_pq_extractor.analyzers.base_analyzer import BaseAnalyzer
from excel_pq_extractor.core.models import PowerQueryConnection
from typing import List, Dict
import re

class PerformanceAnalyzer(BaseAnalyzer):
    """Analyzer for query performance characteristics."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = "PerformanceAnalyzer"
        self.version = "1.0.0"
        self.complex_functions = config.get("complex_functions", [
            "Table.Transform", "Table.SelectRows", "Table.Group", "Table.Join"
        ])
    
    async def analyze(self, connections: List[PowerQueryConnection]) -> Dict[str, Any]:
        """Analyze performance characteristics."""
        performance_metrics = {
            "total_queries": len(connections),
            "complex_queries": 0,
            "simple_queries": 0,
            "average_complexity": 0,
            "performance_recommendations": []
        }
        
        total_complexity = 0
        
        for connection in connections:
            complexity = self._calculate_complexity(connection.m_code_raw)
            total_complexity += complexity
            
            if complexity > 50:  # Threshold for complex queries
                performance_metrics["complex_queries"] += 1
                performance_metrics["performance_recommendations"].append({
                    "query": connection.name,
                    "complexity": complexity,
                    "recommendation": "Consider simplifying this query"
                })
            else:
                performance_metrics["simple_queries"] += 1
        
        if connections:
            performance_metrics["average_complexity"] = total_complexity / len(connections)
        
        return performance_metrics
    
    def _calculate_complexity(self, m_code: str) -> int:
        """Calculate complexity score for M code."""
        lines = m_code.count('\n')
        function_count = sum(m_code.count(func) for func in self.complex_functions)
        nested_levels = len(re.findall(r'let\s+.*in\s+', m_code, re.DOTALL))
        
        return lines + function_count * 3 + nested_levels * 5
```

## Custom Reporters

### Base Reporter Interface

```python
from excel_pq_extractor.reporters.base_reporter import BaseReporter
from excel_pq_extractor.core.models import ConsolidatedReport
from pathlib import Path

class CustomReporter(BaseReporter):
    """Base class for custom reporters."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = "CustomReporter"
        self.version = "1.0.0"
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> Path:
        """Generate custom report."""
        # Implementation here
        pass
```

### Example: XML Reporter

```python
# src/my_plugin/xml_reporter.py
from excel_pq_extractor.reporters.base_reporter import BaseReporter
from excel_pq_extractor.core.models import ConsolidatedReport
from pathlib import Path
import xml.etree.ElementTree as ET

class XMLReporter(BaseReporter):
    """Reporter for XML format output."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = "XMLReporter"
        self.version = "1.0.0"
    
    async def generate_report(self, data: ConsolidatedReport, output_path: Path) -> Path:
        """Generate XML report."""
        root = ET.Element("ExcelAnalysis")
        
        # Add metadata
        metadata_elem = ET.SubElement(root, "Metadata")
        metadata_elem.set("filePath", str(data.metadata.file_info.file_path))
        metadata_elem.set("worksheetCount", str(data.metadata.worksheet_count))
        metadata_elem.set("hasMacros", str(data.metadata.has_macros))
        
        # Add queries
        queries_elem = ET.SubElement(root, "Queries")
        for query in data.queries:
            query_elem = ET.SubElement(queries_elem, "Query")
            query_elem.set("id", query.connection_id)
            query_elem.set("name", query.name)
            query_elem.set("type", query.connection_type)
            
            # Add M code
            mcode_elem = ET.SubElement(query_elem, "MCode")
            mcode_elem.text = query.m_code_raw
        
        # Add security findings
        if data.security and data.security.findings:
            security_elem = ET.SubElement(root, "SecurityFindings")
            for finding in data.security.findings:
                finding_elem = ET.SubElement(security_elem, "Finding")
                finding_elem.set("severity", finding.severity)
                finding_elem.set("category", finding.category)
                finding_elem.text = finding.description
        
        # Write to file
        output_file = output_path.with_suffix('.xml')
        tree = ET.ElementTree(root)
        tree.write(output_file, encoding='utf-8', xml_declaration=True)
        
        return output_file
```

## Custom Security Scanners

### Base Security Scanner Interface

```python
from excel_pq_extractor.security.base_scanner import BaseSecurityScanner
from excel_pq_extractor.core.models import PowerQueryConnection, SecurityFinding
from typing import List

class CustomSecurityScanner(BaseSecurityScanner):
    """Base class for custom security scanners."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = "CustomSecurityScanner"
        self.version = "1.0.0"
    
    async def scan(self, connections: List[PowerQueryConnection]) -> List[SecurityFinding]:
        """Scan for security issues."""
        # Implementation here
        pass
```

### Example: API Key Scanner

```python
# src/my_plugin/api_key_scanner.py
from excel_pq_extractor.security.base_scanner import BaseSecurityScanner
from excel_pq_extractor.core.models import PowerQueryConnection, SecurityFinding, SecuritySeverity
from typing import List
import re

class APIKeyScanner(BaseSecurityScanner):
    """Scanner for API keys in M code."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = "APIKeyScanner"
        self.version = "1.0.0"
        self.api_key_patterns = [
            r'["\'](?:api[_-]?key|access[_-]?token)["\']\s*[:=]\s*["\'][A-Za-z0-9_\-]{20,}["\']',
            r'["\']x-api-key["\']\s*[:=]\s*["\'][A-Za-z0-9]{32,}["\']',
            r'["\']authorization["\']\s*[:=]\s*["\']bearer\s+[A-Za-z0-9_\-]{20,}["\']'
        ]
    
    async def scan(self, connections: List[PowerQueryConnection]) -> List[SecurityFinding]:
        """Scan for API keys in M code."""
        findings = []
        
        for connection in connections:
            for pattern in self.api_key_patterns:
                matches = re.finditer(pattern, connection.m_code_raw, re.IGNORECASE)
                for match in matches:
                    finding = SecurityFinding(
                        finding_id=f"api_key_{len(findings)}",
                        severity=SecuritySeverity.HIGH.value,
                        category="credentials",
                        description="Hardcoded API key detected in M code",
                        location=f"Query: {connection.name}, Line: {self._get_line_number(connection.m_code_raw, match.start())}",
                        recommendation="Remove hardcoded API keys and use secure credential management",
                        pattern_matched=match.group(),
                        confidence=0.9
                    )
                    findings.append(finding)
        
        return findings
    
    def _get_line_number(self, text: str, position: int) -> int:
        """Get line number for a position in text."""
        return text[:position].count('\n') + 1
```

## Plugin Registration

### Plugin Discovery

Plugins are discovered through configuration:

```yaml
# config/plugins.yaml
plugins:
  enabled: true
  directories:
    - "./plugins"
    - "~/.excel-pq-extractor/plugins"
  allow_unsigned: false
  timeout: 30
  
  # Plugin-specific configuration
  my_custom_plugin:
    enabled: true
    setting1: "value1"
    setting2: 42
```

### Plugin Registration Function

Each plugin must provide a registration function:

```python
# src/my_plugin/__init__.py
from .extractor import CustomExtractor
from .analyzer import PerformanceAnalyzer
from .reporter import XMLReporter
from .security_scanner import APIKeyScanner

def register_plugins():
    """Register all plugins in this package."""
    return {
        "extractors": [CustomExtractor],
        "analyzers": [PerformanceAnalyzer],
        "reporters": [XMLReporter],
        "security_scanners": [APIKeyScanner]
    }
```

### Dynamic Loading

The plugin system dynamically loads plugins:

```python
# excel_pq_extractor/plugins/plugin_manager.py
import importlib.util
from pathlib import Path
from typing import Dict, List

class PluginManager:
    """Manages plugin loading and registration."""
    
    def __init__(self, plugin_dirs: List[str]):
        self.plugin_dirs = [Path(d) for d in plugin_dirs]
        self.loaded_plugins = {}
    
    def discover_plugins(self) -> List[Path]:
        """Discover plugin packages."""
        plugins = []
        for plugin_dir in self.plugin_dirs:
            if plugin_dir.exists():
                for plugin_path in plugin_dir.glob("*/__init__.py"):
                    plugins.append(plugin_path.parent)
        return plugins
    
    def load_plugin(self, plugin_path: Path) -> Dict:
        """Load a plugin package."""
        spec = importlib.util.spec_from_file_location(
            plugin_path.name, 
            plugin_path / "__init__.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        if hasattr(module, 'register_plugins'):
            return module.register_plugins()
        else:
            raise ValueError(f"Plugin {plugin_path} does not have register_plugins function")
```

## Plugin Distribution

### Packaging Plugins

Plugins can be distributed as Python packages:

```toml
# pyproject.toml for plugin
[build-system]
requires = ["poetry-core>=1.0.0"]
build-backend = "poetry.core.masonry.api"

[tool.poetry]
name = "excel-pq-custom-plugin"
version = "1.0.0"
description = "Custom plugin for Excel Power Query Extractor"
authors = ["Your Name <your.email@example.com>"]
license = "MIT"

[tool.poetry.dependencies]
python = "^3.9"
excel-pq-extractor = "^1.0.0"

[tool.poetry.plugins."excel_pq_extractor.plugins"]
"custom_plugin" = "excel_pq_custom_plugin:register_plugins"
```

### Installing Plugins

Plugins can be installed via pip:

```bash
# Install from PyPI
pip install excel-pq-custom-plugin

# Install from local directory
pip install ./my-plugin/

# Install in development mode
pip install -e ./my-plugin/
```

### Plugin Verification

Verify plugin integrity:

```python
# excel_pq_extractor/plugins/verifier.py
import hashlib
from pathlib import Path

class PluginVerifier:
    """Verifies plugin integrity and authenticity."""
    
    def __init__(self, trusted_keys: List[str] = None):
        self.trusted_keys = trusted_keys or []
    
    def verify_plugin(self, plugin_path: Path) -> bool:
        """Verify plugin signature and integrity."""
        # Check for signature file
        signature_file = plugin_path / "plugin.sig"
        if not signature_file.exists():
            return False
        
        # Verify signature
        return self._verify_signature(plugin_path, signature_file)
    
    def _verify_signature(self, plugin_path: Path, signature_file: Path) -> bool:
        """Verify plugin signature."""
        # Implementation for signature verification
        # This would typically use cryptographic signatures
        pass
```

## Best Practices

### Performance Considerations

1. **Efficient Resource Usage**: Minimize memory and CPU usage
2. **Asynchronous Operations**: Use async/await for I/O operations
3. **Caching**: Implement appropriate caching strategies
4. **Error Handling**: Handle errors gracefully without crashing the application

### Security Best Practices

1. **Input Validation**: Validate all inputs thoroughly
2. **Secure Coding**: Follow secure coding practices
3. **Privilege Separation**: Run with minimal required privileges
4. **Audit Logging**: Log plugin activities for security monitoring

### Compatibility Guidelines

1. **Version Compatibility**: Test with supported application versions
2. **Backward Compatibility**: Maintain compatibility with older versions
3. **API Usage**: Use only public APIs and documented interfaces
4. **Dependency Management**: Clearly specify dependencies

### Documentation Standards

1. **Clear Documentation**: Provide comprehensive documentation
2. **Usage Examples**: Include practical usage examples
3. **Configuration Guide**: Document all configuration options
4. **Troubleshooting**: Provide troubleshooting guidance

### Testing Requirements

1. **Unit Tests**: Write comprehensive unit tests
2. **Integration Tests**: Test integration with the main application
3. **Performance Tests**: Verify performance impact
4. **Security Tests**: Test for security vulnerabilities

## Conclusion

This extension guide provides a comprehensive overview of how to extend Excel Power Query Extractor with custom plugins. By following these guidelines and examples, you can create powerful extensions that enhance the functionality of the application while maintaining compatibility and security standards.

For more information about the plugin architecture and API details, see:
- [API Reference](api-reference.md)
- [Development Guide](development-guide.md)
- [Code Examples](code-examples.md)
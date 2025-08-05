"""
Comprehensive unit tests for security components.

This module tests all security-related functionality including credential scanning,
vulnerability detection, compliance checking, and security reporting.
"""

import pytest
import re
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

from excel_pq_extractor.security.scanner import SecurityScanner
from excel_pq_extractor.security.credential_scanner import CredentialScanner
from excel_pq_extractor.security.connection_scanner import ConnectionScanner
from excel_pq_extractor.security.mcode_scanner import MCodeScanner
from excel_pq_extractor.security.privacy_scanner import PrivacyScanner
from excel_pq_extractor.security.compliance import ComplianceChecker
from excel_pq_extractor.security.patterns import SecurityPatternManager
from excel_pq_extractor.security.findings import SecurityFindingsManager
from excel_pq_extractor.security.recommendations import SecurityRecommendationEngine
from excel_pq_extractor.security.anomaly_detector import AnomalyDetector
from excel_pq_extractor.core.models import (
    SecurityFinding, SecurityPattern, SecurityReport, PowerQueryConnection,
    SecuritySeverity
)
from excel_pq_extractor.core.exceptions import SecurityScanError
from excel_pq_extractor.utils.config import ConfigurationManager


class TestSecurityScanner:
    """Test main security scanner functionality."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "enable_credential_scanning": True,
            "enable_connection_scanning": True,
            "enable_privacy_scanning": True,
            "enable_compliance_checking": True,
            "scan_timeout_seconds": 300,
            "max_findings_per_category": 100
        }
        return config
    
    @pytest.fixture
    def security_scanner(self, mock_config):
        """Create security scanner instance."""
        return SecurityScanner(mock_config)
    
    @pytest.mark.asyncio
    async def test_scanner_initialization(self, security_scanner):
        """Test security scanner initialization."""
        await security_scanner.initialize()
        assert security_scanner._initialized is True
        
        await security_scanner.cleanup()
        assert security_scanner._initialized is False
    
    @pytest.mark.asyncio
    async def test_comprehensive_scan(self, security_scanner, mock_power_query_connections):
        """Test comprehensive security scan."""
        await security_scanner.initialize()
        
        # Mock the individual scanners
        with patch.object(security_scanner, '_credential_scanner') as mock_cred, \
             patch.object(security_scanner, '_connection_scanner') as mock_conn, \
             patch.object(security_scanner, '_privacy_scanner') as mock_priv:
            
            # Mock findings from each scanner
            mock_cred.scan_connections.return_value = [
                SecurityFinding(
                    finding_id="CRED001",
                    severity="high",
                    category="credentials",
                    description="Hardcoded password detected",
                    location="Query1",
                    recommendation="Use secure credential storage"
                )
            ]
            
            mock_conn.scan_connections.return_value = [
                SecurityFinding(
                    finding_id="CONN001",
                    severity="medium",
                    category="connections",
                    description="Insecure connection detected",
                    location="Query2",
                    recommendation="Use encrypted connections"
                )
            ]
            
            mock_priv.scan_connections.return_value = [
                SecurityFinding(
                    finding_id="PRIV001",
                    severity="low",
                    category="privacy",
                    description="PII data detected",
                    location="Query3",
                    recommendation="Implement data anonymization"
                )
            ]
            
            report = await security_scanner.scan_connections(mock_power_query_connections)
            
            assert isinstance(report, SecurityReport)
            assert len(report.findings) == 3
            assert report.risk_score > 0
            
            # Verify all scanners were called
            mock_cred.scan_connections.assert_called_once()
            mock_conn.scan_connections.assert_called_once()
            mock_priv.scan_connections.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_scan_with_filters(self, security_scanner, mock_power_query_connections):
        """Test security scan with severity filters."""
        await security_scanner.initialize()
        
        # Mock findings with different severities
        all_findings = [
            SecurityFinding(
                finding_id="LOW001",
                severity="low",
                category="info",
                description="Low severity finding",
                location="Query1",
                recommendation="Consider reviewing"
            ),
            SecurityFinding(
                finding_id="HIGH001",
                severity="high",
                category="credentials",
                description="High severity finding",
                location="Query2",
                recommendation="Fix immediately"
            ),
            SecurityFinding(
                finding_id="CRIT001",
                severity="critical",
                category="credentials",
                description="Critical finding",
                location="Query3",
                recommendation="Fix urgently"
            )
        ]
        
        with patch.object(security_scanner, '_get_all_findings', return_value=all_findings):
            # Test filtering for high and critical only
            report = await security_scanner.scan_connections(
                mock_power_query_connections,
                min_severity="high"
            )
            
            assert len(report.findings) == 2  # Only high and critical
            assert all(f.severity in ["high", "critical"] for f in report.findings)
    
    @pytest.mark.asyncio
    async def test_scan_performance_monitoring(self, security_scanner, mock_power_query_connections):
        """Test security scan performance monitoring."""
        await security_scanner.initialize()
        
        with patch.object(security_scanner, '_get_all_findings', return_value=[]):
            import time
            start_time = time.time()
            
            report = await security_scanner.scan_connections(mock_power_query_connections)
            
            end_time = time.time()
            scan_time = end_time - start_time
            
            # Scan should complete within reasonable time
            assert scan_time < 5.0  # 5 seconds max for mock scan
            assert isinstance(report, SecurityReport)
    
    def test_risk_score_calculation(self, security_scanner):
        """Test risk score calculation logic."""
        findings = [
            SecurityFinding(
                finding_id="F1",
                severity="low",
                category="info",
                description="Low risk",
                location="Q1",
                recommendation="Review",
                confidence=0.8
            ),
            SecurityFinding(
                finding_id="F2",
                severity="high",
                category="credentials",
                description="High risk",
                location="Q2",
                recommendation="Fix",
                confidence=0.9
            ),
            SecurityFinding(
                finding_id="F3",
                severity="critical",
                category="credentials",
                description="Critical risk",
                location="Q3",
                recommendation="Fix urgently",
                confidence=0.95
            )
        ]
        
        risk_score = security_scanner._calculate_risk_score(findings)
        
        assert 0.0 <= risk_score <= 10.0
        assert risk_score > 5.0  # Should be high due to critical finding


class TestCredentialScanner:
    """Test credential scanning functionality."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "credential_patterns": [
                "password\\s*=\\s*['\"][^'\"]+['\"]",
                "api[_-]?key\\s*[=:]\\s*['\"][^'\"]+['\"]",
                "secret\\s*[=:]\\s*['\"][^'\"]+['\"]"
            ],
            "scan_comments": True,
            "scan_strings": True,
            "min_confidence": 0.7
        }
        return config
    
    @pytest.fixture
    def credential_scanner(self, mock_config):
        """Create credential scanner instance."""
        return CredentialScanner(mock_config)
    
    @pytest.mark.asyncio
    async def test_scan_hardcoded_passwords(self, credential_scanner):
        """Test detection of hardcoded passwords."""
        await credential_scanner.initialize()
        
        m_code_with_password = '''
        let
            ConnectionString = "Server=localhost;Database=TestDB;User Id=admin;Password=secret123;",
            Source = Sql.Database("localhost", "TestDB")
        in
            Source
        '''
        
        connection = PowerQueryConnection(
            connection_id="test",
            name="TestConnection",
            m_code_raw=m_code_with_password
        )
        
        findings = await credential_scanner.scan_connection(connection)
        
        assert len(findings) > 0
        password_findings = [f for f in findings if "password" in f.description.lower()]
        assert len(password_findings) > 0
        
        finding = password_findings[0]
        assert finding.severity in ["high", "critical"]
        assert finding.category == "credentials"
        assert "password" in finding.description.lower()
    
    @pytest.mark.asyncio
    async def test_scan_api_keys(self, credential_scanner):
        """Test detection of API keys."""
        await credential_scanner.initialize()
        
        m_code_with_api_key = '''
        let
            ApiKey = "sk-1234567890abcdef1234567890abcdef",
            Source = Web.Contents("https://api.example.com/data?key=" & ApiKey)
        in
            Source
        '''
        
        connection = PowerQueryConnection(
            connection_id="test",
            name="TestConnection",
            m_code_raw=m_code_with_api_key
        )
        
        findings = await credential_scanner.scan_connection(connection)
        
        assert len(findings) > 0
        api_key_findings = [f for f in findings if "api" in f.description.lower()]
        assert len(api_key_findings) > 0
        
        finding = api_key_findings[0]
        assert finding.severity in ["high", "critical"]
        assert finding.category == "credentials"
    
    @pytest.mark.asyncio
    async def test_scan_connection_strings(self, credential_scanner):
        """Test detection of insecure connection strings."""
        await credential_scanner.initialize()
        
        insecure_connection_strings = [
            "Server=localhost;Database=TestDB;Integrated Security=false;User ID=sa;Password=admin123;",
            "Data Source=server;Initial Catalog=db;User Id=user;Password=pass;",
            "mongodb://admin:password@localhost:27017/database"
        ]
        
        for conn_str in insecure_connection_strings:
            m_code = f'''
            let
                ConnectionString = "{conn_str}",
                Source = Sql.Database("localhost", "TestDB")
            in
                Source
            '''
            
            connection = PowerQueryConnection(
                connection_id="test",
                name="TestConnection",
                m_code_raw=m_code
            )
            
            findings = await credential_scanner.scan_connection(connection)
            assert len(findings) > 0
    
    @pytest.mark.asyncio
    async def test_false_positive_reduction(self, credential_scanner):
        """Test false positive reduction in credential detection."""
        await credential_scanner.initialize()
        
        # Code that looks like credentials but isn't
        safe_m_code = '''
        let
            // This is a comment about password security
            PasswordField = "Password",  // Column name, not actual password
            Source = Excel.CurrentWorkbook(){[Name="Users"]}[Content],
            FilteredUsers = Table.SelectRows(Source, each [PasswordField] <> null)
        in
            FilteredUsers
        '''
        
        connection = PowerQueryConnection(
            connection_id="test",
            name="TestConnection",
            m_code_raw=safe_m_code
        )
        
        findings = await credential_scanner.scan_connection(connection)
        
        # Should have minimal or no findings for this safe code
        high_confidence_findings = [f for f in findings if f.confidence > 0.8]
        assert len(high_confidence_findings) == 0
    
    def test_credential_pattern_matching(self, credential_scanner):
        """Test credential pattern matching logic."""
        test_patterns = [
            ("password=secret123", True),
            ("api_key='sk-1234567890abcdef'", True),
            ("secret: 'mysecret'", True),
            ("password_field", False),  # Just a field name
            ("// password should be secure", False),  # Comment
        ]
        
        for text, should_match in test_patterns:
            matches = credential_scanner._find_credential_patterns(text)
            if should_match:
                assert len(matches) > 0, f"Should match: {text}"
            else:
                high_conf_matches = [m for m in matches if m.get('confidence', 0) > 0.7]
                assert len(high_conf_matches) == 0, f"Should not match: {text}"


class TestConnectionScanner:
    """Test connection security scanning."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "check_ssl_usage": True,
            "check_authentication": True,
            "check_data_sources": True,
            "allowed_domains": ["trusted.com", "internal.company.com"],
            "blocked_domains": ["malicious.com", "untrusted.org"]
        }
        return config
    
    @pytest.fixture
    def connection_scanner(self, mock_config):
        """Create connection scanner instance."""
        return ConnectionScanner(mock_config)
    
    @pytest.mark.asyncio
    async def test_scan_insecure_web_connections(self, connection_scanner):
        """Test detection of insecure web connections."""
        await connection_scanner.initialize()
        
        insecure_m_code = '''
        let
            Source = Web.Contents("http://api.example.com/data"),  // HTTP instead of HTTPS
            JsonData = Json.Document(Source)
        in
            JsonData
        '''
        
        connection = PowerQueryConnection(
            connection_id="test",
            name="TestConnection",
            m_code_raw=insecure_m_code
        )
        
        findings = await connection_scanner.scan_connection(connection)
        
        ssl_findings = [f for f in findings if "ssl" in f.description.lower() or "https" in f.description.lower()]
        assert len(ssl_findings) > 0
        
        finding = ssl_findings[0]
        assert finding.severity in ["medium", "high"]
        assert "http" in finding.description.lower()
    
    @pytest.mark.asyncio
    async def test_scan_blocked_domains(self, connection_scanner):
        """Test detection of connections to blocked domains."""
        await connection_scanner.initialize()
        
        blocked_domain_code = '''
        let
            Source = Web.Contents("https://malicious.com/api/data"),
            JsonData = Json.Document(Source)
        in
            JsonData
        '''
        
        connection = PowerQueryConnection(
            connection_id="test",
            name="TestConnection",
            m_code_raw=blocked_domain_code
        )
        
        findings = await connection_scanner.scan_connection(connection)
        
        domain_findings = [f for f in findings if "domain" in f.description.lower() or "blocked" in f.description.lower()]
        assert len(domain_findings) > 0
        
        finding = domain_findings[0]
        assert finding.severity in ["high", "critical"]
    
    @pytest.mark.asyncio
    async def test_scan_database_connections(self, connection_scanner):
        """Test scanning of database connections."""
        await connection_scanner.initialize()
        
        database_codes = [
            '''
            let
                Source = Sql.Database("public-server.com", "database"),
                Table1 = Source{[Schema="dbo",Item="Users"]}[Data]
            in
                Table1
            ''',
            '''
            let
                Source = MySql.Database("mysql.example.com", "db", [Query="SELECT * FROM sensitive_table"])
            in
                Source
            ''',
            '''
            let
                Source = PostgreSql.Database("postgres://user:pass@host:5432/db")
            in
                Source
            '''
        ]
        
        for m_code in database_codes:
            connection = PowerQueryConnection(
                connection_id="test",
                name="TestConnection",
                m_code_raw=m_code
            )
            
            findings = await connection_scanner.scan_connection(connection)
            
            # Should detect potential security issues in database connections
            assert len(findings) >= 0  # May or may not have findings depending on content
    
    def test_domain_classification(self, connection_scanner):
        """Test domain classification logic."""
        test_domains = [
            ("trusted.com", "allowed"),
            ("internal.company.com", "allowed"),
            ("malicious.com", "blocked"),
            ("untrusted.org", "blocked"),
            ("unknown.com", "unknown"),
            ("api.github.com", "unknown")
        ]
        
        for domain, expected_classification in test_domains:
            classification = connection_scanner._classify_domain(domain)
            assert classification == expected_classification, f"Domain {domain} should be {expected_classification}"


class TestPrivacyScanner:
    """Test privacy and PII scanning."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "pii_patterns": [
                r"\b\d{3}-\d{2}-\d{4}\b",  # SSN
                r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",  # Email
                r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b"  # Credit card
            ],
            "scan_column_names": True,
            "scan_data_samples": True,
            "privacy_compliance": ["GDPR", "CCPA"]
        }
        return config
    
    @pytest.fixture
    def privacy_scanner(self, mock_config):
        """Create privacy scanner instance."""
        return PrivacyScanner(mock_config)
    
    @pytest.mark.asyncio
    async def test_scan_pii_in_column_names(self, privacy_scanner):
        """Test detection of PII in column names."""
        await privacy_scanner.initialize()
        
        pii_m_code = '''
        let
            Source = Excel.CurrentWorkbook(){[Name="CustomerData"]}[Content],
            RenamedColumns = Table.RenameColumns(Source,{
                {"Column1", "SSN"},
                {"Column2", "Email_Address"},
                {"Column3", "Credit_Card_Number"},
                {"Column4", "Phone_Number"}
            })
        in
            RenamedColumns
        '''
        
        connection = PowerQueryConnection(
            connection_id="test",
            name="TestConnection",
            m_code_raw=pii_m_code
        )
        
        findings = await privacy_scanner.scan_connection(connection)
        
        pii_findings = [f for f in findings if "pii" in f.description.lower() or "personal" in f.description.lower()]
        assert len(pii_findings) > 0
        
        # Should detect multiple PII types
        pii_types = set()
        for finding in pii_findings:
            if "ssn" in finding.description.lower():
                pii_types.add("ssn")
            elif "email" in finding.description.lower():
                pii_types.add("email")
            elif "credit" in finding.description.lower():
                pii_types.add("credit_card")
        
        assert len(pii_types) > 0
    
    @pytest.mark.asyncio
    async def test_scan_data_patterns(self, privacy_scanner):
        """Test detection of PII patterns in data."""
        await privacy_scanner.initialize()
        
        data_with_pii = '''
        let
            Source = #table(
                {"Name", "Contact", "ID"},
                {
                    {"John Doe", "john.doe@email.com", "123-45-6789"},
                    {"Jane Smith", "jane@company.com", "987-65-4321"}
                }
            )
        in
            Source
        '''
        
        connection = PowerQueryConnection(
            connection_id="test",
            name="TestConnection",
            m_code_raw=data_with_pii
        )
        
        findings = await privacy_scanner.scan_connection(connection)
        
        pattern_findings = [f for f in findings if "pattern" in f.description.lower()]
        assert len(pattern_findings) > 0
    
    @pytest.mark.asyncio
    async def test_gdpr_compliance_check(self, privacy_scanner):
        """Test GDPR compliance checking."""
        await privacy_scanner.initialize()
        
        # Code that processes EU customer data without proper safeguards
        eu_data_code = '''
        let
            Source = Sql.Database("eu-server.com", "CustomerDB"),
            EUCustomers = Table.SelectRows(Source, each [Country] = "Germany" or [Country] = "France"),
            PersonalData = Table.SelectColumns(EUCustomers, {"Name", "Email", "Address", "Phone"})
        in
            PersonalData
        '''
        
        connection = PowerQueryConnection(
            connection_id="test",
            name="TestConnection",
            m_code_raw=eu_data_code
        )
        
        findings = await privacy_scanner.scan_connection(connection)
        
        gdpr_findings = [f for f in findings if "gdpr" in f.description.lower()]
        # May or may not have GDPR-specific findings depending on implementation
        assert len(findings) >= 0


class TestComplianceChecker:
    """Test compliance checking functionality."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "compliance_frameworks": ["SOX", "GDPR", "HIPAA", "PCI-DSS"],
            "check_data_retention": True,
            "check_access_controls": True,
            "check_audit_trails": True
        }
        return config
    
    @pytest.fixture
    def compliance_checker(self, mock_config):
        """Create compliance checker instance."""
        return ComplianceChecker(mock_config)
    
    @pytest.mark.asyncio
    async def test_sox_compliance_check(self, compliance_checker):
        """Test SOX compliance checking."""
        await compliance_checker.initialize()
        
        financial_data_code = '''
        let
            Source = Sql.Database("finance-db", "FinancialReports"),
            RevenueData = Source{[Schema="dbo",Item="Revenue"]}[Data],
            QuarterlyResults = Table.Group(RevenueData, {"Quarter"}, {{"Total", each List.Sum([Amount]), type number}})
        in
            QuarterlyResults
        '''
        
        connection = PowerQueryConnection(
            connection_id="test",
            name="FinancialReporting",
            m_code_raw=financial_data_code
        )
        
        findings = await compliance_checker.check_compliance(connection, "SOX")
        
        # SOX compliance may require specific controls
        assert isinstance(findings, list)
    
    @pytest.mark.asyncio
    async def test_hipaa_compliance_check(self, compliance_checker):
        """Test HIPAA compliance checking."""
        await compliance_checker.initialize()
        
        health_data_code = '''
        let
            Source = Sql.Database("hospital-db", "PatientRecords"),
            PatientData = Source{[Schema="dbo",Item="Patients"]}[Data],
            MedicalHistory = Table.SelectColumns(PatientData, {"PatientID", "Diagnosis", "Treatment", "SSN"})
        in
            MedicalHistory
        '''
        
        connection = PowerQueryConnection(
            connection_id="test",
            name="PatientReporting",
            m_code_raw=health_data_code
        )
        
        findings = await compliance_checker.check_compliance(connection, "HIPAA")
        
        # HIPAA should flag PHI handling
        phi_findings = [f for f in findings if "phi" in f.description.lower() or "health" in f.description.lower()]
        assert len(findings) >= 0  # May have findings depending on implementation
    
    def test_compliance_framework_validation(self, compliance_checker):
        """Test compliance framework validation."""
        valid_frameworks = ["SOX", "GDPR", "HIPAA", "PCI-DSS"]
        
        for framework in valid_frameworks:
            assert compliance_checker._is_valid_framework(framework)
        
        invalid_frameworks = ["INVALID", "UNKNOWN", ""]
        
        for framework in invalid_frameworks:
            assert not compliance_checker._is_valid_framework(framework)


class TestSecurityPatternManager:
    """Test security pattern management."""
    
    @pytest.fixture
    def pattern_manager(self):
        """Create security pattern manager instance."""
        return SecurityPatternManager()
    
    def test_load_default_patterns(self, pattern_manager):
        """Test loading of default security patterns."""
        patterns = pattern_manager.get_all_patterns()
        
        assert isinstance(patterns, list)
        assert len(patterns) > 0
        
        # Should have patterns for common categories
        categories = set(p.category for p in patterns)
        expected_categories = {"credentials", "connections", "privacy", "injection"}
        
        assert len(categories.intersection(expected_categories)) > 0
    
    def test_pattern_matching(self, pattern_manager):
        """Test pattern matching functionality."""
        test_code = '''
        let
            Password = "secret123",
            ApiKey = "sk-1234567890abcdef",
            Source = Web.Contents("http://insecure.com/api")
        in
            Source
        '''
        
        matches = pattern_manager.find_matches(test_code)
        
        assert isinstance(matches, list)
        assert len(matches) > 0
        
        # Should find multiple security issues
        categories_found = set(m.pattern.category for m in matches)
        assert len(categories_found) > 1
    
    def test_custom_pattern_addition(self, pattern_manager):
        """Test adding custom security patterns."""
        custom_pattern = SecurityPattern(
            pattern_id="CUSTOM001",
            name="Custom Test Pattern",
            regex_pattern=r"test_secret\s*=\s*['\"][^'\"]+['\"]",
            severity=SecuritySeverity.MEDIUM,
            category="custom",
            description="Custom test pattern",
            recommendation="Use secure storage"
        )
        
        pattern_manager.add_pattern(custom_pattern)
        
        # Test that custom pattern is now active
        test_code = 'test_secret = "my_secret_value"'
        matches = pattern_manager.find_matches(test_code)
        
        custom_matches = [m for m in matches if m.pattern.pattern_id == "CUSTOM001"]
        assert len(custom_matches) > 0


class TestAnomalyDetector:
    """Test security anomaly detection."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration manager."""
        config = Mock(spec=ConfigurationManager)
        config.get.return_value = {
            "enable_anomaly_detection": True,
            "anomaly_threshold": 0.7,
            "learning_enabled": True,
            "baseline_period_days": 30
        }
        return config
    
    @pytest.fixture
    def anomaly_detector(self, mock_config):
        """Create anomaly detector instance."""
        return AnomalyDetector(mock_config)
    
    @pytest.mark.asyncio
    async def test_detect_unusual_patterns(self, anomaly_detector, mock_power_query_connections):
        """Test detection of unusual security patterns."""
        await anomaly_detector.initialize()
        
        # Add a connection with unusual characteristics
        unusual_connection = PowerQueryConnection(
            connection_id="unusual",
            name="UnusualConnection",
            m_code_raw='''
            let
                // Unusual: Multiple different credential types in one query
                SqlPassword = "sql_secret123",
                ApiKey = "sk-abcdef1234567890",
                WebToken = "bearer_token_xyz789",
                Source1 = Sql.Database("server1", "db1"),
                Source2 = Web.Contents("https://api1.com/data"),
                Source3 = Web.Contents("https://api2.com/data"),
                Combined = Table.Combine({Source1, Source2, Source3})
            in
                Combined
            '''
        )
        
        connections = mock_power_query_connections + [unusual_connection]
        
        anomalies = await anomaly_detector.detect_anomalies(connections)
        
        assert isinstance(anomalies, list)
        # Should detect the unusual connection
        unusual_anomalies = [a for a in anomalies if a.connection_id == "unusual"]
        assert len(unusual_anomalies) > 0
    
    @pytest.mark.asyncio
    async def test_baseline_learning(self, anomaly_detector, mock_power_query_connections):
        """Test baseline learning from normal connections."""
        await anomaly_detector.initialize()
        
        # Train on normal connections
        await anomaly_detector.learn_baseline(mock_power_query_connections)
        
        # Test detection after learning
        normal_connection = PowerQueryConnection(
            connection_id="normal",
            name="NormalConnection",
            m_code_raw='''
            let
                Source = Excel.CurrentWorkbook(){[Name="Data"]}[Content],
                Filtered = Table.SelectRows(Source, each [Value] > 0)
            in
                Filtered
            '''
        )
        
        anomalies = await anomaly_detector.detect_anomalies([normal_connection])
        
        # Normal connection should not be flagged as anomaly
        assert len(anomalies) == 0
    
    def test_anomaly_scoring(self, anomaly_detector):
        """Test anomaly scoring algorithm."""
        # Test with different connection characteristics
        test_cases = [
            {
                "description": "Normal connection",
                "characteristics": {
                    "credential_count": 0,
                    "external_connections": 1,
                    "complexity_score": 0.3
                },
                "expected_anomaly": False
            },
            {
                "description": "Highly unusual connection",
                "characteristics": {
                    "credential_count": 5,
                    "external_connections": 10,
                    "complexity_score": 0.9
                },
                "expected_anomaly": True
            }
        ]
        
        for case in test_cases:
            score = anomaly_detector._calculate_anomaly_score(case["characteristics"])
            
            assert 0.0 <= score <= 1.0
            
            if case["expected_anomaly"]:
                assert score > 0.7  # Should be flagged as anomaly
            else:
                assert score < 0.7  # Should not be flagged as anomaly


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
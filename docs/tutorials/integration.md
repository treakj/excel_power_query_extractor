# Integration Tutorial

This tutorial covers how to integrate Excel Power Query Extractor with other systems and tools. You'll learn about API integration, database connectivity, CI/CD pipelines, and building custom workflows.

## Prerequisites

Before starting this tutorial, ensure you have:

- Excel Power Query Extractor installed ([Installation Guide](../user/getting-started.md))
- Completed the [Basic Analysis Tutorial](basic-analysis.md)
- Basic familiarity with APIs, databases, and integration concepts
- Access to systems you want to integrate with

## Tutorial Overview

In this tutorial, you will:

1. Integrate with REST APIs and web services
2. Connect to databases for data storage and retrieval
3. Implement CI/CD pipeline integration
4. Build custom integration workflows
5. Create monitoring and alerting systems
6. Develop plugin architectures

## Step 1: API Integration

### REST API Client Integration

Create a Python client for integrating with external APIs:

```python
# api_client.py
import requests
import json
from typing import Dict, Any, Optional
from pathlib import Path

class PowerQueryAPIClient:
    """Client for integrating with external APIs."""
    
    def __init__(self, base_url: str, api_key: Optional[str] = None):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        
        if api_key:
            self.session.headers.update({
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            })
    
    def upload_analysis_results(self, file_path: str, analysis_data: Dict[str, Any]) -> bool:
        """Upload analysis results to external API."""
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                data = {
                    'analysis_data': json.dumps(analysis_data),
                    'timestamp': analysis_data.get('generation_timestamp', '')
                }
                
                response = self.session.post(
                    f'{self.base_url}/upload-analysis',
                    files=files,
                    data=data
                )
                
                response.raise_for_status()
                return True
                
        except requests.exceptions.RequestException as e:
            print(f"API upload failed: {e}")
            return False
    
    def get_compliance_rules(self) -> Dict[str, Any]:
        """Fetch compliance rules from external system."""
        try:
            response = self.session.get(f'{self.base_url}/compliance-rules')
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Failed to fetch compliance rules: {e}")
            return {}
    
    def send_alert(self, alert_data: Dict[str, Any]) -> bool:
        """Send alert to external monitoring system."""
        try:
            response = self.session.post(
                f'{self.base_url}/alerts',
                json=alert_data
            )
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            print(f"Failed to send alert: {e}")
            return False

# Usage example
# client = PowerQueryAPIClient("https://api.company.com", "your-api-key")
# success = client.upload_analysis_results("sample.xlsx", analysis_data)
```

### Webhook Integration

Set up webhook receivers for real-time integration:

```python
# webhook_receiver.py
from flask import Flask, request, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)

@app.route('/webhook/analysis-complete', methods=['POST'])
def analysis_complete_webhook():
    """Webhook endpoint for analysis completion notifications."""
    try:
        data = request.get_json()
        
        # Process analysis results
        file_name = data.get('file_name')
        security_score = data.get('security_score')
        query_count = data.get('query_count')
        
        # Log the event
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'event': 'analysis_complete',
            'file_name': file_name,
            'security_score': security_score,
            'query_count': query_count
        }
        
        # Save to log file
        with open('analysis_log.jsonl', 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
        
        # Trigger additional actions based on results
        if security_score > 7.0:
            # High security risk - send alert
            send_security_alert(file_name, security_score)
        
        return jsonify({'status': 'success'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/webhook/security-finding', methods=['POST'])
def security_finding_webhook():
    """Webhook endpoint for security finding notifications."""
    try:
        data = request.get_json()
        
        # Process security finding
        finding = data.get('finding', {})
        severity = finding.get('severity')
        category = finding.get('category')
        
        # Take action based on severity
        if severity == 'HIGH':
            # Send immediate notification
            send_immediate_alert(finding)
        
        # Log the finding
        log_security_finding(finding)
        
        return jsonify({'status': 'processed'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def send_security_alert(file_name: str, security_score: float):
    """Send security alert for high-risk files."""
    alert_data = {
        'type': 'security_alert',
        'file_name': file_name,
        'security_score': security_score,
        'timestamp': datetime.utcnow().isoformat(),
        'priority': 'HIGH'
    }
    
    # Send to external alerting system
    # This could be Slack, email, SMS, etc.
    print(f"Security alert sent for {file_name}: Score {security_score}")

def send_immediate_alert(finding: Dict[str, Any]):
    """Send immediate alert for critical findings."""
    # Implementation for sending alerts via preferred channel
    print(f"Critical finding detected: {finding.get('description')}")

def log_security_finding(finding: Dict[str, Any]):
    """Log security finding to file."""
    with open('security_findings.log', 'a') as f:
        f.write(f"{datetime.utcnow().isoformat()}: {json.dumps(finding)}\n")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
```

## Step 2: Database Integration

### SQL Database Integration

Connect to SQL databases for storing analysis results:

```python
# database_integration.py
import sqlite3
import json
from typing import Dict, Any, List
from datetime import datetime
from pathlib import Path

class AnalysisDatabase:
    """Database integration for storing analysis results."""
    
    def __init__(self, db_path: str = "analysis.db"):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize database schema."""
        with sqlite3.connect(self.db_path) as conn:
            # Create tables
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS files (
                    id INTEGER PRIMARY KEY,
                    file_path TEXT UNIQUE,
                    file_size INTEGER,
                    last_analyzed TIMESTAMP,
                    query_count INTEGER,
                    security_score REAL
                );
                
                CREATE TABLE IF NOT EXISTS queries (
                    id INTEGER PRIMARY KEY,
                    file_id INTEGER,
                    query_name TEXT,
                    connection_type TEXT,
                    m_code_length INTEGER,
                    FOREIGN KEY (file_id) REFERENCES files (id)
                );
                
                CREATE TABLE IF NOT EXISTS security_findings (
                    id INTEGER PRIMARY KEY,
                    file_id INTEGER,
                    severity TEXT,
                    category TEXT,
                    description TEXT,
                    recommendation TEXT,
                    FOREIGN KEY (file_id) REFERENCES files (id)
                );
                
                CREATE TABLE IF NOT EXISTS dependencies (
                    id INTEGER PRIMARY KEY,
                    file_id INTEGER,
                    source_query TEXT,
                    target_query TEXT,
                    dependency_type TEXT,
                    FOREIGN KEY (file_id) REFERENCES files (id)
                );
            """)
            conn.commit()
    
    def store_analysis_results(self, file_path: str, analysis_data: Dict[str, Any]) -> bool:
        """Store analysis results in database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Store file metadata
                file_info = analysis_data.get('metadata', {}).get('file_info', {})
                conn.execute("""
                    INSERT OR REPLACE INTO files 
                    (file_path, file_size, last_analyzed, query_count, security_score)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    file_path,
                    file_info.get('size_bytes', 0),
                    datetime.utcnow().isoformat(),
                    len(analysis_data.get('queries', [])),
                    analysis_data.get('security', {}).get('risk_score', 0)
                ))
                
                # Get file ID
                file_id = conn.execute(
                    "SELECT id FROM files WHERE file_path = ?", 
                    (file_path,)
                ).fetchone()[0]
                
                # Store queries
                for query in analysis_data.get('queries', []):
                    conn.execute("""
                        INSERT INTO queries 
                        (file_id, query_name, connection_type, m_code_length)
                        VALUES (?, ?, ?, ?)
                    """, (
                        file_id,
                        query.get('name'),
                        query.get('connection_type'),
                        len(query.get('m_code_raw', ''))
                    ))
                
                # Store security findings
                security = analysis_data.get('security', {})
                for finding in security.get('findings', []):
                    conn.execute("""
                        INSERT INTO security_findings 
                        (file_id, severity, category, description, recommendation)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        file_id,
                        finding.get('severity'),
                        finding.get('category'),
                        finding.get('description'),
                        finding.get('recommendation')
                    ))
                
                # Store dependencies
                dependencies = analysis_data.get('dependencies', {})
                for edge in dependencies.get('edges', []):
                    conn.execute("""
                        INSERT INTO dependencies 
                        (file_id, source_query, target_query, dependency_type)
                        VALUES (?, ?, ?, ?)
                    """, (
                        file_id,
                        edge.get('source_query'),
                        edge.get('target_query'),
                        edge.get('dependency_type')
                    ))
                
                conn.commit()
                return True
                
        except Exception as e:
            print(f"Database storage failed: {e}")
            return False
    
    def get_file_history(self, file_path: str) -> List[Dict[str, Any]]:
        """Get analysis history for a file."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT * FROM files 
                WHERE file_path = ? 
                ORDER BY last_analyzed DESC
            """, (file_path,))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_security_trends(self) -> List[Dict[str, Any]]:
        """Get security trends across all files."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT 
                    DATE(last_analyzed) as date,
                    AVG(security_score) as avg_score,
                    COUNT(*) as file_count
                FROM files 
                WHERE last_analyzed >= DATE('now', '-30 days')
                GROUP BY DATE(last_analyzed)
                ORDER BY date
            """)
            
            return [dict(row) for row in cursor.fetchall()]

# Usage example
# db = AnalysisDatabase()
# success = db.store_analysis_results("sample.xlsx", analysis_data)
```

### NoSQL Database Integration

Integrate with NoSQL databases like MongoDB:

```python
# nosql_integration.py
from pymongo import MongoClient
from typing import Dict, Any
from datetime import datetime
import json

class NoSQLAnalysisStorage:
    """NoSQL database integration for analysis storage."""
    
    def __init__(self, connection_string: str, database_name: str = "powerquery"):
        self.client = MongoClient(connection_string)
        self.db = self.client[database_name]
        self.analyses = self.db.analyses
        self.findings = self.db.findings
    
    def store_analysis(self, file_path: str, analysis_data: Dict[str, Any]) -> bool:
        """Store complete analysis in NoSQL database."""
        try:
            # Add metadata
            analysis_data['file_path'] = file_path
            analysis_data['stored_at'] = datetime.utcnow()
            analysis_data['version'] = '1.0'
            
            # Insert analysis
            result = self.analyses.insert_one(analysis_data)
            
            # Index frequently queried fields
            self.analyses.create_index("file_path")
            self.analyses.create_index("security.risk_score")
            self.analyses.create_index("stored_at")
            
            # Store individual findings for easier querying
            self._store_individual_findings(file_path, analysis_data)
            
            return True
            
        except Exception as e:
            print(f"NoSQL storage failed: {e}")
            return False
    
    def _store_individual_findings(self, file_path: str, analysis_data: Dict[str, Any]):
        """Store individual findings for easier querying."""
        security = analysis_data.get('security', {})
        for finding in security.get('findings', []):
            finding_record = {
                'file_path': file_path,
                'finding': finding,
                'stored_at': datetime.utcnow(),
                'security_score': analysis_data.get('security', {}).get('risk_score', 0)
            }
            self.findings.insert_one(finding_record)
    
    def get_recent_analyses(self, limit: int = 10) -> list:
        """Get recent analyses."""
        cursor = self.analyses.find().sort('stored_at', -1).limit(limit)
        return list(cursor)
    
    def get_high_risk_files(self, threshold: float = 7.0) -> list:
        """Get files with high security risk."""
        cursor = self.analyses.find({
            'security.risk_score': {'$gte': threshold}
        }).sort('security.risk_score', -1)
        return list(cursor)
    
    def get_findings_by_category(self, category: str) -> list:
        """Get findings by category."""
        cursor = self.findings.find({
            'finding.category': category
        }).sort('stored_at', -1)
        return list(cursor)

# Usage example
# storage = NoSQLAnalysisStorage("mongodb://localhost:27017/")
# success = storage.store_analysis("sample.xlsx", analysis_data)
```

## Step 3: CI/CD Pipeline Integration

### GitHub Actions Integration

Create GitHub Actions workflows for automated analysis:

```yaml
# .github/workflows/powerquery-analysis.yml
name: Power Query Analysis
on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]
  schedule:
    - cron: '0 2 * * 1'  # Weekly on Mondays

jobs:
  analyze-excel-files:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    
    - name: Install Excel Power Query Extractor
      run: |
        pip install excel-pq-extractor
    
    - name: Find Excel files
      id: find_files
      run: |
        echo "excel_files=$(find . -name '*.xlsx' -o -name '*.xlsm' | tr '\n' ' ')" >> $GITHUB_OUTPUT
    
    - name: Analyze Excel files
      if: steps.find_files.outputs.excel_files != ''
      run: |
        excel-pq-extractor batch . \
          --recursive \
          --pattern "*.xlsx,*.xlsm" \
          --format json,html \
          --output ./analysis-results/ \
          --parallel 5
    
    - name: Check for security issues
      run: |
        # Check if any files have high security risk
        find ./analysis-results/ -name "*.json" -exec python -c "
import json
import sys
data = json.load(open(sys.argv[1]))
if data.get('security', {}).get('risk_score', 0) > 7.0:
    print(f'High security risk in {sys.argv[1]}')
    sys.exit(1)
" {} \;
    
    - name: Upload analysis results
      uses: actions/upload-artifact@v3
      with:
        name: analysis-results
        path: ./analysis-results/
    
    - name: Comment on PR with summary
      if: github.event_name == 'pull_request'
      uses: actions/github-script@v6
      with:
        script: |
          const fs = require('fs');
          const results = fs.readdirSync('./analysis-results/')
            .filter(f => f.endsWith('.json'))
            .map(f => JSON.parse(fs.readFileSync(`./analysis-results/${f}`)));
          
          const summary = results.map(r => ({
            file: r.metadata.file_info.file_path,
            queries: r.queries.length,
            securityScore: r.security.risk_score
          }));
          
          const comment = `## Power Query Analysis Results\n\n${summary.map(s => 
            `- ${s.file}: ${s.queries} queries, Security Score: ${s.securityScore.toFixed(1)}/10`
          ).join('\n')}`;
          
          github.rest.issues.createComment({
            issue_number: context.issue.number,
            owner: context.repo.owner,
            repo: context.repo.repo,
            body: comment
          });
```

### Jenkins Pipeline Integration

Create Jenkins pipeline for continuous analysis:

```groovy
// Jenkinsfile
pipeline {
    agent any
    
    stages {
        stage('Setup') {
            steps {
                sh 'pip install excel-pq-extractor'
            }
        }
        
        stage('Find Excel Files') {
            steps {
                script {
                    def excelFiles = sh(
                        script: "find . -name '*.xlsx' -o -name '*.xlsm'",
                        returnStdout: true
                    ).trim().split('\n')
                    
                    env.EXCEL_FILES = excelFiles.join(',')
                    echo "Found ${excelFiles.size()} Excel files"
                }
            }
        }
        
        stage('Analyze Files') {
            when {
                expression { env.EXCEL_FILES && !env.EXCEL_FILES.trim().isEmpty() }
            }
            steps {
                sh '''
                    mkdir -p analysis-results
                    excel-pq-extractor batch . \
                      --recursive \
                      --pattern "*.xlsx,*.xlsm" \
                      --format json,html \
                      --output ./analysis-results/ \
                      --parallel 10
                '''
            }
            post {
                always {
                    archiveArtifacts artifacts: 'analysis-results/**/*', fingerprint: true
                }
            }
        }
        
        stage('Security Check') {
            steps {
                script {
                    def highRiskFiles = sh(
                        script: '''
                            find ./analysis-results/ -name "*.json" -exec python -c "
import json
import sys
data = json.load(open(sys.argv[1]))
if data.get('security', {}).get('risk_score', 0) > 7.0:
    print(sys.argv[1])
" {} \\; 2>/dev/null
                        ''',
                        returnStdout: true
                    ).trim()
                    
                    if (highRiskFiles) {
                        echo "High security risk files detected:\n${highRiskFiles}"
                        currentBuild.result = 'UNSTABLE'
                    }
                }
            }
        }
        
        stage('Generate Dashboard') {
            steps {
                sh '''
                    # Generate summary dashboard
                    python scripts/generate_dashboard.py ./analysis-results/ ./dashboard/
                '''
            }
            post {
                success {
                    publishHTML([
                        allowMissing: false,
                        alwaysLinkToLastBuild: true,
                        keepAll: true,
                        reportDir: './dashboard/',
                        reportFiles: 'index.html',
                        reportName: 'Analysis Dashboard'
                    ])
                }
            }
        }
    }
    
    post {
        failure {
            script {
                // Send notification on failure
                emailext (
                    subject: "Power Query Analysis Failed - ${env.JOB_NAME} ${env.BUILD_NUMBER}",
                    body: "The Power Query analysis pipeline failed. Please check the build logs.",
                    to: "team@example.com"
                )
            }
        }
    }
}
```

## Step 4: Custom Integration Workflows

### Event-Driven Architecture

Create an event-driven integration system:

```python
# event_driven_integration.py
import asyncio
import json
from typing import Dict, Any, Callable
from pathlib import Path
from datetime import datetime
import aiofiles

class EventManager:
    """Event manager for integration workflows."""
    
    def __init__(self):
        self.listeners = {}
    
    def subscribe(self, event_type: str, callback: Callable):
        """Subscribe to an event type."""
        if event_type not in self.listeners:
            self.listeners[event_type] = []
        self.listeners[event_type].append(callback)
    
    async def emit(self, event_type: str, data: Dict[str, Any]):
        """Emit an event to all listeners."""
        if event_type in self.listeners:
            for callback in self.listeners[event_type]:
                try:
                    await callback(data)
                except Exception as e:
                    print(f"Error in event listener: {e}")

class IntegrationWorkflow:
    """Integration workflow manager."""
    
    def __init__(self):
        self.event_manager = EventManager()
        self.setup_listeners()
    
    def setup_listeners(self):
        """Set up event listeners for integration workflows."""
        self.event_manager.subscribe('analysis_complete', self.on_analysis_complete)
        self.event_manager.subscribe('security_finding', self.on_security_finding)
        self.event_manager.subscribe('batch_complete', self.on_batch_complete)
    
    async def on_analysis_complete(self, data: Dict[str, Any]):
        """Handle analysis completion event."""
        file_path = data.get('file_path')
        security_score = data.get('security_score')
        
        # Log completion
        await self.log_event('analysis_complete', data)
        
        # Send to database
        await self.store_analysis_results(data)
        
        # Check for high security risk
        if security_score > 7.0:
            await self.event_manager.emit('high_security_risk', data)
    
    async def on_security_finding(self, data: Dict[str, Any]):
        """Handle security finding event."""
        severity = data.get('finding', {}).get('severity')
        
        # Log finding
        await self.log_event('security_finding', data)
        
        # Send alert for high severity findings
        if severity == 'HIGH':
            await self.send_alert(data)
    
    async def on_batch_complete(self, data: Dict[str, Any]):
        """Handle batch completion event."""
        # Generate summary report
        await self.generate_batch_summary(data)
        
        # Update dashboard
        await self.update_dashboard(data)
    
    async def log_event(self, event_type: str, data: Dict[str, Any]):
        """Log event to file."""
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'event_type': event_type,
            'data': data
        }
        
        async with aiofiles.open('integration_events.log', 'a') as f:
            await f.write(json.dumps(log_entry) + '\n')
    
    async def store_analysis_results(self, data: Dict[str, Any]):
        """Store analysis results in database."""
        # Implementation for storing results
        pass
    
    async def send_alert(self, data: Dict[str, Any]):
        """Send alert for critical findings."""
        # Implementation for sending alerts
        print(f"ALERT: Critical finding detected in {data.get('file_path')}")
    
    async def generate_batch_summary(self, data: Dict[str, Any]):
        """Generate batch summary report."""
        # Implementation for generating summary
        pass
    
    async def update_dashboard(self, data: Dict[str, Any]):
        """Update dashboard with batch results."""
        # Implementation for updating dashboard
        pass

# Usage example
# workflow = IntegrationWorkflow()
# await workflow.event_manager.emit('analysis_complete', analysis_data)
```

### Microservices Integration

Create microservices for distributed integration:

```python
# microservice_integration.py
from fastapi import FastAPI, BackgroundTasks
import asyncio
import json
from typing import Dict, Any
import redis
import pika

app = FastAPI(title="Power Query Integration Service")

# Redis for caching and messaging
redis_client = redis.Redis(host='localhost', port=6379, db=0)

# RabbitMQ for message queuing
connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
channel = connection.channel()
channel.queue_declare(queue='analysis_queue')

@app.post("/analyze")
async def analyze_file(file_path: str, background_tasks: BackgroundTasks):
    """Trigger file analysis asynchronously."""
    # Add to analysis queue
    channel.basic_publish(
        exchange='',
        routing_key='analysis_queue',
        body=json.dumps({'file_path': file_path})
    )
    
    return {"status": "queued", "file_path": file_path}

@app.post("/webhook/analysis-result")
async def analysis_result_webhook(result: Dict[str, Any]):
    """Receive analysis results from external systems."""
    # Store result in cache
    redis_client.setex(
        f"analysis:{result.get('file_path')}",
        3600,  # 1 hour expiration
        json.dumps(result)
    )
    
    # Trigger integration workflows
    background_tasks.add_task(process_analysis_result, result)
    
    return {"status": "processed"}

async def process_analysis_result(result: Dict[str, Any]):
    """Process analysis result and trigger integrations."""
    # Send to database
    await store_in_database(result)
    
    # Check for security issues
    if result.get('security', {}).get('risk_score', 0) > 7.0:
        await send_security_alert(result)
    
    # Update monitoring system
    await update_monitoring(result)

async def store_in_database(result: Dict[str, Any]):
    """Store result in database."""
    # Implementation for database storage
    pass

async def send_security_alert(result: Dict[str, Any]):
    """Send security alert."""
    # Implementation for sending alerts
    pass

async def update_monitoring(result: Dict[str, Any]):
    """Update monitoring system."""
    # Implementation for monitoring updates
    pass

# Message consumer for analysis queue
def process_analysis_message(ch, method, properties, body):
    """Process analysis message from queue."""
    try:
        message = json.loads(body)
        file_path = message.get('file_path')
        
        # Perform analysis
        # result = perform_analysis(file_path)
        
        # Send result to webhook
        # requests.post('http://localhost:8000/webhook/analysis-result', json=result)
        
        # Acknowledge message
        ch.basic_ack(delivery_tag=method.delivery_tag)
        
    except Exception as e:
        print(f"Error processing message: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

# Start consuming messages
channel.basic_consume(queue='analysis_queue', on_message_callback=process_analysis_message)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## Step 5: Monitoring and Alerting

### Real-time Monitoring Dashboard

Create a monitoring dashboard for integration systems:

```python
# monitoring_dashboard.py
import dash
from dash import dcc, html, Input, Output
import plotly.graph_objs as go
from datetime import datetime, timedelta
import sqlite3
import json

app = dash.Dash(__name__)

app.layout = html.Div([
    html.H1("Power Query Integration Dashboard"),
    
    # Real-time metrics
    html.Div([
        html.Div([
            html.H3("Files Analyzed"),
            html.Div(id="files-analyzed", style={"font-size": "2em"})
        ], className="metric-card"),
        
        html.Div([
            html.H3("Average Security Score"),
            html.Div(id="avg-security-score", style={"font-size": "2em"})
        ], className="metric-card"),
        
        html.Div([
            html.H3("High Risk Files"),
            html.Div(id="high-risk-files", style={"font-size": "2em"})
        ], className="metric-card"),
    ], className="metrics-container"),
    
    # Charts
    html.Div([
        dcc.Graph(id="security-trend-chart"),
        dcc.Graph(id="file-volume-chart")
    ]),
    
    # Recent findings
    html.Div([
        html.H3("Recent Security Findings"),
        html.Div(id="recent-findings")
    ]),
    
    # Refresh interval
    dcc.Interval(
        id='interval-component',
        interval=30*1000,  # 30 seconds
        n_intervals=0
    )
])

@app.callback(
    [Output('files-analyzed', 'children'),
     Output('avg-security-score', 'children'),
     Output('high-risk-files', 'children'),
     Output('security-trend-chart', 'figure'),
     Output('file-volume-chart', 'figure'),
     Output('recent-findings', 'children')],
    [Input('interval-component', 'n_intervals')]
)
def update_dashboard(n):
    """Update dashboard with latest data."""
    # Get metrics from database
    db = sqlite3.connect('analysis.db')
    db.row_factory = sqlite3.Row
    
    # Files analyzed today
    files_analyzed = db.execute("""
        SELECT COUNT(*) FROM files 
        WHERE DATE(last_analyzed) = DATE('now')
    """).fetchone()[0]
    
    # Average security score
    avg_score = db.execute("""
        SELECT AVG(security_score) FROM files 
        WHERE last_analyzed >= datetime('now', '-1 hour')
    """).fetchone()[0] or 0
    
    # High risk files
    high_risk_files = db.execute("""
        SELECT COUNT(*) FROM files 
        WHERE security_score > 7.0
    """).fetchone()[0]
    
    # Security trend data
    trend_data = db.execute("""
        SELECT 
            DATE(last_analyzed) as date,
            AVG(security_score) as avg_score
        FROM files 
        WHERE last_analyzed >= DATE('now', '-7 days')
        GROUP BY DATE(last_analyzed)
        ORDER BY date
    """).fetchall()
    
    # File volume data
    volume_data = db.execute("""
        SELECT 
            DATE(last_analyzed) as date,
            COUNT(*) as file_count
        FROM files 
        WHERE last_analyzed >= DATE('now', '-7 days')
        GROUP BY DATE(last_analyzed)
        ORDER BY date
    """).fetchall()
    
    # Recent findings
    recent_findings = db.execute("""
        SELECT f.file_path, s.severity, s.description
        FROM security_findings s
        JOIN files f ON s.file_id = f.id
        ORDER BY s.id DESC
        LIMIT 10
    """).fetchall()
    
    db.close()
    
    # Create charts
    security_trend_fig = go.Figure()
    security_trend_fig.add_trace(go.Scatter(
        x=[row[0] for row in trend_data],
        y=[row[1] for row in trend_data],
        mode='lines+markers',
        name='Average Security Score'
    ))
    security_trend_fig.update_layout(title="Security Score Trend (Last 7 Days)")
    
    volume_fig = go.Figure()
    volume_fig.add_trace(go.Bar(
        x=[row[0] for row in volume_data],
        y=[row[1] for row in volume_data],
        name='Files Analyzed'
    ))
    volume_fig.update_layout(title="Analysis Volume (Last 7 Days)")
    
    # Format recent findings
    findings_html = html.Table([
        html.Thead([
            html.Tr([html.Th("File"), html.Th("Severity"), html.Th("Description")])
        ]),
        html.Tbody([
            html.Tr([
                html.Td(row[0]),
                html.Td(row[1]),
                html.Td(row[2])
            ]) for row in recent_findings
        ])
    ])
    
    return (
        str(files_analyzed),
        f"{avg_score:.1f}/10",
        str(high_risk_files),
        security_trend_fig,
        volume_fig,
        findings_html
    )

if __name__ == '__main__':
    app.run_server(debug=True)
```

### Alerting System

Create an alerting system for integration monitoring:

```python
# alerting_system.py
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import slack
from typing import Dict, Any
import asyncio
from datetime import datetime

class AlertManager:
    """Alert manager for integration system monitoring."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.slack_client = None
        
        # Initialize Slack client if configured
        if 'slack' in config:
            self.slack_client = slack.WebClient(token=config['slack']['token'])
    
    async def send_alert(self, alert_type: str, message: str, severity: str = "MEDIUM"):
        """Send alert through configured channels."""
        tasks = []
        
        # Email alert
        if 'email' in self.config:
            tasks.append(self._send_email_alert(alert_type, message, severity))
        
        # Slack alert
        if self.slack_client and 'slack' in self.config:
            tasks.append(self._send_slack_alert(alert_type, message, severity))
        
        # Webhook alert
        if 'webhook' in self.config:
            tasks.append(self._send_webhook_alert(alert_type, message, severity))
        
        # Execute all alert methods concurrently
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _send_email_alert(self, alert_type: str, message: str, severity: str):
        """Send email alert."""
        try:
            email_config = self.config['email']
            
            msg = MIMEMultipart()
            msg['From'] = email_config['from']
            msg['To'] = ', '.join(email_config['to'])
            msg['Subject'] = f"[{severity}] Power Query Alert: {alert_type}"
            
            body = f"""
            Alert Type: {alert_type}
            Severity: {severity}
            Time: {datetime.utcnow().isoformat()}
            
            Message:
            {message}
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
            server.starttls()
            server.login(email_config['username'], email_config['password'])
            server.send_message(msg)
            server.quit()
            
        except Exception as e:
            print(f"Failed to send email alert: {e}")
    
    async def _send_slack_alert(self, alert_type: str, message: str, severity: str):
        """Send Slack alert."""
        try:
            color_map = {
                "LOW": "good",
                "MEDIUM": "warning",
                "HIGH": "danger"
            }
            
            await self.slack_client.chat_postMessage(
                channel=self.config['slack']['channel'],
                attachments=[{
                    "color": color_map.get(severity, "warning"),
                    "title": f"Power Query Alert: {alert_type}",
                    "text": message,
                    "fields": [
                        {
                            "title": "Severity",
                            "value": severity,
                            "short": True
                        },
                        {
                            "title": "Time",
                            "value": datetime.utcnow().isoformat(),
                            "short": True
                        }
                    ]
                }]
            )
            
        except Exception as e:
            print(f"Failed to send Slack alert: {e}")
    
    async def _send_webhook_alert(self, alert_type: str, message: str, severity: str):
        """Send webhook alert."""
        try:
            import requests
            
            webhook_config = self.config['webhook']
            payload = {
                "alert_type": alert_type,
                "message": message,
                "severity": severity,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            response = requests.post(
                webhook_config['url'],
                json=payload,
                headers=webhook_config.get('headers', {})
            )
            response.raise_for_status()
            
        except Exception as e:
            print(f"Failed to send webhook alert: {e}")

# Configuration example
ALERT_CONFIG = {
    "email": {
        "smtp_server": "smtp.company.com",
        "smtp_port": 587,
        "username": "alerts@company.com",
        "password": "password",
        "from": "alerts@company.com",
        "to": ["team@company.com", "manager@company.com"]
    },
    "slack": {
        "token": "xoxb-your-slack-token",
        "channel": "#powerquery-alerts"
    },
    "webhook": {
        "url": "https://api.monitoring.com/webhooks/powerquery",
        "headers": {
            "Authorization": "Bearer your-token"
        }
    }
}

# Usage
# alert_manager = AlertManager(ALERT_CONFIG)
# await alert_manager.send_alert("high_security_risk", "File has security score > 7.0", "HIGH")
```

## Step 6: Plugin Architecture

### Custom Plugin Framework

Create a plugin architecture for extensible integrations:

```python
# plugin_framework.py
from abc import ABC, abstractmethod
from typing import Dict, Any, List
import importlib
import os

class IntegrationPlugin(ABC):
    """Base class for integration plugins."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = self.__class__.__name__
        self.version = "1.0.0"
    
    @abstractmethod
    async def initialize(self):
        """Initialize the plugin."""
        pass
    
    @abstractmethod
    async def process_event(self, event_type: str, data: Dict[str, Any]):
        """Process integration events."""
        pass
    
    @abstractmethod
    async def cleanup(self):
        """Clean up plugin resources."""
        pass

class PluginManager:
    """Plugin manager for integration system."""
    
    def __init__(self):
        self.plugins: Dict[str, IntegrationPlugin] = {}
        self.event_handlers: Dict[str, List[IntegrationPlugin]] = {}
    
    def load_plugins(self, plugin_dir: str = "./plugins"):
        """Load plugins from directory."""
        if not os.path.exists(plugin_dir):
            return
        
        for filename in os.listdir(plugin_dir):
            if filename.endswith('.py') and not filename.startswith('__'):
                try:
                    module_name = filename[:-3]  # Remove .py extension
                    spec = importlib.util.spec_from_file_location(
                        module_name, 
                        os.path.join(plugin_dir, filename)
                    )
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    # Find plugin class
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        if (isinstance(attr, type) and 
                            issubclass(attr, IntegrationPlugin) and 
                            attr != IntegrationPlugin):
                            # Initialize plugin
                            plugin_config = self._get_plugin_config(module_name)
                            plugin = attr(plugin_config)
                            self.plugins[module_name] = plugin
                            print(f"Loaded plugin: {module_name}")
                            break
                            
                except Exception as e:
                    print(f"Failed to load plugin {filename}: {e}")
    
    def _get_plugin_config(self, plugin_name: str) -> Dict[str, Any]:
        """Get configuration for plugin."""
        # In a real implementation, this would load from config files
        return {}
    
    async def initialize_plugins(self):
        """Initialize all loaded plugins."""
        for name, plugin in self.plugins.items():
            try:
                await plugin.initialize()
                print(f"Initialized plugin: {name}")
            except Exception as e:
                print(f"Failed to initialize plugin {name}: {e}")
    
    async def register_event_handler(self, event_type: str, plugin: IntegrationPlugin):
        """Register plugin for specific event type."""
        if event_type not in self.event_handlers:
            self.event_handlers[event_type] = []
        self.event_handlers[event_type].append(plugin)
    
    async def emit_event(self, event_type: str, data: Dict[str, Any]):
        """Emit event to all registered handlers."""
        if event_type in self.event_handlers:
            for plugin in self.event_handlers[event_type]:
                try:
                    await plugin.process_event(event_type, data)
                except Exception as e:
                    print(f"Error in plugin event handler: {e}")
    
    async def cleanup_plugins(self):
        """Clean up all plugins."""
        for name, plugin in self.plugins.items():
            try:
                await plugin.cleanup()
                print(f"Cleaned up plugin: {name}")
            except Exception as e:
                print(f"Error cleaning up plugin {name}: {e}")

# Example plugin implementations
class DatabasePlugin(IntegrationPlugin):
    """Plugin for database integration."""
    
    async def initialize(self):
        """Initialize database connection."""
        # Implementation for database initialization
        print(f"Database plugin initialized with config: {self.config}")
    
    async def process_event(self, event_type: str, data: Dict[str, Any]):
        """Process events and store in database."""
        if event_type == "analysis_complete":
            # Store analysis results
            print(f"Storing analysis results for {data.get('file_path')}")
        elif event_type == "security_finding":
            # Store security finding
            print(f"Storing security finding: {data.get('finding', {}).get('description')}")
    
    async def cleanup(self):
        """Clean up database connection."""
        print("Database plugin cleaned up")

class NotificationPlugin(IntegrationPlugin):
    """Plugin for notification integration."""
    
    async def initialize(self):
        """Initialize notification system."""
        print(f"Notification plugin initialized with config: {self.config}")
    
    async def process_event(self, event_type: str, data: Dict[str, Any]):
        """Process events and send notifications."""
        if event_type == "high_security_risk":
            # Send high-risk alert
            print(f"Sending alert for high-risk file: {data.get('file_path')}")
        elif event_type == "batch_complete":
            # Send batch completion notification
            print(f"Sending batch completion notification")
    
    async def cleanup(self):
        """Clean up notification system."""
        print("Notification plugin cleaned up")

# Usage example
# plugin_manager = PluginManager()
# plugin_manager.load_plugins("./plugins")
# await plugin_manager.initialize_plugins()
# await plugin_manager.emit_event("analysis_complete", analysis_data)
```

### Plugin Development Guide

Create example plugins for common integrations:

```python
# plugins/jira_integration.py
"""
Jira Integration Plugin

This plugin creates Jira tickets for security findings and integration issues.
"""

from plugin_framework import IntegrationPlugin
from typing import Dict, Any
import requests

class JiraIntegrationPlugin(IntegrationPlugin):
    """Plugin for Jira integration."""
    
    async def initialize(self):
        """Initialize Jira connection."""
        self.jira_url = self.config.get('jira_url')
        self.username = self.config.get('username')
        self.api_token = self.config.get('api_token')
        self.project_key = self.config.get('project_key', 'PQ')
        
        if not all([self.jira_url, self.username, self.api_token]):
            raise ValueError("Jira configuration incomplete")
    
    async def process_event(self, event_type: str, data: Dict[str, Any]):
        """Process events and create Jira tickets."""
        if event_type == "security_finding":
            await self._create_security_ticket(data)
        elif event_type == "integration_error":
            await self._create_error_ticket(data)
    
    async def _create_security_ticket(self, data: Dict[str, Any]):
        """Create Jira ticket for security finding."""
        finding = data.get('finding', {})
        
        issue_data = {
            "fields": {
                "project": {"key": self.project_key},
                "summary": f"Security Finding: {finding.get('description', 'Unknown')}",
                "description": self._format_security_description(data),
                "issuetype": {"name": "Task"},
                "priority": {"name": self._get_priority(finding.get('severity', 'MEDIUM'))},
                "labels": ["powerquery", "security", finding.get('category', 'general')]
            }
        }
        
        await self._create_jira_issue(issue_data)
    
    def _format_security_description(self, data: Dict[str, Any]) -> str:
        """Format security finding description."""
        finding = data.get('finding', {})
        return f"""
        Security Finding Report
        
        File: {data.get('file_path')}
        Severity: {finding.get('severity')}
        Category: {finding.get('category')}
        Description: {finding.get('description')}
        Recommendation: {finding.get('recommendation')}
        
        Analysis Timestamp: {data.get('timestamp')}
        """
    
    def _get_priority(self, severity: str) -> str:
        """Map severity to Jira priority."""
        priority_map = {
            "HIGH": "High",
            "MEDIUM": "Medium",
            "LOW": "Low"
        }
        return priority_map.get(severity.upper(), "Medium")
    
    async def _create_jira_issue(self, issue_data: Dict[str, Any]):
        """Create Jira issue."""
        try:
            response = requests.post(
                f"{self.jira_url}/rest/api/2/issue",
                json=issue_data,
                auth=(self.username, self.api_token),
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            print(f"Created Jira issue: {response.json().get('key')}")
        except Exception as e:
            print(f"Failed to create Jira issue: {e}")
    
    async def cleanup(self):
        """Clean up Jira connection."""
        pass

# plugins/slack_integration.py
"""
Slack Integration Plugin

This plugin sends notifications to Slack channels for various events.
"""

from plugin_framework import IntegrationPlugin
import slack
from typing import Dict, Any

class SlackIntegrationPlugin(IntegrationPlugin):
    """Plugin for Slack integration."""
    
    async def initialize(self):
        """Initialize Slack connection."""
        self.slack_token = self.config.get('slack_token')
        self.default_channel = self.config.get('default_channel', '#general')
        
        if not self.slack_token:
            raise ValueError("Slack token not configured")
        
        self.client = slack.WebClient(token=self.slack_token)
    
    async def process_event(self, event_type: str, data: Dict[str, Any]):
        """Process events and send Slack notifications."""
        if event_type == "analysis_complete":
            await self._send_analysis_notification(data)
        elif event_type == "security_finding":
            await self._send_security_alert(data)
        elif event_type == "batch_complete":
            await self._send_batch_summary(data)
    
    async def _send_analysis_notification(self, data: Dict[str, Any]):
        """Send analysis completion notification."""
        file_path = data.get('file_path')
        security_score = data.get('security_score')
        
        message = f"✅ Analysis complete for `{file_path}`\n"
        message += f"Security Score: {security_score:.1f}/10.0"
        
        await self._send_message(message)
    
    async def _send_security_alert(self, data: Dict[str, Any]):
        """Send security finding alert."""
        finding = data.get('finding', {})
        severity = finding.get('severity', 'MEDIUM')
        
        # Choose channel based on severity
        channel = self._get_channel_for_severity(severity)
        
        message = f"⚠️ Security Finding Detected\n"
        message += f"File: {data.get('file_path')}\n"
        message += f"Severity: {severity}\n"
        message += f"Description: {finding.get('description')}"
        
        await self._send_message(message, channel)
    
    async def _send_batch_summary(self, data: Dict[str, Any]):
        """Send batch processing summary."""
        summary = data.get('summary', {})
        
        message = "📊 Batch Analysis Complete\n"
        message += f"Files Processed: {summary.get('files_processed', 0)}\n"
        message += f"Average Security Score: {summary.get('avg_security_score', 0):.1f}/10.0\n"
        message += f"High Risk Files: {summary.get('high_risk_files', 0)}"
        
        await self._send_message(message)
    
    def _get_channel_for_severity(self, severity: str) -> str:
        """Get appropriate channel for severity level."""
        channel_map = {
            "HIGH": "#security-alerts",
            "MEDIUM": "#powerquery-notifications",
            "LOW": "#powerquery-notifications"
        }
        return channel_map.get(severity.upper(), self.default_channel)
    
    async def _send_message(self, message: str, channel: str = None):
        """Send message to Slack."""
        try:
            await self.client.chat_postMessage(
                channel=channel or self.default_channel,
                text=message
            )
        except Exception as e:
            print(f"Failed to send Slack message: {e}")
    
    async def cleanup(self):
        """Clean up Slack connection."""
        pass
```

## Best Practices for Integration

### Security Best Practices

1. **API Key Management**: Use environment variables or secure vaults for API keys
2. **Data Sanitization**: Sanitize data before sending to external systems
3. **Authentication**: Implement proper authentication for all integrations
4. **Encryption**: Use HTTPS/TLS for all external communications
5. **Access Control**: Limit integration access to authorized systems only

### Performance Optimization

1. **Asynchronous Processing**: Use async/await for non-blocking operations
2. **Connection Pooling**: Reuse database and API connections
3. **Caching**: Cache frequently accessed data
4. **Batch Operations**: Process data in batches when possible
5. **Resource Monitoring**: Monitor system resources and scale accordingly

### Error Handling and Resilience

1. **Retry Logic**: Implement exponential backoff for failed operations
2. **Circuit Breakers**: Prevent cascading failures
3. **Dead Letter Queues**: Handle messages that fail repeatedly
4. **Graceful Degradation**: Continue operation when non-critical integrations fail
5. **Comprehensive Logging**: Log all integration activities for debugging

## Troubleshooting Common Integration Issues

### Connection Problems

```bash
# Test API connectivity
curl -H "Authorization: Bearer $API_KEY" $API_ENDPOINT

# Test database connectivity
python -c "import sqlite3; sqlite3.connect('analysis.db'); print('Connected')"

# Check network connectivity
ping $EXTERNAL_SERVICE_HOST
```

### Authentication Issues

```bash
# Validate API keys
excel-pq-extractor config validate-api-keys

# Test authentication tokens
python -c "
import requests
response = requests.get('https://api.example.com/test', 
                       headers={'Authorization': 'Bearer $TOKEN'})
print(f'Status: {response.status_code}')
"

# Check certificate validity
openssl s_client -connect api.example.com:443
```

### Data Format Issues

```bash
# Validate JSON data
python -m json.tool analysis.json

# Check data schema
excel-pq-extractor validate-schema analysis.json

# Test data transformation
python scripts/test_transformation.py
```

## Next Steps

Now that you've completed the integration tutorial, explore these related topics:

### 🔌 **Advanced Integration**
- [Plugin Development Guide](../developer/extensions.md) - Create custom integration plugins
- [API Reference](../developer/api-reference.rst) - Detailed API documentation
- [Performance Optimization](../developer/performance-optimization.md) - Optimize integration performance

### 🛠️ **Automation & Monitoring**
- [Monitoring Guide](../administrator/monitoring.md) - Monitor integration systems
- [Deployment Guide](../administrator/deployment.md) - Deploy integration solutions
- [Configuration Management](../administrator/configuration.md) - Manage integration configurations

### 📊 **Specialized Integration**
- [Security Scanning Tutorial](security-scanning.md) - Integrate security scanning workflows
- [Batch Processing Tutorial](batch-processing.md) - Integrate batch processing systems
- [Report Customization Tutorial](report-customization.md) - Integrate custom reporting

## Summary

In this tutorial, you learned how to:

✅ **Integrate with REST APIs** and web services  
✅ **Connect to databases** for data storage and retrieval  
✅ **Implement CI/CD pipeline integration** for automated analysis  
✅ **Build custom integration workflows** with event-driven architecture  
✅ **Create monitoring and alerting systems** for integration health  
✅ **Develop plugin architectures** for extensible integrations  

You're now ready to build powerful integration solutions that connect Excel Power Query Extractor with your existing systems and workflows!

## Practice Exercises

Try these exercises to reinforce your learning:

### Exercise 1: Custom API Integration
Create an integration with a service you use (e.g., GitHub, Jira, Slack) that automatically creates issues or notifications based on analysis results.

### Exercise 2: Database Dashboard
Build a dashboard that displays analysis trends and security metrics pulled from your database integration.

### Exercise 3: CI/CD Pipeline
Set up a complete CI/CD pipeline that analyzes Excel files in your repository and blocks merges for high-risk files.

### Exercise 4: Plugin Development
Develop a custom plugin that integrates with a service not covered in this tutorial (e.g., Microsoft Teams, ServiceNow, etc.).

---

**Congratulations!** 🎉 You've successfully completed the Integration Tutorial. You now have the skills to build powerful integration solutions that connect Excel Power Query Extractor with your existing systems and workflows!
# Deployment Guide

This guide provides comprehensive instructions for deploying Excel Power Query Extractor in various environments, including single-server deployments, containerized deployments, and cloud deployments. It covers deployment architectures, scaling considerations, and best practices.

## Table of Contents

1. [Deployment Architectures](#deployment-architectures)
2. [Single-Server Deployment](#single-server-deployment)
3. [Containerized Deployment](#containerized-deployment)
4. [Cloud Deployment](#cloud-deployment)
5. [Kubernetes Deployment](#kubernetes-deployment)
6. [High Availability](#high-availability)
7. [Scaling Considerations](#scaling-considerations)
8. [Load Balancing](#load-balancing)
9. [Monitoring and Logging](#monitoring-and-logging)
10. [Backup and Disaster Recovery](#backup-and-disaster-recovery)

## Deployment Architectures

### Single-Server Deployment

Best for small to medium workloads:

```
[Client] → [Excel Power Query Extractor API] → [File Storage]
```

### Multi-Server Deployment

Best for high-availability and scalability:

```
[Load Balancer] → [API Server 1]
                → [API Server 2]
                → [API Server N]
                → [File Storage]
                → [Database] (optional)
```

### Microservices Architecture

Best for large-scale enterprise deployments:

```
[API Gateway] → [Authentication Service]
              → [File Processing Service]
              → [Security Scanning Service]
              → [Reporting Service]
              → [Shared Storage]
```

## Single-Server Deployment

### Prerequisites

- Ubuntu 20.04+ or CentOS 8+
- Python 3.9+
- 8GB+ RAM
- 50GB+ disk space
- Non-root user with sudo privileges

### Installation Steps

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3 python3-pip python3-venv -y

# Create application user
sudo useradd -r -s /bin/false excel-pq
sudo mkdir -p /opt/excel-pq-extractor
sudo chown excel-pq:excel-pq /opt/excel-pq-extractor

# Switch to application user
sudo -u excel-pq -s

# Install Excel Power Query Extractor
cd /opt/excel-pq-extractor
python3 -m venv venv
source venv/bin/activate
pip install excel-pq-extractor[api]

# Create configuration directory
mkdir -p config
```

### Configuration

Create production configuration:

```yaml
# config/production.yaml
application:
  environment: "production"

processing:
  max_file_size_mb: 100
  max_memory_mb: 4096
  timeout_seconds: 3600
  concurrent_files: 10

security:
  scan_enabled: true
  enable_audit_logging: true

api:
  host: "0.0.0.0"
  port: 8000
  workers: 4

logging:
  level: "INFO"
  file_path: "/var/log/excel-pq-extractor/app.log"
```

### Service Configuration

Create systemd service:

```bash
# Create service file
sudo tee /etc/systemd/system/excel-pq-extractor.service > /dev/null << EOF
[Unit]
Description=Excel Power Query Extractor API
After=network.target

[Service]
Type=simple
User=excel-pq
WorkingDirectory=/opt/excel-pq-extractor
ExecStart=/opt/excel-pq-extractor/venv/bin/excel-pq-extractor --interface api --config /opt/excel-pq-extractor/config/production.yaml
Restart=always
RestartSec=10
Environment=EXCEL_PQ_ENV=production

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable excel-pq-extractor
sudo systemctl start excel-pq-extractor

# Check service status
sudo systemctl status excel-pq-extractor
```

### Security Hardening

```bash
# Configure firewall
sudo ufw allow 8000/tcp
sudo ufw enable

# Set appropriate permissions
sudo chown -R excel-pq:excel-pq /opt/excel-pq-extractor
sudo chmod -R 750 /opt/excel-pq-extractor

# Secure configuration files
sudo chmod 600 /opt/excel-pq-extractor/config/*.yaml
```

## Containerized Deployment

### Docker Deployment

Create Dockerfile:

```dockerfile
# Dockerfile
FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Create application user
RUN useradd -m -u 1000 excel-pq

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Switch to non-root user
USER excel-pq

# Expose port
EXPOSE 8000

# Run application
CMD ["excel-pq-extractor", "--interface", "api"]
```

### Docker Compose Deployment

Create docker-compose.yml:

```yaml
version: '3.8'

services:
  excel-pq-extractor:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./config:/app/config
      - ./data:/app/data
      - ./logs:/app/logs
    environment:
      - EXCEL_PQ_ENV=production
    restart: unless-stopped
    networks:
      - excel-pq-network

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - excel-pq-extractor
    restart: unless-stopped
    networks:
      - excel-pq-network

networks:
  excel-pq-network:
    driver: bridge
```

### Kubernetes Deployment

Create deployment manifest:

```yaml
# excel-pq-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: excel-pq-extractor
  labels:
    app: excel-pq-extractor
spec:
  replicas: 3
  selector:
    matchLabels:
      app: excel-pq-extractor
  template:
    metadata:
      labels:
        app: excel-pq-extractor
    spec:
      containers:
      - name: excel-pq-extractor
        image: excel-pq-extractor:latest
        ports:
        - containerPort: 8000
        env:
        - name: EXCEL_PQ_ENV
          value: "production"
        volumeMounts:
        - name: config-volume
          mountPath: /app/config
        - name: data-volume
          mountPath: /app/data
        resources:
          requests:
            memory: "2Gi"
            cpu: "1"
          limits:
            memory: "4Gi"
            cpu: "2"
      volumes:
      - name: config-volume
        configMap:
          name: excel-pq-config
      - name: data-volume
        persistentVolumeClaim:
          claimName: excel-pq-data-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: excel-pq-extractor-service
spec:
  selector:
    app: excel-pq-extractor
  ports:
    - protocol: TCP
      port: 8000
      targetPort: 8000
  type: ClusterIP
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: excel-pq-extractor-ingress
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  rules:
  - host: excel-pq.company.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: excel-pq-extractor-service
            port:
              number: 8000
```

## Cloud Deployment

### AWS Deployment

#### EC2 Deployment

```bash
# Launch EC2 instance
aws ec2 run-instances \
  --image-id ami-0abcdef1234567890 \
  --instance-type t3.large \
  --key-name my-key-pair \
  --security-group-ids sg-12345678 \
  --subnet-id subnet-12345678 \
  --user-data file://userdata.sh
```

User data script (userdata.sh):

```bash
#!/bin/bash
yum update -y
yum install -y python3 python3-pip
pip3 install excel-pq-extractor[api]

# Create service user
useradd -r -s /bin/false excel-pq
mkdir -p /opt/excel-pq-extractor
chown excel-pq:excel-pq /opt/excel-pq-extractor

# Switch to service user and install
sudo -u excel-pq bash << 'EOF'
cd /opt/excel-pq-extractor
python3 -m venv venv
source venv/bin/activate
pip install excel-pq-extractor[api]
EOF

# Create systemd service
cat > /etc/systemd/system/excel-pq-extractor.service << 'EOF'
[Unit]
Description=Excel Power Query Extractor API
After=network.target

[Service]
Type=simple
User=excel-pq
WorkingDirectory=/opt/excel-pq-extractor
ExecStart=/opt/excel-pq-extractor/venv/bin/excel-pq-extractor --interface api
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable excel-pq-extractor
systemctl start excel-pq-extractor
```

#### ECS Deployment

Create task definition:

```json
{
  "family": "excel-pq-extractor",
  "containerDefinitions": [
    {
      "name": "excel-pq-extractor",
      "image": "excel-pq-extractor:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "hostPort": 8000,
          "protocol": "tcp"
        }
      ],
      "memory": 2048,
      "cpu": 1024,
      "environment": [
        {
          "name": "EXCEL_PQ_ENV",
          "value": "production"
        }
      ],
      "mountPoints": [
        {
          "sourceVolume": "config",
          "containerPath": "/app/config"
        },
        {
          "sourceVolume": "data",
          "containerPath": "/app/data"
        }
      ]
    }
  ],
  "volumes": [
    {
      "name": "config",
      "host": {
        "sourcePath": "/ecs/excel-pq-extractor/config"
      }
    },
    {
      "name": "data",
      "host": {
        "sourcePath": "/ecs/excel-pq-extractor/data"
      }
    }
  ]
}
```

### Azure Deployment

#### Azure VM Deployment

```bash
# Create resource group
az group create --name excel-pq-rg --location eastus

# Create virtual machine
az vm create \
  --resource-group excel-pq-rg \
  --name excel-pq-vm \
  --image UbuntuLTS \
  --admin-username azureuser \
  --generate-ssh-keys \
  --custom-data userdata.sh
```

#### Azure Container Instances

```bash
# Deploy to Azure Container Instances
az container create \
  --resource-group excel-pq-rg \
  --name excel-pq-extractor \
  --image excel-pq-extractor:latest \
  --dns-name-label excel-pq-extractor \
  --ports 8000 \
  --environment-variables EXCEL_PQ_ENV=production
```

### Google Cloud Deployment

#### Compute Engine Deployment

```bash
# Create Compute Engine instance
gcloud compute instances create excel-pq-extractor \
  --zone=us-central1-a \
  --machine-type=e2-standard-4 \
  --image-family=ubuntu-2004-lts \
  --image-project=ubuntu-os-cloud \
  --metadata-from-file startup-script=userdata.sh
```

#### Google Kubernetes Engine

```bash
# Create GKE cluster
gcloud container clusters create excel-pq-cluster \
  --zone=us-central1-a \
  --num-nodes=3

# Deploy application
kubectl apply -f excel-pq-deployment.yaml
```

## Kubernetes Deployment

### Helm Chart

Create Helm chart structure:

```
excel-pq-extractor/
├── Chart.yaml
├── values.yaml
├── templates/
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── ingress.yaml
│   ├── configmap.yaml
│   └── pvc.yaml
└── charts/
```

Chart.yaml:

```yaml
apiVersion: v2
name: excel-pq-extractor
description: Excel Power Query Extractor Helm chart
version: 1.0.0
appVersion: "1.0.0"
```

values.yaml:

```yaml
# Default values for excel-pq-extractor
replicaCount: 3

image:
  repository: excel-pq-extractor
  tag: latest
  pullPolicy: IfNotPresent

service:
  type: ClusterIP
  port: 8000

ingress:
  enabled: true
  hosts:
    - host: excel-pq.company.com
      paths: ["/"]

resources:
  limits:
    cpu: 2
    memory: 4Gi
  requests:
    cpu: 1
    memory: 2Gi

persistence:
  enabled: true
  size: 100Gi
  accessModes:
    - ReadWriteOnce

config:
  environment: production
  processing:
    max_file_size_mb: 100
    timeout_seconds: 3600
```

## High Availability

### Load Balancer Configuration

```yaml
# nginx load balancer configuration
upstream excel_pq_backend {
    server excel-pq-1:8000;
    server excel-pq-2:8000;
    server excel-pq-3:8000;
}

server {
    listen 80;
    server_name excel-pq.company.com;
    
    location / {
        proxy_pass http://excel_pq_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### Database Replication

For deployments with external databases:

```bash
# PostgreSQL replication setup
# Master server configuration
postgresql.conf:
  wal_level = replica
  max_wal_senders = 3
  wal_keep_segments = 64

# Slave server configuration
recovery.conf:
  standby_mode = on
  primary_conninfo = 'host=master-db port=5432 user=replicator password=password'
```

## Scaling Considerations

### Horizontal Scaling

Scale API servers based on workload:

```bash
# Scale Kubernetes deployment
kubectl scale deployment excel-pq-extractor --replicas=5

# Scale Docker Compose services
docker-compose up --scale excel-pq-extractor=5
```

### Vertical Scaling

Increase resources for existing instances:

```bash
# Update Kubernetes resources
kubectl patch deployment excel-pq-extractor -p \
  '{"spec":{"template":{"spec":{"containers":[{"name":"excel-pq-extractor","resources":{"requests":{"memory":"4Gi","cpu":"2"},"limits":{"memory":"8Gi","cpu":"4"}}}]}}}}'

# Update EC2 instance type
aws ec2 modify-instance-attribute \
  --instance-id i-1234567890abcdef0 \
  --instance-type t3.xlarge
```

### Auto-Scaling

Configure auto-scaling policies:

```yaml
# Kubernetes Horizontal Pod Autoscaler
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: excel-pq-extractor-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: excel-pq-extractor
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

## Load Balancing

### Nginx Load Balancer

```nginx
# /etc/nginx/sites-available/excel-pq-extractor
upstream backend {
    least_conn;
    server 10.0.1.10:8000 weight=3;
    server 10.0.1.11:8000 weight=3;
    server 10.0.1.12:8000 weight=3;
    server 10.0.1.20:8000 backup;
}

server {
    listen 80;
    server_name excel-pq.company.com;
    
    location / {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 30s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
    }
    
    # Health check endpoint
    location /health {
        proxy_pass http://backend;
        access_log off;
    }
}
```

### HAProxy Load Balancer

```text
# /etc/haproxy/haproxy.cfg
frontend excel_pq_frontend
    bind *:80
    mode http
    default_backend excel_pq_backend
    
    # Health check
    monitor-uri /health

backend excel_pq_backend
    mode http
    balance leastconn
    option httpchk GET /health
    http-check expect status 200
    
    server excel-pq-1 10.0.1.10:8000 check
    server excel-pq-2 10.0.1.11:8000 check
    server excel-pq-3 10.0.1.12:8000 check
    server excel-pq-backup 10.0.1.20:8000 check backup
```

## Monitoring and Logging

### Prometheus Metrics

Enable Prometheus metrics:

```python
from prometheus_client import Counter, Histogram, start_http_server

# Define metrics
processing_requests = Counter('excel_pq_processing_requests_total', 'Total processing requests')
processing_duration = Histogram('excel_pq_processing_duration_seconds', 'Processing duration')

# Instrument code
@processing_duration.time()
def process_file(file_path):
    processing_requests.inc()
    # Processing logic here
    pass
```

### Grafana Dashboard

Create Grafana dashboard JSON:

```json
{
  "dashboard": {
    "title": "Excel Power Query Extractor",
    "panels": [
      {
        "title": "Processing Requests",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(excel_pq_processing_requests_total[5m])",
            "legendFormat": "Requests per second"
          }
        ]
      },
      {
        "title": "Processing Duration",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(excel_pq_processing_duration_seconds_bucket[5m]))",
            "legendFormat": "95th percentile"
          }
        ]
      }
    ]
  }
}
```

### Centralized Logging

Configure centralized logging with ELK stack:

```yaml
# Filebeat configuration
filebeat.inputs:
- type: log
  enabled: true
  paths:
    - /var/log/excel-pq-extractor/*.log
  fields:
    service: excel-pq-extractor
  fields_under_root: true

output.elasticsearch:
  hosts: ["elasticsearch:9200"]
```

## Backup and Disaster Recovery

### Automated Backups

Create backup script:

```bash
#!/bin/bash
# backup.sh

# Configuration
BACKUP_DIR="/backup"
DATE=$(date +%Y%m%d_%H%M%S)
SERVICE_NAME="excel-pq-extractor"

# Create backup directory
mkdir -p $BACKUP_DIR/$DATE

# Backup configuration
cp -r /opt/$SERVICE_NAME/config $BACKUP_DIR/$DATE/config

# Backup logs
tar -czf $BACKUP_DIR/$DATE/logs.tar.gz /var/log/$SERVICE_NAME

# Backup data if using local storage
if [ -d "/opt/$SERVICE_NAME/data" ]; then
    tar -czf $BACKUP_DIR/$DATE/data.tar.gz /opt/$SERVICE_NAME/data
fi

# Upload to cloud storage (example with AWS S3)
aws s3 cp $BACKUP_DIR/$DATE s3://company-backups/excel-pq-extractor/$DATE --recursive

# Clean up old backups
find $BACKUP_DIR -type d -mtime +30 -exec rm -rf {} \;
```

### Disaster Recovery Plan

Create disaster recovery procedures:

```bash
#!/bin/bash
# disaster-recovery.sh

# Restore from backup
restore_backup() {
    local backup_date=$1
    local backup_location=${2:-/backup}
    
    echo "Restoring from backup: $backup_date"
    
    # Stop service
    systemctl stop excel-pq-extractor
    
    # Restore configuration
    cp -r $backup_location/$backup_date/config /opt/excel-pq-extractor/
    
    # Restore data if needed
    if [ -f "$backup_location/$backup_date/data.tar.gz" ]; then
        tar -xzf $backup_location/$backup_date/data.tar.gz -C /
    fi
    
    # Start service
    systemctl start excel-pq-extractor
    
    echo "Restore completed"
}

# Validate deployment
validate_deployment() {
    # Check service status
    systemctl status excel-pq-extractor
    
    # Check API health
    curl -f http://localhost:8000/health || echo "Health check failed"
    
    # Run basic test
    excel-pq-extractor --version
}
```

### Business Continuity

Implement business continuity measures:

```yaml
# High availability configuration
api:
  # Enable multiple workers
  workers: 4
  
  # Graceful shutdown
  graceful_shutdown_timeout: 30
  
  # Health check configuration
  health_check:
    enabled: true
    endpoint: "/health"
    timeout: 5

# Backup configuration
backup:
  enabled: true
  schedule: "0 2 * * *"  # Daily at 2 AM
  retention_days: 30
  storage_locations:
    - type: "local"
      path: "/backup"
    - type: "s3"
      bucket: "company-backups"
      region: "us-east-1"
```

## Conclusion

This deployment guide provides comprehensive instructions for deploying Excel Power Query Extractor in various environments. By following these guidelines, you can ensure a robust, scalable, and secure deployment that meets your organization's requirements.

For security considerations, see the [Security Guide](security.md). For configuration details, see the [Configuration Guide](configuration.md).
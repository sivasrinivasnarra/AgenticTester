# Deployment Guide

This guide covers different deployment options for the Telecom Test Case Generator.

## 🐳 Docker Deployment

### Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p data/vector_db data/3gpp_docs logs temp

# Expose port
EXPOSE 8000

# Run the application
CMD ["python", "-m", "src.main"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
      - VECTOR_DB_PATH=/app/data/vector_db
      - GPP_DOCS_PATH=/app/data/3gpp_docs
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - app
    restart: unless-stopped
```

### Build and Run

```bash
# Build the image
docker build -t telecom-test-generator .

# Run with Docker Compose
docker-compose up -d

# Or run directly
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=your_key \
  -e GOOGLE_API_KEY=your_key \
  telecom-test-generator
```

## ☁️ Cloud Deployment

### AWS Deployment

#### Using AWS App Runner

1. **Create apprunner.yaml:**
```yaml
version: 1.0
runtime: python3
build:
  commands:
    build:
      - pip install -r requirements.txt
run:
  runtime-version: 3.9.16
  command: python -m src.main
  network:
    port: 8000
  env:
    - name: OPENAI_API_KEY
      value: your_openai_key
    - name: GOOGLE_API_KEY
      value: your_google_key
```

2. **Deploy:**
```bash
aws apprunner create-service \
  --service-name telecom-test-generator \
  --source-configuration file://apprunner.yaml
```

#### Using AWS ECS with Fargate

1. **Create task definition:**
```json
{
  "family": "telecom-test-generator",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "app",
      "image": "your-account.dkr.ecr.region.amazonaws.com/telecom-test-generator:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "OPENAI_API_KEY",
          "value": "your_key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/telecom-test-generator",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### Google Cloud Platform

#### Using Cloud Run

1. **Deploy:**
```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT-ID/telecom-test-generator

# Deploy to Cloud Run
gcloud run deploy telecom-test-generator \
  --image gcr.io/PROJECT-ID/telecom-test-generator \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars OPENAI_API_KEY=your_key
```

### Azure Deployment

#### Using Azure Container Instances

```bash
# Create resource group
az group create --name telecom-test-rg --location eastus

# Deploy container
az container create \
  --resource-group telecom-test-rg \
  --name telecom-test-generator \
  --image your-registry/telecom-test-generator:latest \
  --dns-name-label telecom-test-generator \
  --ports 8000 \
  --environment-variables OPENAI_API_KEY=your_key
```

## 🖥️ On-Premises Deployment

### System Requirements

- **CPU**: 4+ cores recommended
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 50GB+ for vector database and documents
- **OS**: Linux (Ubuntu 20.04+), macOS, or Windows with WSL2

### Installation Steps

1. **Install Python 3.8+:**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3.9 python3.9-pip python3.9-venv

# CentOS/RHEL
sudo yum install python39 python39-pip
```

2. **Clone and setup:**
```bash
git clone <repository-url>
cd Agentic_Tester
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. **Configure environment:**
```bash
cp env.example .env
# Edit .env with your configuration
```

4. **Initialize data:**
```bash
python scripts/ingest_3gpp_docs.py --release 17 --max-docs 10
```

5. **Run application:**
```bash
python -m src.main
```

### Production Configuration

#### Using Gunicorn

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker src.main:app --bind 0.0.0.0:8000
```

#### Using systemd service

Create `/etc/systemd/system/telecom-test-generator.service`:

```ini
[Unit]
Description=Telecom Test Case Generator
After=network.target

[Service]
Type=exec
User=www-data
Group=www-data
WorkingDirectory=/opt/telecom-test-generator
Environment=PATH=/opt/telecom-test-generator/venv/bin
ExecStart=/opt/telecom-test-generator/venv/bin/gunicorn -w 4 -k uvicorn.workers.UvicornWorker src.main:app --bind 127.0.0.1:8000
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable telecom-test-generator
sudo systemctl start telecom-test-generator
```

#### Nginx Configuration

Create `/etc/nginx/sites-available/telecom-test-generator`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /opt/telecom-test-generator/static/;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/telecom-test-generator /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## 🔒 Security Considerations

### Environment Variables

- Store API keys in environment variables, not in code
- Use secrets management services (AWS Secrets Manager, Azure Key Vault)
- Rotate API keys regularly

### Network Security

- Use HTTPS in production
- Configure firewall rules
- Use VPN for internal deployments
- Implement rate limiting

### Data Security

- Encrypt data at rest
- Use secure file upload validation
- Implement input sanitization
- Regular security updates

## 📊 Monitoring and Logging

### Application Monitoring

```python
# Add to main.py
import logging
from prometheus_client import Counter, Histogram, generate_latest

# Metrics
REQUEST_COUNT = Counter('requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('request_duration_seconds', 'Request duration')

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    REQUEST_DURATION.observe(time.time() - start_time)
    REQUEST_COUNT.labels(method=request.method, endpoint=request.url.path).inc()
    return response

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

### Logging Configuration

```python
# Add to config.py
import logging.config

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        },
    },
    "handlers": {
        "default": {
            "formatter": "default",
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
        },
        "file": {
            "formatter": "default",
            "class": "logging.handlers.RotatingFileHandler",
            "filename": "logs/app.log",
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
        },
    },
    "root": {
        "level": "INFO",
        "handlers": ["default", "file"],
    },
}

logging.config.dictConfig(LOGGING_CONFIG)
```

## 🔄 Backup and Recovery

### Data Backup

```bash
#!/bin/bash
# backup.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backup/telecom-test-generator"

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup vector database
tar -czf $BACKUP_DIR/vector_db_$DATE.tar.gz data/vector_db/

# Backup 3GPP documents
tar -czf $BACKUP_DIR/3gpp_docs_$DATE.tar.gz data/3gpp_docs/

# Backup logs
tar -czf $BACKUP_DIR/logs_$DATE.tar.gz logs/

# Cleanup old backups (keep 30 days)
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete
```

### Recovery

```bash
#!/bin/bash
# restore.sh

BACKUP_FILE=$1
BACKUP_DIR="/backup/telecom-test-generator"

if [ -z "$BACKUP_FILE" ]; then
    echo "Usage: $0 <backup_file>"
    exit 1
fi

# Stop application
systemctl stop telecom-test-generator

# Restore data
tar -xzf $BACKUP_DIR/$BACKUP_FILE -C /

# Restart application
systemctl start telecom-test-generator
```

## 🚀 Performance Optimization

### Vector Database Optimization

- Use GPU acceleration for embeddings (if available)
- Implement caching for frequent queries
- Optimize chunk sizes for your use case
- Use batch processing for large document sets

### Application Optimization

- Use connection pooling for database connections
- Implement response caching
- Use async processing for long-running tasks
- Optimize memory usage for large documents

### Scaling Considerations

- Use load balancers for multiple instances
- Implement horizontal scaling with shared storage
- Use message queues for background processing
- Consider microservices architecture for large deployments

## 📋 Maintenance

### Regular Tasks

- Update dependencies monthly
- Monitor disk space and performance
- Review and rotate logs
- Update 3GPP documents quarterly
- Backup data weekly

### Health Checks

```bash
#!/bin/bash
# health_check.sh

# Check if application is running
curl -f http://localhost:8000/health || exit 1

# Check disk space
df -h | awk '$5 > 80 {print "Disk space warning: " $0}'

# Check memory usage
free -m | awk 'NR==2{printf "Memory usage: %.2f%%\n", $3*100/$2}'

echo "Health check passed"
```

This deployment guide provides comprehensive instructions for deploying the Telecom Test Case Generator in various environments. Choose the deployment method that best fits your infrastructure and requirements.

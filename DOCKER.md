# Docker Setup Guide

## Prerequisites
- Docker installed (version 20.10+)
- Docker Compose installed (version 2.0+)
- At least 4GB RAM available
- ~5GB disk space for models

## Quick Start

### 1. Start All Services
```bash
docker-compose up -d
```

This starts three services:
- **backend**: FastAPI server on port 8000
- **frontend**: Streamlit UI on port 8501
- **ollama**: LLM server on port 11434

### 2. Check Service Status
```bash
docker-compose ps
```

Expected output:
```
NAME                          STATUS    PORTS
pdf-summarizer-backend        Up        0.0.0.0:8000->8000/tcp
pdf-summarizer-frontend       Up        0.0.0.0:8501->8501/tcp
pdf-summarizer-ollama         Up        0.0.0.0:11434->11434/tcp
```

### 3. Pull LLM Model
```bash
# For qwen2.5:7b (recommended)
docker exec -it pdf-summarizer-ollama ollama pull qwen2.5:7b

# OR for llama3:8b
docker exec -it pdf-summarizer-ollama ollama pull llama3:8b
```

This downloads the model (~4.5GB) and may take several minutes.

### 4. Verify Model Installation
```bash
docker exec -it pdf-summarizer-ollama ollama list
```

### 5. Access the Application
- **Frontend UI**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Ollama API**: http://localhost:11434

## Service Management

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f ollama
```

### Restart Services
```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart backend
```

### Stop Services
```bash
# Stop without removing containers
docker-compose stop

# Stop and remove containers
docker-compose down

# Stop and remove volumes (WARNING: deletes all data)
docker-compose down -v
```

### Rebuild Images
```bash
# Rebuild all services
docker-compose build

# Rebuild specific service
docker-compose build backend

# Rebuild and restart
docker-compose up -d --build
```

## Development with Docker

### Live Code Reloading
The docker-compose.yml is configured for development with live reloading:
- Backend changes are auto-reloaded (uvicorn --reload)
- Frontend changes are auto-reloaded (Streamlit watch)
- Code directories are mounted as volumes

### Access Container Shell
```bash
# Backend container
docker exec -it pdf-summarizer-backend bash

# Ollama container
docker exec -it pdf-summarizer-ollama bash
```

### Run Commands in Container
```bash
# Run tests
docker exec -it pdf-summarizer-backend pytest tests/

# Check health
docker exec -it pdf-summarizer-backend curl http://localhost:8000/health
```

## Data Persistence

### Volumes
Docker uses named volumes for persistence:
- **ollama-data**: Stores Ollama models (~4-8GB)
- **./data**: Bind mount for uploaded PDFs and ChromaDB

### Backup Data
```bash
# Backup uploaded PDFs and vector database
tar -czf backup-$(date +%Y%m%d).tar.gz data/

# Backup Ollama models
docker run --rm -v pdf-summarizer_ollama-data:/data -v $(pwd):/backup \
  alpine tar -czf /backup/ollama-backup.tar.gz /data
```

### Restore Data
```bash
# Restore PDFs and vector database
tar -xzf backup-20240101.tar.gz

# Restore Ollama models
docker run --rm -v pdf-summarizer_ollama-data:/data -v $(pwd):/backup \
  alpine tar -xzf /backup/ollama-backup.tar.gz -C /
```

## Troubleshooting

### Service Won't Start
```bash
# Check logs for errors
docker-compose logs backend

# Check if ports are in use
lsof -i :8000  # Backend
lsof -i :8501  # Frontend
lsof -i :11434 # Ollama

# Try different ports in docker-compose.yml
```

### Out of Memory
```bash
# Check container memory usage
docker stats

# Increase Docker memory limit (Docker Desktop)
# Settings > Resources > Memory > Set to at least 4GB
```

### Model Download Fails
```bash
# Retry download
docker exec -it pdf-summarizer-ollama ollama pull qwen2.5:7b

# Check Ollama logs
docker logs pdf-summarizer-ollama

# Verify internet connectivity
docker exec -it pdf-summarizer-ollama ping -c 3 ollama.ai
```

### Backend Can't Connect to Ollama
```bash
# Check if Ollama is running
docker exec -it pdf-summarizer-ollama ollama list

# Check network connectivity
docker exec -it pdf-summarizer-backend curl http://ollama:11434/api/tags

# Restart services
docker-compose restart
```

### Frontend Can't Connect to Backend
```bash
# Check backend health
curl http://localhost:8000/health

# Check logs
docker-compose logs backend

# Verify network
docker network inspect pdf-summarizer_pdf-summarizer-network
```

### ChromaDB Issues
```bash
# Stop services
docker-compose down

# Clear ChromaDB data
rm -rf data/chroma_db

# Restart
docker-compose up -d
```

## Production Deployment

### Environment Variables
Create a `.env` file:
```env
OLLAMA_MODEL=qwen2.5:7b
API_URL=http://backend:8000
CHROMA_DB_DIR=/app/data/chroma_db
```

### Security Considerations
1. **Reverse Proxy**: Use nginx/traefik for HTTPS
2. **Authentication**: Add auth middleware to FastAPI
3. **Resource Limits**: Set memory/CPU limits in docker-compose.yml
4. **Network**: Use custom networks with restricted access

### Resource Limits
Add to docker-compose.yml:
```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

### HTTPS Setup (with nginx)
1. Add nginx service to docker-compose.yml
2. Configure SSL certificates
3. Set up reverse proxy to backend/frontend
4. Update API_URL to use https://

## Useful Commands

```bash
# Clean up everything
docker-compose down -v
docker system prune -a

# Check disk usage
docker system df

# View container resource usage
docker stats

# Export logs
docker-compose logs > logs.txt

# Update images
docker-compose pull

# Scale services (if needed)
docker-compose up -d --scale backend=2
```

## Performance Optimization

### GPU Support
To use GPU with Ollama:
```yaml
ollama:
  image: ollama/ollama:latest
  deploy:
    resources:
      reservations:
        devices:
          - driver: nvidia
            count: 1
            capabilities: [gpu]
```

### SSD Storage
For better performance:
- Store data/ on SSD
- Use SSD for Docker storage
- Consider tmpfs for temporary data

### Network Performance
Use host network mode for better performance:
```yaml
services:
  backend:
    network_mode: host
```

## Monitoring

### Health Checks
```bash
# Check all services
curl http://localhost:8000/health
curl http://localhost:8501/healthz
curl http://localhost:11434/api/tags
```

### Metrics
Add Prometheus/Grafana for monitoring:
```yaml
services:
  prometheus:
    image: prom/prometheus
    # ... configuration
  
  grafana:
    image: grafana/grafana
    # ... configuration
```

## FAQ

**Q: How much disk space do I need?**
A: ~5GB for models, ~1GB for application, plus space for your PDFs.

**Q: Can I use a different LLM?**
A: Yes, edit backend/main.py to change the model name.

**Q: How do I update the application?**
A: `git pull`, then `docker-compose up -d --build`.

**Q: Can I run this on a server without GPU?**
A: Yes, but inference will be slower (CPU-only).

**Q: How do I change the port?**
A: Edit the ports section in docker-compose.yml.

**Q: Can I use this in production?**
A: Yes, but add proper authentication and HTTPS.

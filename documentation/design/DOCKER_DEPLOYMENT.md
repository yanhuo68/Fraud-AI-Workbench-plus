# Docker Deployment Guide

This guide explains how to deploy the Fraud Lab application using Docker.

## Prerequisites

- Docker installed (version 20.10 or higher)
- Docker Compose installed (version 2.0 or higher)
- OpenAI API key (or other LLM provider keys)

## Quick Start

### 1. Set up environment variables

Create a `.env` file in the project root:

```bash
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional - Other LLM providers
DEEPSEEK_API_KEY=your_deepseek_key
OLLAMA_BASE_URL=http://host.docker.internal:11434
LMSTUDIO_BASE_URL=http://host.docker.internal:1234

# Optional - Custom paths
DOCS_DIR=docs
KB_OUTPUT_DIR=data/kb
UPLOAD_DIR=data/uploads
DB_PATH=data/fraud.db
```

### 2. Build and run with Docker Compose

```bash
# Build and start the application
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the application
docker-compose down
```

The application will be available at: **http://localhost:8501**

### 3. Alternative: Build and run with Docker directly

```bash
# Build the image
docker build -t fraud-lab .

# Run the container
docker run -d \
  -p 8501:8501 \
  -e OPENAI_API_KEY=your_key_here \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/docs:/app/docs \
  --name fraud-lab-app \
  fraud-lab

# View logs
docker logs -f fraud-lab-app

# Stop the container
docker stop fraud-lab-app
docker rm fraud-lab-app
```

## Data Persistence

The following directories are mounted as volumes to persist data:

- `./data` - Database, uploads, reports, vector store
- `./docs` - Knowledge base documents

## Using Local LLMs

### Ollama

If you're running Ollama on your host machine:

1. Set `OLLAMA_BASE_URL=http://host.docker.internal:11434` in `.env`
2. Ensure Ollama is running on your host
3. The app will auto-detect available Ollama models

### LM Studio

If you're running LM Studio on your host machine:

1. Set `LMSTUDIO_BASE_URL=http://host.docker.internal:1234` in `.env`
2. Ensure LM Studio server is running
3. The app will detect the running model

### Running Ollama in Docker

Uncomment the `ollama` service in `docker-compose.yml` to run Ollama alongside the app:

```bash
docker-compose up -d
```

## Troubleshooting

### Port already in use

If port 8501 is already in use, modify the port mapping in `docker-compose.yml`:

```yaml
ports:
  - "8502:8501"  # Change 8502 to any available port
```

### Permission issues with volumes

On Linux, you may need to adjust permissions:

```bash
sudo chown -R $USER:$USER data/ docs/
```

### Graphviz not working

The Dockerfile includes Graphviz installation. If ERD diagrams don't generate:

1. Check logs: `docker-compose logs`
2. Rebuild the image: `docker-compose build --no-cache`

### API key not working

Ensure your `.env` file is in the project root and contains valid API keys. Restart the container after updating:

```bash
docker-compose restart
```

## Production Deployment

For production deployment, consider:

1. **Use environment-specific .env files**
2. **Enable HTTPS** with a reverse proxy (nginx, Traefik)
3. **Set resource limits** in docker-compose.yml:
   ```yaml
   deploy:
     resources:
       limits:
         cpus: '2'
         memory: 4G
   ```
4. **Use Docker secrets** for sensitive data instead of .env files
5. **Set up monitoring** and logging
6. **Regular backups** of the `data/` directory

## Updating the Application

```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## Health Check

The application includes a health check endpoint. Check container health:

```bash
docker ps
# Look for "healthy" status

# Or check directly
curl http://localhost:8501/_stcore/health
```

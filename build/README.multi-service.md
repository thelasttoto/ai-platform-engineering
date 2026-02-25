# Multi-Service Container Setup

This directory contains the configuration for running all three AI Platform Engineering services in a single Docker container.

## Overview

The `Dockerfile.bullseyes.test` creates a container that runs three services simultaneously:

1. **multi_agents** - Main AI Platform Engineering orchestrator (port 8000)
2. **devops agent** - DevOps A2A agent service (port 8013)
3. **mcp_devops** - MCP DevOps server (port 18004)

## Files

- **Dockerfile.bullseyes.test** - Multi-service Dockerfile
- **bullseyes_entrypoint.sh** - Entrypoint script that starts all three services
- **README.multi-service.md** - This documentation file

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                Docker Container (caipe:test)             │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │  bullseyes_entrypoint.sh                           │ │
│  │  - Starts all services                             │ │
│  │  - Monitors health                                 │ │
│  │  - Handles signals                                 │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌─────────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │multi_agents │  │devops agent  │  │  mcp_devops   │  │
│  │  port 8000  │  │  port 8013   │  │  port 18004   │  │
│  └─────────────┘  └──────────────┘  └───────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Building the Image

From the project root directory:

```bash
docker build -f build/Dockerfile.bullseyes.test -t ai-platform-engineering:bullseyes .
```

This will:
1. Install system dependencies
2. Run `uv sync` for each of the three applications
3. Copy all virtual environments and code
4. Set up the entrypoint script

## Running the Container

### Basic Usage

```bash
docker run -p 8000:8000 -p 8013:8013 -p 18004:18004 ai-platform-engineering:bullseyes
```

### With Volume Mounts

```bash
docker run -p 8000:8000 -p 8013:8013 -p 18004:18004 \
  -v /var/tmp/caipe:/var/tmp/caipe \
  ai-platform-engineering:bullseyes
```

### With Environment Variables

```bash
docker run -p 8000:8000 -p 8013:8013 -p 18004:18004 \
  -e LOG_LEVEL=DEBUG \
  -e MCP_DEVOPS_DB_DIR=/var/tmp/caipe/devops \
  -v /var/tmp/caipe:/var/tmp/caipe \
  ai-platform-engineering:bullseyes
```

### In Background (Detached Mode)

```bash
docker run -d -p 8000:8000 -p 8013:8013 -p 18004:18004 \
  --name caipe-services \
  -v /var/tmp/caipe:/var/tmp/caipe \
  ai-platform-engineering:bullseyes
```

## Accessing Services

Once the container is running, the services are available at:

| Service | URL | Description |
|---------|-----|-------------|
| multi_agents | http://localhost:8000 | Main orchestrator and platform-engineer endpoint |
| devops agent | http://localhost:8013 | DevOps A2A agent service |
| mcp_devops | http://localhost:18004 | MCP DevOps server |

## Viewing Logs

### All Services

```bash
# If running in detached mode
docker logs -f caipe-services
```

### Individual Service Logs

Inside the container, logs are written to:
- `/var/tmp/caipe/logs/multi_agents.log`
- `/var/tmp/caipe/logs/devops_agent.log`
- `/var/tmp/caipe/logs/mcp_devops.log`

Access them with:

```bash
# View logs from running container
docker exec caipe-services tail -f /var/tmp/caipe/logs/multi_agents.log
docker exec caipe-services tail -f /var/tmp/caipe/logs/devops_agent.log
docker exec caipe-services tail -f /var/tmp/caipe/logs/mcp_devops.log

# Or with volume mount
tail -f /var/tmp/caipe/logs/multi_agents.log
```

## Stopping the Container

```bash
# Graceful shutdown (sends SIGTERM)
docker stop caipe-services

# Force kill (sends SIGKILL)
docker kill caipe-services

# Remove container
docker rm caipe-services
```

The entrypoint script handles SIGTERM/SIGINT signals and will gracefully shut down all three services.

## Environment Variables

### Common Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LOG_LEVEL` | INFO | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `PYTHONUNBUFFERED` | 1 | Disable Python output buffering |

### MCP DevOps Specific

| Variable | Default | Description |
|----------|---------|-------------|
| `MCP_MODE` | http | Transport mode (http, sse, stdio) |
| `MCP_HOST` | 0.0.0.0 | Server host address |
| `MCP_PORT` | 18004 | Server port |
| `SERVER_NAME` | DEVOPS | MCP server name |
| `MCP_DEVOPS_DB_DIR` | /var/tmp/caipe/devops | Database directory |

## Volumes

The container can use the following volumes for persistent data:

```bash
-v /var/tmp/caipe:/var/tmp/caipe          # Data and logs
-v /path/to/config:/app/config            # Custom configuration (optional)
```

## Health Checks

The entrypoint script monitors all three services and will:
- Detect if any service crashes
- Print the last 20 lines of logs
- Exit with error code 1

You can add Docker health checks in docker-compose:

```yaml
services:
  caipe-services:
    image: ai-platform-engineering:bullseyes
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

## Docker Compose Example

Create `docker-compose.multi-service.yaml`:

```yaml
version: '3.8'

services:
  caipe-all:
    build:
      context: .
      dockerfile: build/Dockerfile.bullseyes.test
    image: ai-platform-engineering:bullseyes
    container_name: caipe-all-services
    ports:
      - "8000:8000"   # multi_agents
      - "8013:8013"   # devops agent
      - "18004:18004" # mcp_devops
    environment:
      - LOG_LEVEL=INFO
      - MCP_MODE=http
      - MCP_HOST=0.0.0.0
      - MCP_DEVOPS_DB_DIR=/var/tmp/caipe/devops
    volumes:
      - /var/tmp/caipe:/var/tmp/caipe
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health", "http://localhost:8013/health", "http://localhost:18004/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

Run with:

```bash
docker compose -f build/docker-compose.multi-service.yaml up -d
docker compose -f build/docker-compose.multi-service.yaml logs -f
docker compose -f build/docker-compose.multi-service.yaml down
```

## Troubleshooting

### Service Won't Start

1. Check logs: `docker logs caipe-services`
2. Check individual service logs in `/var/tmp/caipe/logs/`
3. Verify ports are not in use: `lsof -i :8000 -i :8013 -i :18004`

### Port Conflicts

If ports are already in use, map to different host ports:

```bash
docker run -p 8001:8000 -p 8014:8013 -p 18005:18004 ai-platform-engineering:bullseyes
```

### Memory Issues

If services crash due to memory, increase Docker's memory limit:

```bash
docker run --memory=4g -p 8000:8000 -p 8013:8013 -p 18004:18004 ai-platform-engineering:bullseyes
```

### Debugging Inside Container

```bash
# Start a shell in running container
docker exec -it caipe-services /bin/bash

# Check processes
docker exec caipe-services ps aux

# Check logs
docker exec caipe-services cat /var/tmp/caipe/logs/multi_agents.log
```

### Rebuilding After Changes

```bash
# Clean rebuild
docker build --no-cache -f build/Dockerfile.bullseyes.test -t ai-platform-engineering:bullseyes .

# Remove old containers
docker rm -f caipe-services

# Start fresh
docker run -p 8000:8000 -p 8013:8013 -p 18004:18004 --name caipe-services ai-platform-engineering:bullseyes
```

## Development Notes

### Adding More Services

To add additional services to the container:

1. Update `Dockerfile.bullseyes.test` to sync dependencies
2. Modify `bullseyes_entrypoint.sh` to start the new service
3. Expose the service's port in the Dockerfile
4. Update this README

### Modifying the Entrypoint

The entrypoint script (`bullseyes_entrypoint.sh`) can be customized:
- Add environment variable checks
- Implement service restart logic
- Add health check endpoints
- Integrate with external monitoring

### Production Considerations

For production deployments:
1. Use proper process managers (supervisord, systemd)
2. Implement robust health checks
3. Add logging aggregation (e.g., fluentd)
4. Configure resource limits
5. Set up monitoring and alerting
6. Use secrets management for sensitive data

## Dependencies

Each service has its own virtual environment:
- `/app/.venv` - multi_agents dependencies
- `/app/ai_platform_engineering/agents/devops/.venv` - devops agent dependencies
- `/app/ai_platform_engineering/agents/devops/mcp/.venv` - mcp_devops dependencies

All were installed using `uv sync --locked --no-dev` during the build.

## Performance

Typical resource usage:
- **CPU**: 1-2 cores (shared across services)
- **Memory**: 2-4 GB (varies with load)
- **Disk**: ~500 MB for image + data volumes

## See Also

- [Main Dockerfile](Dockerfile.bullseyes) - Production single-service Dockerfile
- [MCP DevOps Tools](../ai_platform_engineering/agents/devops/mcp/mcp_devops/tools.md) - MCP tool documentation
- [DevOps Agent README](../ai_platform_engineering/agents/devops/README.md) - DevOps agent documentation

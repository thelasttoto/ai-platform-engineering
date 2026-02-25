# Multi-Service Container Setup - Summary

This document summarizes the multi-service container setup created for running all three AI Platform Engineering services in a single Docker container.

## Files Created

All files are located in the `build/` directory:

| File | Size | Description |
|------|------|-------------|
| `Dockerfile.bullseyes` | 2.4K | Multi-service Dockerfile with three `uv sync` stages |
| `bullseyes_entrypoint.sh` | 5.0K | Entrypoint script that starts and monitors all services |
| `docker-compose.multi-service.yaml` | 655B | Docker Compose configuration for easy deployment |
| `test-multi-service.sh` | 5.7K | Test script for building, running, and checking services |
| `README.multi-service.md` | 9.4K | Comprehensive documentation |

## Services and Ports

The container runs three services simultaneously:

| Service | Port | Command |
|---------|------|---------|
| multi_agents | 8000 | `python -m ai_platform_engineering.multi_agents --host 0.0.0.0 --port 8000 platform-engineer` |
| devops agent | 8013 | `/app/ai_platform_engineering/agents/devops/.venv/bin/python -m agent_devops --host 0.0.0.0 --port 8013` |
| mcp_devops | 18004 | `/app/ai_platform_engineering/agents/devops/mcp/.venv/bin/python mcp_devops/server.py` (with MCP_MODE=http) |

## Quick Start

### 1. Build the Image

```bash
docker build -f build/Dockerfile.bullseyes -t ai-platform-engineering:bullseyes .
```

### 2. Run the Container

```bash
docker run -p 8000:8000 -p 8013:8013 -p 18004:18004 \
  -v /var/tmp/caipe:/var/tmp/caipe \
  ai-platform-engineering:bullseyes
```

### 3. Or Use the Test Script

```bash
# Build and test everything
./build/test-multi-service.sh test

# Or step by step
./build/test-multi-service.sh build
./build/test-multi-service.sh run
./build/test-multi-service.sh check
./build/test-multi-service.sh logs
```

### 4. Or Use Docker Compose

```bash
docker-compose -f build/docker-compose.multi-service.yaml up -d
docker-compose -f build/docker-compose.multi-service.yaml logs -f
```

## Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                    Docker Container (caipe:test)                │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │              bullseyes_entrypoint.sh                      │ │
│  │  • Starts all 3 services in background                    │ │
│  │  • Monitors process health (every 5 seconds)              │ │
│  │  • Handles SIGTERM/SIGINT for graceful shutdown           │ │
│  │  • Writes logs to /var/tmp/caipe/logs/                   │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌────────────────┐ │
│  │  multi_agents   │  │  devops agent   │  │  mcp_devops    │ │
│  │                 │  │                 │  │                │ │
│  │  Python 3.13    │  │  Python 3.13    │  │  Python 3.13   │ │
│  │  port 8000      │  │  port 8013      │  │  port 18004    │ │
│  │  /app/.venv     │  │  .venv (local)  │  │  .venv (local) │ │
│  └─────────────────┘  └─────────────────┘  └────────────────┘ │
│                                                                 │
│  Volumes:                                                       │
│  • /var/tmp/caipe:/var/tmp/caipe (data + logs)                │
└────────────────────────────────────────────────────────────────┘
```

## Build Process

The Dockerfile performs the following steps in the builder stage:

### Stage 1: Builder

1. **Install system dependencies**: gcc, git, make, uv
2. **Copy project files**: `COPY . /app/`
3. **Sync root project** (multi_agents):
   ```dockerfile
   WORKDIR /app
   RUN uv sync --locked --no-dev
   ```
4. **Sync devops agent**:
   ```dockerfile
   WORKDIR /app/ai_platform_engineering/agents/devops
   RUN uv sync --locked --no-dev
   ```
5. **Sync mcp_devops**:
   ```dockerfile
   WORKDIR /app/ai_platform_engineering/agents/devops/mcp
   RUN uv sync --locked --no-dev
   ```

### Stage 2: Runtime

1. **Install runtime dependencies**: supervisor, curl, make
2. **Create appuser** (UID 1001)
3. **Copy all code and virtual environments** from builder
4. **Copy and set up entrypoint script**
5. **Expose ports**: 8000, 8013, 18004

## Virtual Environments

Each service has its own isolated virtual environment:

- **multi_agents**: `/app/.venv`
- **devops agent**: `/app/ai_platform_engineering/agents/devops/.venv`
- **mcp_devops**: `/app/ai_platform_engineering/agents/devops/mcp/.venv`

All environments are created by `uv sync --locked --no-dev` during the build.

## Entrypoint Script Features

The `bullseyes_entrypoint.sh` script provides:

- **Service Startup**: Starts all three services in background
- **Health Monitoring**: Checks every 5 seconds if processes are alive
- **Graceful Shutdown**: Handles SIGTERM/SIGINT signals
- **Log Management**: Writes separate logs for each service
- **Error Handling**: Exits with error if any service fails to start or crashes
- **Process Verification**: Uses `kill -0` to check if PIDs are valid

## Logs

Logs are written to `/var/tmp/caipe/logs/`:

- `multi_agents.log` - Main orchestrator logs
- `devops_agent.log` - DevOps agent logs
- `mcp_devops.log` - MCP server logs

Access logs:
```bash
# View from host (with volume mount)
tail -f /var/tmp/caipe/logs/multi_agents.log

# View from container
docker exec caipe-all-services tail -f /var/tmp/caipe/logs/multi_agents.log

# View container stdout/stderr
docker logs -f caipe-all-services
```

## Environment Variables

### Required for MCP DevOps

- `MCP_MODE=http` - Set by entrypoint
- `MCP_HOST=0.0.0.0` - Set by entrypoint
- `MCP_PORT=18004` - Set by entrypoint

### Optional Overrides

- `LOG_LEVEL` - Set logging level (default: INFO)
- `MCP_DEVOPS_DB_DIR` - Database directory (default: /var/tmp/caipe/devops)
- `SERVER_NAME` - MCP server name (default: DEVOPS)

## Testing Commands

Using the test script:

```bash
# Build image
./build/test-multi-service.sh build

# Run container
./build/test-multi-service.sh run

# Check services are responding
./build/test-multi-service.sh check

# View logs
./build/test-multi-service.sh logs

# View individual service logs
./build/test-multi-service.sh service-logs

# Check container status
./build/test-multi-service.sh status

# Stop container
./build/test-multi-service.sh stop

# Remove container
./build/test-multi-service.sh remove

# Run full test (build + run + check)
./build/test-multi-service.sh test
```

## Port Mapping

| Container Port | Host Port | Service |
|----------------|-----------|---------|
| 8000 | 8000 | multi_agents API |
| 8013 | 8013 | devops agent A2A API |
| 18004 | 18004 | mcp_devops HTTP server |

## Resource Requirements

Typical resource usage:

- **CPU**: 2-4 cores recommended
- **Memory**: 3-5 GB recommended (1-2 GB per service)
- **Disk**: ~1 GB for image + data volumes
- **Network**: Ports 8000, 8013, 18004

## Troubleshooting

### Service Won't Start

1. Check logs: `docker logs caipe-all-services`
2. Check service-specific logs: `./build/test-multi-service.sh service-logs`
3. Verify all uv.lock files are present in:
   - Root directory
   - `ai_platform_engineering/agents/devops/`
   - `ai_platform_engineering/agents/devops/mcp/`

### Port Already in Use

```bash
# Check what's using the ports
lsof -i :8000 -i :8013 -i :18004

# Map to different ports
docker run -p 8001:8000 -p 8014:8013 -p 18005:18004 ai-platform-engineering:bullseyes
```

### Service Crashes

The entrypoint will exit with error code 1 and show the last 20 lines of logs:
```bash
docker logs caipe-all-services
```

### Rebuild After Code Changes

```bash
# Clean rebuild
docker build --no-cache -f build/Dockerfile.bullseyes -t ai-platform-engineering:bullseyes .

# Or use test script
./build/test-multi-service.sh remove
./build/test-multi-service.sh build
./build/test-multi-service.sh run
```

## Production Considerations

For production deployments, consider:

1. **Process Manager**: Replace bash script with supervisord or systemd
2. **Health Checks**: Add proper health check endpoints
3. **Logging**: Use a logging aggregator (e.g., fluentd, logstash)
4. **Monitoring**: Integrate with Prometheus/Grafana
5. **Resource Limits**: Set CPU and memory limits
6. **Secrets**: Use Docker secrets or Kubernetes secrets
7. **High Availability**: Run multiple container instances behind a load balancer

## Next Steps

1. Build the image: `docker build -f build/Dockerfile.bullseyes -t ai-platform-engineering:bullseyes .`
2. Test locally: `./build/test-multi-service.sh test`
3. Run with docker-compose: `docker-compose -f build/docker-compose.multi-service.yaml up`
4. Access services at:
   - http://localhost:8000 (multi_agents)
   - http://localhost:8013 (devops agent)
   - http://localhost:18004 (mcp_devops)

## See Also

- [README.multi-service.md](README.multi-service.md) - Detailed documentation
- [../ai_platform_engineering/agents/devops/README.md](../ai_platform_engineering/agents/devops/README.md) - DevOps agent docs
- [../ai_platform_engineering/agents/devops/mcp/mcp_devops/tools.md](../ai_platform_engineering/agents/devops/mcp/mcp_devops/tools.md) - MCP tools reference

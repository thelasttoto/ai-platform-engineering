#!/bin/bash
# Entrypoint script for running three AI Platform Engineering services
# This script starts:
# 1. multi_agents (port 8000)
# 2. devops agent (port 8013)
# 3. mcp_devops server (port 18004)

set -e

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_service() {
    echo -e "${BLUE}[SERVICE]${NC} $1"
}

# PIDs of background processes
MULTI_AGENTS_PID=""
DEVOPS_AGENT_PID=""
MCP_DEVOPS_PID=""

# Cleanup function
cleanup() {
    log_warn "Shutting down all services..."
    
    if [ -n "$MULTI_AGENTS_PID" ]; then
        log_info "Stopping multi_agents (PID: $MULTI_AGENTS_PID)"
        kill -TERM "$MULTI_AGENTS_PID" 2>/dev/null || true
    fi
    
    if [ -n "$DEVOPS_AGENT_PID" ]; then
        log_info "Stopping devops agent (PID: $DEVOPS_AGENT_PID)"
        kill -TERM "$DEVOPS_AGENT_PID" 2>/dev/null || true
    fi
    
    if [ -n "$MCP_DEVOPS_PID" ]; then
        log_info "Stopping mcp_devops (PID: $MCP_DEVOPS_PID)"
        kill -TERM "$MCP_DEVOPS_PID" 2>/dev/null || true
    fi
    
    # Wait for processes to terminate
    wait 2>/dev/null || true
    
    log_info "All services stopped"
    exit 0
}

# Set up signal handlers
trap cleanup SIGTERM SIGINT SIGQUIT

log_info "=========================================="
log_info "Starting AI Platform Engineering Services"
log_info "=========================================="

# Create log directory with better error handling
log_info "Creating log directory at /var/tmp/caipe/logs..."
if ! mkdir -p /var/tmp/caipe/logs; then
    log_error "Failed to create log directory at /var/tmp/caipe/logs"
    exit 1
fi

# Verify the directory was created
if [ ! -d "/var/tmp/caipe/logs" ]; then
    log_error "Log directory /var/tmp/caipe/logs does not exist after creation attempt"
    exit 1
fi

# Set permissions to ensure we can write
chmod -R 777 /var/tmp/caipe/logs 2>/dev/null || log_warn "Could not set permissions on log directory"

log_info "Log directory ready at /var/tmp/caipe/logs (writable: $(test -w /var/tmp/caipe/logs && echo 'YES' || echo 'NO'))"

# Test writing to the log directory
TEST_FILE="/var/tmp/caipe/logs/.test_write"
if echo "test" > "$TEST_FILE" 2>/dev/null; then
    rm -f "$TEST_FILE"
    log_info "Log directory write test: SUCCESS"
else
    log_error "Cannot write to log directory /var/tmp/caipe/logs"
    log_error "Check volume mount permissions on host system"
    exit 1
fi

# Set PYTHONPATH for devops agent
export PYTHONPATH=/app:$PYTHONPATH

# Start service 3: mcp_devops server
log_service "Starting mcp_devops server on port 18004..."
cd /app/ai_platform_engineering/agents/devops/mcp
export MCP_MODE=http
export MCP_HOST=0.0.0.0
export MCP_PORT=18004
/app/ai_platform_engineering/agents/devops/mcp/.venv/bin/python mcp_devops/server.py > /var/tmp/caipe/logs/mcp_devops.log 2>&1 &
MCP_DEVOPS_PID=$!
log_info "mcp_devops server started with PID: $MCP_DEVOPS_PID"
sleep 2

# Verify mcp_devops is running
if ! kill -0 "$MCP_DEVOPS_PID" 2>/dev/null; then
    log_error "mcp_devops failed to start. Check logs at /var/tmp/caipe/logs/mcp_devops.log"
    cat /var/tmp/caipe/logs/mcp_devops.log
    exit 1
fi

# Start service 2: devops agent (A2A)
log_service "Starting devops agent on port 8013..."
cd /app/ai_platform_engineering/agents/devops
export PYTHONPATH=/app:/app/ai_platform_engineering/agents/devops:$PYTHONPATH
/app/ai_platform_engineering/agents/devops/.venv/bin/python -m agent_devops --host 0.0.0.0 --port 8013 > /var/tmp/caipe/logs/devops_agent.log 2>&1 &
DEVOPS_AGENT_PID=$!
log_info "devops agent started with PID: $DEVOPS_AGENT_PID"
sleep 2

# Verify devops agent is running
if ! kill -0 "$DEVOPS_AGENT_PID" 2>/dev/null; then
    log_error "devops agent failed to start. Check logs at /var/tmp/caipe/logs/devops_agent.log"
    cat /var/tmp/caipe/logs/devops_agent.log
    exit 1
fi

# Start service 1: multi_agents
log_service "Starting multi_agents on port 8000..."
cd /app
python -m ai_platform_engineering.multi_agents --host 0.0.0.0 --port 8000 platform-engineer > /var/tmp/caipe/logs/multi_agents.log 2>&1 &
MULTI_AGENTS_PID=$!
log_info "multi_agents started with PID: $MULTI_AGENTS_PID"
sleep 2

# Verify multi_agents is running
if ! kill -0 "$MULTI_AGENTS_PID" 2>/dev/null; then
    log_error "multi_agents failed to start. Check logs at /var/tmp/caipe/logs/multi_agents.log"
    cat /var/tmp/caipe/logs/multi_agents.log
    exit 1
fi

log_info "=========================================="
log_info "All services started successfully!"
log_info "=========================================="
log_info "multi_agents:    http://0.0.0.0:8000 (PID: $MULTI_AGENTS_PID)"
log_info "devops agent:    http://0.0.0.0:8013 (PID: $DEVOPS_AGENT_PID)"
log_info "mcp_devops:      http://0.0.0.0:18004 (PID: $MCP_DEVOPS_PID)"
log_info "=========================================="
log_info "Logs are available at /var/tmp/caipe/logs/"
log_info "  - multi_agents.log"
log_info "  - devops_agent.log"
log_info "  - mcp_devops.log"
log_info "=========================================="
log_info "Log directory contents:"
ls -lh /var/tmp/caipe/logs/ 2>/dev/null || log_warn "Unable to list log directory"
log_info "=========================================="
log_info "Press Ctrl+C to stop all services"
log_info "=========================================="

# Monitor processes and restart if they crash
while true; do
    # Check multi_agents
    if ! kill -0 "$MULTI_AGENTS_PID" 2>/dev/null; then
        log_error "multi_agents crashed! Check logs at /var/tmp/caipe/logs/multi_agents.log"
        tail -20 /var/tmp/caipe/logs/multi_agents.log
        cleanup
        exit 1
    fi
    
    # Check devops agent
    if ! kill -0 "$DEVOPS_AGENT_PID" 2>/dev/null; then
        log_error "devops agent crashed! Check logs at /var/tmp/caipe/logs/devops_agent.log"
        tail -20 /var/tmp/caipe/logs/devops_agent.log
        cleanup
        exit 1
    fi
    
    # Check mcp_devops
    if ! kill -0 "$MCP_DEVOPS_PID" 2>/dev/null; then
        log_error "mcp_devops crashed! Check logs at /var/tmp/caipe/logs/mcp_devops.log"
        tail -20 /var/tmp/caipe/logs/mcp_devops.log
        cleanup
        exit 1
    fi
    
    # Wait a bit before next check
    sleep 5
done

# Confluence Agent Makefile
# --------------------------------------------------
# This Makefile provides targets for the Confluence agent.
# It includes common functionality from ../common.mk
# --------------------------------------------------

# Agent configuration
AGENT_NAME = confluence

# Include common functionality
include ../common.mk

# Agent-specific targets can be added here if needed
run-a2a: setup-venv check-env uv-sync ## Run A2A agent with uvicorn
	uv add ./mcp && uv sync
	export PYTHONPATH=../../..:$$PYTHONPATH; \
	uv run python -m $(AGENT_PKG_NAME) --host 0.0.0.0 --port 8012

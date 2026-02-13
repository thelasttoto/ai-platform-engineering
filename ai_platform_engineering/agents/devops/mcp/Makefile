# DevOps MCP Server Makefile

.PHONY: help run test test-terraform-hcl clean install

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-20s %s\n", $$1, $$2}'

install: ## Install dependencies
	uv sync

run: ## Run the MCP server in STDIO mode
	uv run mcp_devops/server.py

run-http: ## Run the MCP server in HTTP mode
	export MCP_MODE=http && export MCP_HOST=localhost && export MCP_PORT=18004 && uv run mcp_devops/server.py

test: ## Run tests
	uv run pytest

test-terraform-hcl: ## Run terraform HCL parser test
	uv run pytest mcp_devops/tools/tests/test_terraform_hcl_parser.py -k test_process_terraform_configuration_with_hcl_parser_displays_memorydb -s

clean: ## Clean up generated files
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache .ruff_cache

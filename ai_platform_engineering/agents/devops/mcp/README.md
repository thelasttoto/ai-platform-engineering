# DevOps MCP Server

This MCP server provides DevOps-related tools for Terraform, file operations, and bash script execution.

## Tools

### Terraform Tools

- **run_terraform_command**: Executes Terraform CLI commands (e.g., init, plan, apply)
  - Parameters: `command` (string), `working_directory` (string)

### File Operations

- **read_local_file**: Allows the agent to read .tf files or configuration manifests
  - Parameters: `file_path` (string)

- **write_local_file**: Enables the agent to generate or update code
  - Parameters: `file_path` (string), `content` (string)

### Bash Execution

- **run_bash_script**: A general-purpose tool for executing shell commands
  - Parameters: `script` (string), `working_directory` (string, optional)

## Running the Server

### STDIO Mode (default)

```bash
uv run mcp_devops/server.py
```

### HTTP/SSE Mode

```bash
export MCP_MODE=http
export MCP_HOST=localhost
export MCP_PORT=8000
uv run mcp_devops/server.py
```

## Environment Variables

- `MCP_MODE`: Transport mode (stdio, http, sse). Default: stdio
- `MCP_HOST`: Host address for HTTP/SSE mode. Default: localhost
- `MCP_PORT`: Port for HTTP/SSE mode. Default: 8000
- `SERVER_NAME`: Server name. Default: DEVOPS

## Development

Install dependencies:

```bash
uv sync
```

## Note

All tools currently return "To be implemented" as placeholder responses.

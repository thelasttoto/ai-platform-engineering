# 🚀 DevOps AI Agent

[![Python](https://img.shields.io/badge/python-3.8%2B-blue?logo=python)](https://www.python.org/)
[![Poetry](https://img.shields.io/badge/poetry-1.0%2B-blueviolet?logo=python)](https://python-poetry.org/)
[![License](https://img.shields.io/badge/license-Apache%202.0-green)](LICENSE)

---

## Overview

- 🤖 **DevOps Agent** is an LLM-powered agent built using the [LangGraph ReAct Agent](https://langchain-ai.github.io/langgraph/agents/agents/) workflow.
- 🌐 **Protocol Support:** Compatible with [ACP](https://github.com/agntcy/acp-spec) and [A2A](https://github.com/google/A2A) protocols for integration with external user clients.
- 🛡️ **Secure by Design:** Supports external authentication for strong access control.
- 🔧 **DevOps Focus:** Provides assistance with DevOps operations, workflows, and best practices.

**Note:** This agent currently has no tools configured. It can be extended with MCP tools for specific DevOps operations.

---

## 🚦 Getting Started

### 1️⃣ Create/Update `.env`

```env
LLM_PROVIDER=

AGENT_NAME=devops

########### LLM Configuration ###########
# Refer to: https://github.com/cnoe-io/cnoe-agent-utils#-usage
```

### 2️⃣ Start the Agent (A2A Mode)

Run the agent in a Docker container using your `.env` file:

```bash
docker run -p 0.0.0.0:8000:8000 -it\
   -v "$(pwd)/.env:/app/.env"\
   ghcr.io/cnoe-io/agent-devops:a2a-stable
```

### 3️⃣ Run the Client

Use the [agent-chat-cli](https://github.com/cnoe-io/agent-chat-cli) to interact with the agent:

```bash
uvx --no-cache git+https://github.com/cnoe-io/agent-chat-cli.git a2a
```

---

## 🏗️ Architecture

```mermaid
flowchart TD
  subgraph Client Layer
    A[User Client A2A]
  end

  subgraph Agent Transport Layer
    B[Google A2A]
  end

  subgraph Agent Graph Layer
    C[LangGraph ReAct Agent]
  end

  A --> B --> C
```

---

## ✨ Features

- 🤖 **LangGraph** for agent orchestration
- 🧠 **LLM backend** (Azure OpenAI, OpenAI, AWS Bedrock)
- 🔄 **Multi-protocol support:** Compatible with both **ACP** and **A2A** protocols for flexible integration and multi-agent orchestration
- 🔧 **DevOps focused:** Assistance with operations, automation, and best practices
- 🔌 **Extensible:** Ready to integrate with MCP tools for specific DevOps operations

---

## 🧪 Usage

### ▶️ Start A2A Agent

Start A2A agent:

```bash
make run-a2a
```

---

## 📦 Development

### Install Dependencies

```bash
uv sync
```

### Run Locally

```bash
export PYTHONPATH=../../..:$PYTHONPATH
uv run python -m agent_devops --host 0.0.0.0 --port 8013
```

---

## 🔧 Adding Tools

To add MCP tools to this agent:

1. Create or integrate an MCP server in the `mcp/` directory
2. Update [agent.py](agent_devops/protocol_bindings/a2a_server/agent.py) to configure the MCP server
3. Modify the `get_mcp_config()` method to return the proper MCP configuration

Example structure for MCP integration:

```python
def get_mcp_config(self, server_path: str) -> dict:
    """Return MCP configuration."""
    return {
        "command": "uv",
        "args": ["run", "--project", os.path.dirname(server_path), server_path],
        "env": {
            "DEVOPS_API_KEY": os.getenv("DEVOPS_API_KEY"),
        },
        "transport": "stdio",
    }
```

---

## 📁 Project Structure

```text
agent_devops/
│
├── __init__.py           # Package initialization
├── __main__.py           # CLI entrypoint
├── agentcard.py          # Agent card definition
├── graph.py              # LangGraph graph definition
├── models.py             # Pydantic models
├── state.py              # State models
└── protocol_bindings/
    └── a2a_server/
        ├── __init__.py
        ├── agent.py          # Agent implementation
        ├── agent_executor.py # Agent executor
        ├── helpers.py        # Helper functions
        └── state.py          # A2A state models
```

---

## 📜 License

Apache 2.0 (see [LICENSE](../../LICENSE))

---

## 👥 Maintainers

See [MAINTAINERS.md](../../MAINTAINERS.md)

- Contributions welcome via PR or issue!

---

## 🙏 Acknowledgements

- [LangGraph](https://github.com/langchain-ai/langgraph) and [LangChain](https://github.com/langchain-ai/langchain) for agent orchestration frameworks.
- [langchain-mcp-adapters](https://github.com/langchain-ai/langchain-mcp-adapters) for MCP integration.
- [AGNTCY Agent Connect Protocol(ACP)](https://docs.agntcy.org/pages/syntactic_sdk/connect.html)
- [AGNTCY Agent Gateway Protocol(AGP)](https://docs.agntcy.org/pages/messaging_sdk/agp-howto.html)
- [AGNTCY Workflow Server Manager (WFSM)](https://github.com/agntcy/workflow-srv-mgr) for deployment and orchestration.
- [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) for the protocol specification.
- [Google A2A](https://github.com/google/A2A/tree/main)
- The open source community for ongoing support and contributions.

# MCP DevOps Tools

This document lists all available tools in the MCP DevOps server.

## Tool Categories

- [Terraform](#terraform)
- [File Operations](#file-operations)
- [Bash](#bash)
- [Kubernetes](#kubernetes)
- [GitHub](#github)
- [Jira](#jira)

---

## Terraform

| Tool Name | Description |
|-----------|-------------|
| `run_terraform_command` | Executes Terraform CLI commands (init, plan, apply, get) with terraform configuration content |

**Total: 1 tool**

---

## File Operations

| Tool Name | Description |
|-----------|-------------|
| `read_local_file` | Reads .tf files or configuration manifests to understand current logic |
| `write_local_file` | Generates or updates code (e.g., creating a new Terraform resource block) |

**Total: 2 tools**

---

## Bash

| Tool Name | Description |
|-----------|-------------|
| `run_bash_script` | General-purpose tool for executing shell commands, essential for custom automation tasks |

**Total: 1 tool**

---

## Kubernetes

| Tool Name | Description |
|-----------|-------------|
| `kubernetes_get` | Gets Kubernetes resources from a namespace (pods, deployments, services, etc.) |
| `kubernetes_describe` | Describes a specific Kubernetes resource in detail |
| `kubernetes_apply` | Applies a Kubernetes manifest file (YAML or JSON) |
| `kubernetes_delete` | Deletes a Kubernetes resource from a namespace |

**Total: 4 tools**

---

## GitHub

| Tool Name | Description |
|-----------|-------------|
| `github_create_repository` | Creates a new GitHub repository with default master branch and owner |
| `github_delete_repository` | Deletes an existing GitHub repository |
| `github_list_repository` | Lists all GitHub repositories or gets details of a specific repository |
| `github_create_branch` | Creates a new branch in a repository |
| `github_delete_branch` | Deletes a branch from a repository |
| `github_list_branch` | Lists all branches in a repository or gets details of a specific branch |
| `github_push_branch` | Pushes a branch to the remote repository |
| `github_checkout` | Switches to a different branch in a repository |
| `github_add` | Stages a file to the git index (equivalent to `git add`) |
| `github_commit` | Commits staged changes with a message |
| `github_log` | Shows commit history for a repository |
| `github_set_secret` | Sets a secret (key-value pair) in a repository |
| `github_get_secrets` | Gets all secrets for a repository |
| `github_add_collaborator` | Adds a collaborator with a specific role (OWNER, ADMIN, VIEWER) to a repository |
| `github_remove_collaborator` | Removes a collaborator from a repository |
| `github_list_collaborators` | Lists all collaborators for a repository |
| `github_get_user` | Gets user information showing all repositories they have access to |
| `github_add_branch_protection` | Adds a branch protection rule to a branch |
| `github_remove_branch_protection` | Removes a branch protection rule from a branch |
| `github_list_branch_protections` | Lists all branch protection rules for a branch |

**Total: 20 tools**

---

## Jira

| Tool Name | Description |
|-----------|-------------|
| `jira_create_project` | Creates a new Jira project |
| `jira_delete_project` | Deletes an existing Jira project |
| `jira_list_projects` | Lists all Jira projects with name, linked repository, and task count |
| `jira_create_task` | Creates a new task in a Jira project |
| `jira_get_task` | Gets complete details of a specific task including linked repository |
| `jira_get_task_description` | Gets only the raw description text of a specific task |
| `jira_list_tasks` | Lists all tasks in a Jira project |
| `jira_update_task_status` | Updates the status of a task (backlog, in_progress, done, rejected, blocked) |
| `jira_update_task` | Updates the title and/or description of a task |
| `jira_link_project_to_repository` | Links a Jira project to a GitHub repository |

**Total: 10 tools**

---

## Summary

| Category | Tool Count |
|----------|------------|
| Terraform | 1 |
| File Operations | 2 |
| Bash | 1 |
| Kubernetes | 4 |
| GitHub | 20 |
| Jira | 10 |
| **TOTAL** | **38** |

---

## Notes

### Branch Protection Types
- `SIGNED_COMMIT_REQUIRED` - Requires commits to be signed
- `PULL_REQUEST_APPROVAL_REQUIRED` - Requires PR approval before merge
- `FORCE_PUSHES_BLOCKED` - Blocks force pushes to the branch
- `RESTRICT_DELETIONS` - Prevents branch deletion

### Collaborator Roles
- `OWNER` - Full access including repository deletion
- `ADMIN` - Administrative access to repository settings and collaborators
- `VIEWER` - Read-only access to repository

### Jira Task Statuses
- `backlog` - Task is in the backlog
- `in_progress` - Task is being worked on
- `done` - Task is completed
- `rejected` - Task has been rejected
- `blocked` - Task is blocked by dependencies

### Kubernetes Resource Types
Supported resource types: `all`, `deployment`, `service`, `pod`, `statefulset`, `daemonset`, `configmap`, `secret`, `horizontal_pod_autoscaler`, `ingress`

---

## Environment Variables

- `MCP_DEVOPS_DB_DIR` - Base directory for MemoryDB persistence (default: `/var/tmp/caipe/devops`)
- `MCP_MODE` - Server transport mode: `http`, `sse`, or `stdio` (default: `http`)
- `MCP_HOST` - Server host address (default: `localhost`)
- `MCP_PORT` - Server port (default: `18004`)
- `SERVER_NAME` - MCP server name (default: `DEVOPS`)
- `LOG_LEVEL` - Logging level: `DEBUG`, `INFO`, `WARNING`, `ERROR` (default: `INFO`)

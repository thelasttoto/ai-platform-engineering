# Copyright 2025 CNOE Contributors
# SPDX-License-Identifier: Apache-2.0

from dotenv import load_dotenv

from a2a.types import AgentCapabilities, AgentCard, AgentSkill

load_dotenv()

# ==================================================
# AGENT SPECIFIC CONFIGURATION
# Modify these values for your specific agent
# ==================================================
AGENT_NAME = "devops"
AGENT_DESCRIPTION = "An AI agent that provides DevOps capabilities including Terraform, Kubernetes, GitHub repository management with secrets, team collaboration, and branch protections, and Jira project management."

agent_skill = AgentSkill(
    id="devops_agent_skill",
    name="DevOps Agent Skill",
    description="Provides capabilities to assist with DevOps operations and workflows. It allows to run terraform commands, interact with Kubernetes clusters, manage GitHub repositories (create/delete repositories, list repositories, create/delete/list branches, checkout, add files, commit changes, push branches, view commit logs, manage secrets, manage collaborators with role-based access, and manage branch protections), and manage Jira projects (create/delete projects, list projects, create/get/list tasks, update task status, and link projects to repositories).",
    tags=[
        "devops",
        "operations",
        "terraform",
        "kubernetes",
        "github",
        "git",
        "version-control",
        "secrets",
        "team-management",
        "collaborators",
        "branch-protection",
        "jira",
        "project-management",
    ],
    examples=[
        'apply terraform configuration \'resource "aws_instance" "example" { ... }\'',
        "run terraform command 'plan' for terraform configuration content 'resource \"aws_instance\" \"example\" { ... }'",
        "Get all pods in namespace 'kube-system'",
        "Get deployment 'my-app' in namespace 'production'",
        "Describe pod 'nginx-pod' in namespace 'default'",
        "Delete deployment 'old-app' from namespace 'staging'",
        "Create a new repository called 'my-app'",
        "List all repositories",
        "Create a feature branch 'feature-auth' in repository 'my-app'",
        "List all branches in repository 'my-app'",
        "Commit changes with message 'Add authentication' in repository 'my-app'",
        "Show commit history for repository 'my-app'",
        "Set a secret 'API_KEY=secret123' in repository 'my-app'",
        "Get all secrets for repository 'my-app'",
        "Add Sarah Chen as ADMIN to repository 'my-app'",
        "Remove collaborator from repository 'my-app'",
        "List all collaborators for repository 'my-app'",
        "Get user information for 'Axel Smith' showing all repositories",
        "Add branch protection 'FORCE_PUSHES_BLOCKED' to master branch in repository 'my-app'",
        "Remove branch protection from branch 'develop' in repository 'my-app'",
        "List all branch protections for master branch in repository 'my-app'",
        "Create a new Jira project called 'BACKEND'",
        "Delete Jira project 'OLD-PROJECT'",
        "List all Jira projects",
        "Create a task 'Implement user authentication' in project 'BACKEND'",
        "Get details of task 'BACKEND-1'",
        "Get the description of task 'BACKEND-1'",
        "List all tasks in project 'BACKEND'",
        "Update task 'BACKEND-1' status to 'in_progress'",
        "Update task 'BACKEND-1' title to 'New feature: user authentication'",
        "Update task 'BACKEND-1' description with new requirements",
        "Link Jira project 'BACKEND' to GitHub repository 'my-app'",
    ],
)

# ==================================================
# SHARED CONFIGURATION - DO NOT MODIFY
# This section is reusable across all agents
# ==================================================
SUPPORTED_CONTENT_TYPES = ["text", "text/plain"]

capabilities = AgentCapabilities(streaming=True, pushNotifications=True)


def create_agent_card(agent_url):
    print("===================================")
    print(f"       {AGENT_NAME.upper()} AGENT CONFIG      ")
    print("===================================")
    print(f"AGENT_URL: {agent_url}")
    print("===================================")

    return AgentCard(
        name=AGENT_NAME,
        id=f"{AGENT_NAME.lower()}-tools-agent",
        description=AGENT_DESCRIPTION,
        url=agent_url,
        version="0.1.0",
        defaultInputModes=SUPPORTED_CONTENT_TYPES,
        defaultOutputModes=SUPPORTED_CONTENT_TYPES,
        capabilities=capabilities,
        skills=[agent_skill],
        # Using the security field instead of the non-existent AgentAuthentication class
        security=[{"public": []}],
    )

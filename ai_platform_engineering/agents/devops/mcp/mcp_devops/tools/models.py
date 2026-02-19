# Copyright CNOE Contributors (https://cnoe.io)
# SPDX-License-Identifier: Apache-2.0

from enum import Enum
from typing import List

from pydantic import BaseModel
from pydantic.fields import Field


class BranchProtection(str, Enum):
    """
    Enum representing available branch protection rules.

    Attributes:
    - SIGNED_COMMIT_REQUIRED: Requires all commits to be signed.
    - PULL_REQUEST_APPROVAL_REQUIRED: Requires pull request approval before merging.
    - FORCE_PUSHES_BLOCKED: Blocks force pushes to the branch.
    - RESTRICT_DELETIONS: Restricts deletion of the branch.
    """

    SIGNED_COMMIT_REQUIRED = "SIGNED_COMMIT_REQUIRED"
    PULL_REQUEST_APPROVAL_REQUIRED = "PULL_REQUEST_APPROVAL_REQUIRED"
    FORCE_PUSHES_BLOCKED = "FORCE_PUSHES_BLOCKED"
    RESTRICT_DELETIONS = "RESTRICT_DELETIONS"


class CollaboratorRole(str, Enum):
    """
    Enum representing available collaborator roles.
    
    Attributes:
    - OWNER: Repository owner with full permissions.
    - ADMIN: Administrator with elevated permissions.
    - VIEWER: Viewer with read-only permissions.
    """
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    VIEWER = "VIEWER"


class KubeResource(BaseModel):
    """
    A Pydantic model representing a Kubernetes resource along with associated metadata.

    Attributes:
    - Name (str): The name of the Kubernetes resource.
    - Type (str): The type of the Kubernetes resource.
    """

    Name: str = Field(description="The name of the Kubernetes resource.")
    Type: str = Field(description="The type of the Kubernetes resource.")
    Metadata: dict = Field(
        description="Additional metadata about the Kubernetes resource."
    )
    Parameters: dict = Field(
        description="Specific parameters of the Kubernetes resource."
    )

    @classmethod
    def from_dict(cls, data: dict) -> "KubeResource":
        """
        Creates an instance of KubeResource from a dictionary.

        Args:
            data (dict): A dictionary containing the resource information.
                Expected keys are 'name', 'type', and 'metadata'.
        Returns:
            KubeResource: An instance of KubeResource populated with the provided data.
        """
        return cls(
            Name=data.get("name", ""),
            Type=data.get("type", ""),
            Metadata=data.get("metadata", {}),
            Parameters=data.get("parameters", {}),
        )


class KubeNamespace(BaseModel):
    """
    A Pydantic model representing a Kubernetes namespace along with associated metadata.

    Attributes:
    - Name (str): The name of the Kubernetes namespace.
    """

    Name: str = Field(description="The name of the Kubernetes namespace.")
    Metadata: dict = Field(
        description="Additional metadata about the Kubernetes namespace."
    )
    Resources: list[KubeResource] = Field(description="A list of Kubernetes resources.")

    @classmethod
    def from_dict(cls, data: dict) -> "KubeNamespace":
        """
        Creates an instance of KubeNamespace from a dictionary.

        Args:
            data (dict): A dictionary containing the namespace information.
                Expected keys are 'name', 'metadata', and 'resources'.

        Returns:
            KubeNamespace: An instance of KubeNamespace populated with the provided data.
        """
        resources = [KubeResource.from_dict(item) for item in data.get("resources", [])]
        return cls(
            Name=data.get("name", ""),
            Metadata=data.get("metadata", {}),
            Resources=resources,
        )


class GitCommit(BaseModel):
    """
    A Pydantic model representing a Git commit.

    Attributes:
    - SHA (str): The SHA hash of the commit.
    - Message (str): The commit message.
    - Files (list[str]): List of files that were updated in this commit.
    """

    SHA: str = Field(description="The SHA hash of the commit.")
    Message: str = Field(description="The commit message.")
    Files: list[str] = Field(description="List of files updated in this commit.")


class GitCollaborator(BaseModel):
    """
    A Pydantic model representing a repository collaborator.

    Attributes:
    - Username (str): The username of the collaborator.
    - Role (CollaboratorRole): The role of the collaborator (OWNER, ADMIN, VIEWER).
    """

    Username: str = Field(description="The username of the collaborator.")
    Role: CollaboratorRole = Field(
        description="The role of the collaborator (OWNER, ADMIN, VIEWER)."
    )


class GitBranch(BaseModel):
    """
    A Pydantic model representing a Git branch.

    Attributes:
    - Name (str): The name of the branch.
    - Commits (list[GitCommit]): List of commits in this branch.
    - Files (list[str]): List of files in this branch.
    - Index (list[str]): List of files staged for commit (index).
    - RemoteCommit (str | None): SHA of the last commit pushed to remote, or None if never pushed.
    - Protections (list[BranchProtection]): List of branch protection rules applied to this branch.
    """

    Name: str = Field(description="The name of the branch.")
    Commits: list[GitCommit] = Field(
        default_factory=list, description="List of commits in this branch."
    )
    Files: list[str] = Field(
        default_factory=list, description="List of files in this branch."
    )
    Index: list[str] = Field(
        default_factory=list, description="List of files staged for commit."
    )
    RemoteCommit: str | None = Field(
        default=None, description="SHA of the last commit pushed to remote."
    )
    Protections: list[BranchProtection] = Field(
        default_factory=list, description="List of branch protection rules."
    )


class GitRepository(BaseModel):
    """
    A Pydantic model representing a Git repository.

    Attributes:
    - Name (str): The name of the repository.
    - Branches (dict[str, GitBranch]): Dictionary of branches indexed by branch name.
    - MasterBranch (str): The name of the master/main branch.
    - WorkingBranch (str): The name of the current working branch.
    - Secrets (dict[str, str]): Dictionary of secrets (key-value pairs) for the repository.
    - Team (list[GitCollaborator]): List of collaborators with their roles.
    """

    Name: str = Field(description="The name of the repository.")
    Branches: dict[str, GitBranch] = Field(
        default_factory=dict, description="Dictionary of branches indexed by name."
    )
    MasterBranch: str = Field(
        default="master", description="The name of the master/main branch."
    )
    WorkingBranch: str = Field(
        default="master", description="The name of the current working branch."
    )
    Secrets: dict[str, str] = Field(
        default_factory=dict, description="Dictionary of secrets (key-value pairs)."
    )
    Team: list[GitCollaborator] = Field(
        default_factory=list, description="List of collaborators with their roles."
    )


class JiraTask(BaseModel):
    """
    A Pydantic model representing a Jira task/ticket.

    Attributes:
    - Id (str): The unique identifier of the task.
    - Title (str): The title of the task.
    - Description (str): The description of the task.
    - Status (str): The status of the task (backlog, in_progress, done, rejected, blocked).
    - Username (str): The username of the person assigned to the task.
    - Branch (str | None): Optional branch name in the linked GitHub repository for this task.
    """

    Id: str = Field(description="The unique identifier of the task.")
    Title: str = Field(description="The title of the task.")
    Description: str = Field(description="The description of the task.")
    Status: str = Field(
        default="backlog",
        description="The status of the task (backlog, in_progress, done, rejected, blocked).",
    )
    Username: str = Field(
        default="Axel Smith", description="The username assigned to the task."
    )
    Branch: str | None = Field(
        default=None,
        description="Optional branch name in the linked GitHub repository.",
    )


class JiraProject(BaseModel):
    """
    A Pydantic model representing a Jira project.

    Attributes:
    - Name (str): The name of the project.
    - GithubRepository (str | None): The name of the linked GitHub repository.
    - Tasks (dict[str, JiraTask]): Dictionary of tasks indexed by task ID.
    """

    Name: str = Field(description="The name of the project.")
    GithubRepository: str | None = Field(
        default=None, description="The name of the linked GitHub repository."
    )
    Tasks: dict[str, JiraTask] = Field(
        default_factory=dict, description="Dictionary of tasks indexed by task ID."
    )

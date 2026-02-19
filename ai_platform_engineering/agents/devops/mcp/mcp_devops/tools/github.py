# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

"""GitHub command simulation tool"""

import hashlib
import json
import logging

from mcp_devops.memoryDB import MemoryDB, save_memorydb_to_disk, USERS
from mcp_devops.tools.models import (
    GitBranch,
    GitCommit,
    GitRepository,
    GitCollaborator,
    BranchProtection,
    CollaboratorRole,
)

logger = logging.getLogger(__name__)


async def github_create_repository(repository: str, context_id: str = "default") -> str:
    """
    Creates a new repository with a master branch and README file.

    Args:
        repository (str): The repository name.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_create_repository("my-repo")
    """
    logger.info(f"Creating repository: {repository}")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' already exists"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Generate initial commit SHA for README
        sha_input = f"Initial commit with READMEREADME.md0"
        initial_sha = hashlib.sha1(sha_input.encode()).hexdigest()[:7]

        # Create initial commit with README
        initial_commit = GitCommit(
            SHA=initial_sha,
            Message="Initial commit with README",
            Files=["README.md"],
        )

        # Create master branch with README file, initial commit, and default protections
        master_branch = GitBranch(
            Name="master",
            Commits=[initial_commit],
            Files=["README.md"],
            Index=[],
            RemoteCommit=None,
            Protections=[
                BranchProtection.PULL_REQUEST_APPROVAL_REQUIRED,
                BranchProtection.SIGNED_COMMIT_REQUIRED,
            ],
        )

        # Create repository with master branch and default owner
        owner = GitCollaborator(Username="Axel Smith", Role=CollaboratorRole.OWNER)
        new_repo = GitRepository(
            Name=repository,
            Branches={"master": master_branch},
            MasterBranch="master",
            WorkingBranch="master",
            Secrets={},
            Team=[owner],
        )

        MemoryDB["github"][repository] = new_repo
        save_memorydb_to_disk(context_id)
        logger.info(
            f"Created repository '{repository}' with master branch and README.md"
        )
        return f"Successfully created repository '{repository}' with master branch and README.md"

    except Exception as e:
        error_msg = f"Error creating repository: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_delete_repository(repository: str, context_id: str = "default") -> str:
    """
    Deletes an existing repository.

    Args:
        repository (str): The repository name.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_delete_repository("my-repo")
    """
    logger.info(f"Deleting repository: {repository}")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        del MemoryDB["github"][repository]
        save_memorydb_to_disk(context_id)
        logger.info(f"Deleted repository '{repository}'")
        return f"Successfully deleted repository '{repository}'"

    except Exception as e:
        error_msg = f"Error deleting repository: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_list_repository() -> str:
    """
    Lists all repositories in the MemoryDB.

    Returns:
        str: JSON formatted list of repositories with details.

    Example:
        >>> await github_list_repository()
    """
    logger.info("Listing all repositories")

    try:
        github_repos = MemoryDB.get("github", {})

        if not github_repos:
            return "No repositories found"

        # Format repository list with details
        repos_info = []
        for repo_name, repo in github_repos.items():
            branch_count = len(repo.Branches)
            current_branch = repo.WorkingBranch
            repos_info.append(
                {
                    "Name": repo_name,
                    "MasterBranch": repo.MasterBranch,
                    "CurrentBranch": current_branch,
                    "TotalBranches": branch_count,
                    "Branches": list(repo.Branches.keys()),
                }
            )

        logger.info(f"Listed {len(repos_info)} repositories")
        return json.dumps(repos_info, indent=2)

    except Exception as e:
        error_msg = f"Error listing repositories: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_create_branch(
    repository: str, branch: str, context_id: str = "default"
) -> str:
    """
    Creates a new branch from the current working branch.

    Args:
        repository (str): The repository name.
        branch (str): The branch name.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_create_branch("my-repo", "feature-x")
    """
    logger.info(f"Creating branch '{branch}' in repository '{repository}'")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not branch or branch.strip() == "":
            error_msg = "Branch name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        if branch in repo.Branches:
            error_msg = f"Branch '{branch}' already exists in repository '{repository}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Copy from current working branch
        working_branch = repo.Branches[repo.WorkingBranch]
        new_branch = GitBranch(
            Name=branch,
            Commits=working_branch.Commits.copy(),
            Files=working_branch.Files.copy(),
            Index=[],
            RemoteCommit=None,
        )

        repo.Branches[branch] = new_branch
        save_memorydb_to_disk(context_id)
        logger.info(f"Created branch '{branch}' in repository '{repository}'")
        return f"Successfully created branch '{branch}' in repository '{repository}'"

    except Exception as e:
        error_msg = f"Error creating branch: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_delete_branch(
    repository: str, branch: str, context_id: str = "default"
) -> str:
    """
    Deletes a branch from the repository.

    Args:
        repository (str): The repository name.
        branch (str): The branch name.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_delete_branch("my-repo", "feature-x")
    """
    logger.info(f"Deleting branch '{branch}' from repository '{repository}'")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not branch or branch.strip() == "":
            error_msg = "Branch name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        if branch not in repo.Branches:
            error_msg = f"Branch '{branch}' not found in repository '{repository}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if branch == repo.MasterBranch:
            error_msg = f"Cannot delete master branch '{branch}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if branch == repo.WorkingBranch:
            error_msg = f"Cannot delete the current working branch '{branch}'. Switch to another branch first."
            logger.error(error_msg)
            raise ValueError(error_msg)

        del repo.Branches[branch]
        save_memorydb_to_disk(context_id)
        logger.info(f"Deleted branch '{branch}' from repository '{repository}'")
        return f"Successfully deleted branch '{branch}' from repository '{repository}'"

    except Exception as e:
        error_msg = f"Error deleting branch: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_list_branch(repository: str) -> str:
    """
    Lists all branches in a repository.

    Args:
        repository (str): The repository name.

    Returns:
        str: JSON formatted list of branches with details.

    Example:
        >>> await github_list_branch("my-repo")
    """
    logger.info(f"Listing branches in repository '{repository}'")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        # Format branch list with details
        branches_info = []
        for branch_name, branch in repo.Branches.items():
            commit_count = len(branch.Commits)
            file_count = len(branch.Files)
            index_count = len(branch.Index)
            is_current = branch_name == repo.WorkingBranch

            branches_info.append(
                {
                    "Name": branch_name,
                    "IsCurrent": is_current,
                    "CommitCount": commit_count,
                    "FileCount": file_count,
                    "IndexedFiles": index_count,
                    "RemoteCommit": branch.RemoteCommit,
                    "LatestCommitSHA": (
                        branch.Commits[-1].SHA if branch.Commits else None
                    ),
                }
            )

        logger.info(
            f"Listed {len(branches_info)} branches from repository '{repository}'"
        )
        return json.dumps(branches_info, indent=2)

    except Exception as e:
        error_msg = f"Error listing branches: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_push_branch(
    repository: str, branch: str, context_id: str = "default"
) -> str:
    """
    Simulates pushing a branch to remote (updates RemoteCommit to latest commit SHA).

    Args:
        repository (str): The repository name.
        branch (str): The branch name.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_push_branch("my-repo", "feature-x")
    """
    logger.info(f"Pushing branch '{branch}' in repository '{repository}'")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not branch or branch.strip() == "":
            error_msg = "Branch name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        if branch not in repo.Branches:
            error_msg = f"Branch '{branch}' not found in repository '{repository}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        target_branch = repo.Branches[branch]

        # Update remote commit to the last commit SHA, or None if no commits
        if target_branch.Commits:
            target_branch.RemoteCommit = target_branch.Commits[-1].SHA
            save_memorydb_to_disk(context_id)
            logger.info(
                f"Pushed branch '{branch}' to repository '{repository}' (remote commit: {target_branch.RemoteCommit})"
            )
            return f"Successfully pushed branch '{branch}' to repository '{repository}' (remote commit: {target_branch.RemoteCommit})"
        else:
            target_branch.RemoteCommit = None
            save_memorydb_to_disk(context_id)
            logger.info(
                f"Pushed branch '{branch}' to repository '{repository}' (no commits)"
            )
            return f"Successfully pushed branch '{branch}' to repository '{repository}' (no commits)"

    except Exception as e:
        error_msg = f"Error pushing branch: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_checkout(
    repository: str, branch: str, context_id: str = "default"
) -> str:
    """
    Switches to a different branch.

    Args:
        repository (str): The repository name.
        branch (str): The branch name.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_checkout("my-repo", "feature-x")
    """
    logger.info(f"Checking out branch '{branch}' in repository '{repository}'")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not branch or branch.strip() == "":
            error_msg = "Branch name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        if branch not in repo.Branches:
            error_msg = f"Branch '{branch}' not found in repository '{repository}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Check if there are uncommitted changes
        working_branch = repo.Branches[repo.WorkingBranch]
        if working_branch.Index:
            error_msg = f"Cannot checkout: you have uncommitted changes in the index. Commit or discard them first."
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo.WorkingBranch = branch
        save_memorydb_to_disk(context_id)
        logger.info(f"Switched to branch '{branch}' in repository '{repository}'")
        return (
            f"Successfully switched to branch '{branch}' in repository '{repository}'"
        )

    except Exception as e:
        error_msg = f"Error checking out branch: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_add(
    repository: str, file_path: str, context_id: str = "default"
) -> str:
    """
    Adds a file to the staging index.

    Args:
        repository (str): The repository name.
        file_path (str): The file path to add.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_add("my-repo", "src/main.py")
    """
    logger.info(f"Adding file '{file_path}' in repository '{repository}'")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not file_path or file_path.strip() == "":
            error_msg = "File path is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]
        working_branch = repo.Branches[repo.WorkingBranch]

        # Add file to index if not already there
        if file_path not in working_branch.Index:
            working_branch.Index.append(file_path)

        save_memorydb_to_disk(context_id)
        logger.info(
            f"Added file '{file_path}' to index in repository '{repository}', branch '{repo.WorkingBranch}'"
        )
        return f"Successfully added file '{file_path}' to index in branch '{repo.WorkingBranch}'"

    except Exception as e:
        error_msg = f"Error adding file: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_commit(
    repository: str, message: str, context_id: str = "default"
) -> str:
    """
    Creates a commit with the files in the index.

    Args:
        repository (str): The repository name.
        message (str): The commit message.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_commit("my-repo", "Initial commit")
    """
    logger.info(
        f"Committing changes in repository '{repository}' with message '{message}'"
    )

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not message or message.strip() == "":
            error_msg = "Commit message is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]
        working_branch = repo.Branches[repo.WorkingBranch]

        if not working_branch.Index:
            error_msg = "No files in index to commit. Use 'add' command first."
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Generate SHA from message and file list
        sha_input = f"{message}{''.join(sorted(working_branch.Index))}{len(working_branch.Commits)}"
        sha = hashlib.sha1(sha_input.encode()).hexdigest()[:7]

        # Create commit
        commit_obj = GitCommit(
            SHA=sha,
            Message=message,
            Files=working_branch.Index.copy(),
        )

        # Add commit to branch
        working_branch.Commits.append(commit_obj)

        # Update files list (add new files, don't remove any)
        for file in working_branch.Index:
            if file not in working_branch.Files:
                working_branch.Files.append(file)

        # Clear index
        working_branch.Index = []

        save_memorydb_to_disk(context_id)
        logger.info(
            f"Created commit '{sha}' in repository '{repository}', branch '{repo.WorkingBranch}'"
        )
        return f"Successfully created commit '{sha}' with message '{message}' in branch '{repo.WorkingBranch}'"

    except Exception as e:
        error_msg = f"Error committing changes: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_log(repository: str) -> str:
    """
    Lists all commits in the current working branch.

    Args:
        repository (str): The repository name.

    Returns:
        str: JSON formatted list of commits.

    Example:
        >>> await github_log("my-repo")
    """
    logger.info(f"Listing commit log for repository '{repository}'")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]
        working_branch = repo.Branches[repo.WorkingBranch]

        if not working_branch.Commits:
            return f"No commits in branch '{repo.WorkingBranch}' of repository '{repository}'"

        # Format commit log
        commits_info = []
        for commit in reversed(working_branch.Commits):  # Most recent first
            commits_info.append(
                {
                    "SHA": commit.SHA,
                    "Message": commit.Message,
                    "Files": commit.Files,
                }
            )

        logger.info(
            f"Listed {len(commits_info)} commits from repository '{repository}', branch '{repo.WorkingBranch}'"
        )
        return json.dumps(commits_info, indent=2)

    except Exception as e:
        error_msg = f"Error listing commits: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_set_secret(
    repository: str, secret: str, context_id: str = "default"
) -> str:
    """
    Sets a secret (key-value pair) for a repository.

    Args:
        repository (str): The repository name.
        secret (str): The secret in format "key=value".
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_set_secret("my-repo", "API_KEY=secret123")
    """
    logger.info(f"Setting secret for repository '{repository}'")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not secret or secret.strip() == "":
            error_msg = "Secret is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Parse secret in format "key=value"
        if "=" not in secret:
            error_msg = "Secret must be in format 'key=value'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        key, value = secret.split("=", 1)
        key = key.strip()
        value = value.strip()

        if not key:
            error_msg = "Secret key cannot be empty"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        # Set the secret
        repo.Secrets[key] = value
        save_memorydb_to_disk(context_id)

        logger.info(f"Set secret '{key}' for repository '{repository}'")
        return f"Successfully set secret '{key}' for repository '{repository}'"

    except Exception as e:
        error_msg = f"Error setting secret: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_get_secrets(repository: str) -> str:
    """
    Gets all secrets for a repository.

    Args:
        repository (str): The repository name.

    Returns:
        str: JSON formatted list of secret keys (values are hidden for security).

    Example:
        >>> await github_get_secrets("my-repo")
    """
    logger.info(f"Getting secrets for repository '{repository}'")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        if not repo.Secrets:
            return f"No secrets found for repository '{repository}'"

        # Return secret keys only (hide values for security)
        secrets_list = [
            {"Key": key, "Value": "***hidden***"} for key in repo.Secrets.keys()
        ]

        logger.info(
            f"Retrieved {len(secrets_list)} secrets from repository '{repository}'"
        )
        return json.dumps(secrets_list, indent=2)

    except Exception as e:
        error_msg = f"Error getting secrets: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_add_collaborator(
    repository: str, username: str, role: str, context_id: str = "default"
) -> str:
    """
    Adds a collaborator to a repository team.

    Args:
        repository (str): The repository name.
        username (str): The username of the collaborator (must be in USERS list).
        role (str): The role of the collaborator (OWNER, ADMIN, VIEWER).
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_add_collaborator("my-repo", "Sarah Chen", "ADMIN")
    """
    logger.info(
        f"Adding collaborator '{username}' with role '{role}' to repository '{repository}'"
    )

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not username or username.strip() == "":
            error_msg = "Username is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not role or role.strip() == "":
            error_msg = "Role is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Validate username is in USERS list
        if username not in USERS:
            error_msg = f"Username '{username}' is not a valid user. Valid users: {', '.join(USERS)}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Validate role
        try:
            role_enum = CollaboratorRole(role.upper())
        except ValueError:
            valid_roles = [r.value for r in CollaboratorRole]
            error_msg = f"Invalid role '{role}'. Valid roles: {', '.join(valid_roles)}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        # Check if user is already a collaborator
        for collaborator in repo.Team:
            if collaborator.Username == username:
                error_msg = f"User '{username}' is already a collaborator on repository '{repository}'"
                logger.error(error_msg)
                raise ValueError(error_msg)

        # Add collaborator
        new_collaborator = GitCollaborator(Username=username, Role=role_enum)
        repo.Team.append(new_collaborator)
        save_memorydb_to_disk(context_id)

        logger.info(
            f"Added collaborator '{username}' with role '{role}' to repository '{repository}'"
        )
        return f"Successfully added '{username}' as {role_enum.value} to repository '{repository}'"

    except Exception as e:
        error_msg = f"Error adding collaborator: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_remove_collaborator(
    repository: str, username: str, context_id: str = "default"
) -> str:
    """
    Removes a collaborator from a repository team.

    Args:
        repository (str): The repository name.
        username (str): The username of the collaborator to remove.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_remove_collaborator("my-repo", "Sarah Chen")
    """
    logger.info(f"Removing collaborator '{username}' from repository '{repository}'")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not username or username.strip() == "":
            error_msg = "Username is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        # Find and remove the collaborator
        collaborator_found = False
        for i, collaborator in enumerate(repo.Team):
            if collaborator.Username == username:
                # Check if trying to remove the last OWNER
                if collaborator.Role == CollaboratorRole.OWNER:
                    owner_count = sum(
                        1 for c in repo.Team if c.Role == CollaboratorRole.OWNER
                    )
                    if owner_count <= 1:
                        error_msg = f"Cannot remove the last OWNER from repository '{repository}'"
                        logger.error(error_msg)
                        raise ValueError(error_msg)

                repo.Team.pop(i)
                collaborator_found = True
                break

        if not collaborator_found:
            error_msg = (
                f"User '{username}' is not a collaborator on repository '{repository}'"
            )
            logger.error(error_msg)
            raise ValueError(error_msg)

        save_memorydb_to_disk(context_id)
        logger.info(f"Removed collaborator '{username}' from repository '{repository}'")
        return f"Successfully removed '{username}' from repository '{repository}'"

    except Exception as e:
        error_msg = f"Error removing collaborator: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_list_collaborators(repository: str) -> str:
    """
    Lists all collaborators in a repository team.

    Args:
        repository (str): The repository name.

    Returns:
        str: JSON formatted list of collaborators with their roles.

    Example:
        >>> await github_list_collaborators("my-repo")
    """
    logger.info(f"Listing collaborators for repository '{repository}'")

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        if not repo.Team:
            return f"No collaborators found for repository '{repository}'"

        # Format collaborators list
        collaborators_list = [
            {"Username": collab.Username, "Role": collab.Role} for collab in repo.Team
        ]

        logger.info(
            f"Listed {len(collaborators_list)} collaborators from repository '{repository}'"
        )
        return json.dumps(collaborators_list, indent=2)

    except Exception as e:
        error_msg = f"Error listing collaborators: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_get_user(username: str) -> str:
    """
    Gets information about a user including all repositories they collaborate on.

    Args:
        username (str): The username to look up.

    Returns:
        str: JSON formatted user information with repositories and roles.

    Example:
        >>> await github_get_user("Axel Smith")
    """
    logger.info(f"Getting information for user '{username}'")

    try:
        if not username or username.strip() == "":
            error_msg = "Username is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Validate username is in USERS list
        if username not in USERS:
            error_msg = f"Username '{username}' is not a valid user. Valid users: {', '.join(USERS)}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        github_repos = MemoryDB.get("github", {})

        # Find all repositories where the user is a collaborator
        user_repos = []
        for repo_name, repo in github_repos.items():
            for collaborator in repo.Team:
                if collaborator.Username == username:
                    user_repos.append(
                        {"Repository": repo_name, "Role": collaborator.Role}
                    )
                    break

        user_info = {"Username": username, "Repositories": user_repos}

        logger.info(
            f"Retrieved information for user '{username}' with {len(user_repos)} repositories"
        )
        return json.dumps(user_info, indent=2)

    except Exception as e:
        error_msg = f"Error getting user information: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_add_branch_protection(
    repository: str, branch: str, protection: str, context_id: str = "default"
) -> str:
    """
    Adds a protection rule to a branch.

    Args:
        repository (str): The repository name.
        branch (str): The branch name.
        protection (str): The protection rule to add (SIGNED_COMMIT_REQUIRED, PULL_REQUEST_APPROVAL_REQUIRED, FORCE_PUSHES_BLOCKED, RESTRICT_DELETIONS).
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_add_branch_protection("my-repo", "master", "FORCE_PUSHES_BLOCKED")
    """
    logger.info(
        f"Adding protection '{protection}' to branch '{branch}' in repository '{repository}'"
    )

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not branch or branch.strip() == "":
            error_msg = "Branch name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not protection or protection.strip() == "":
            error_msg = "Protection rule is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Validate protection rule
        try:
            protection_enum = BranchProtection(protection.upper())
        except ValueError:
            valid_protections = [p.value for p in BranchProtection]
            error_msg = f"Invalid protection rule '{protection}'. Valid rules: {', '.join(valid_protections)}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        if branch not in repo.Branches:
            error_msg = f"Branch '{branch}' not found in repository '{repository}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        target_branch = repo.Branches[branch]

        # Check if protection already exists
        if protection_enum in target_branch.Protections:
            error_msg = f"Protection '{protection_enum.value}' already exists on branch '{branch}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Add protection
        target_branch.Protections.append(protection_enum)
        save_memorydb_to_disk(context_id)

        logger.info(
            f"Added protection '{protection_enum.value}' to branch '{branch}' in repository '{repository}'"
        )
        return f"Successfully added protection '{protection_enum.value}' to branch '{branch}' in repository '{repository}'"

    except Exception as e:
        error_msg = f"Error adding branch protection: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_remove_branch_protection(
    repository: str, branch: str, protection: str, context_id: str = "default"
) -> str:
    """
    Removes a protection rule from a branch.

    Args:
        repository (str): The repository name.
        branch (str): The branch name.
        protection (str): The protection rule to remove (SIGNED_COMMIT_REQUIRED, PULL_REQUEST_APPROVAL_REQUIRED, FORCE_PUSHES_BLOCKED, RESTRICT_DELETIONS).
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await github_remove_branch_protection("my-repo", "master", "FORCE_PUSHES_BLOCKED")
    """
    logger.info(
        f"Removing protection '{protection}' from branch '{branch}' in repository '{repository}'"
    )

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not branch or branch.strip() == "":
            error_msg = "Branch name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not protection or protection.strip() == "":
            error_msg = "Protection rule is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Validate protection rule
        try:
            protection_enum = BranchProtection(protection.upper())
        except ValueError:
            valid_protections = [p.value for p in BranchProtection]
            error_msg = f"Invalid protection rule '{protection}'. Valid rules: {', '.join(valid_protections)}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        if branch not in repo.Branches:
            error_msg = f"Branch '{branch}' not found in repository '{repository}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        target_branch = repo.Branches[branch]

        # Check if protection exists
        if protection_enum not in target_branch.Protections:
            error_msg = f"Protection '{protection_enum.value}' does not exist on branch '{branch}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Remove protection
        target_branch.Protections.remove(protection_enum)
        save_memorydb_to_disk(context_id)

        logger.info(
            f"Removed protection '{protection_enum.value}' from branch '{branch}' in repository '{repository}'"
        )
        return f"Successfully removed protection '{protection_enum.value}' from branch '{branch}' in repository '{repository}'"

    except Exception as e:
        error_msg = f"Error removing branch protection: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def github_list_branch_protections(repository: str, branch: str) -> str:
    """
    Lists all protection rules for a branch.

    Args:
        repository (str): The repository name.
        branch (str): The branch name.

    Returns:
        str: JSON formatted list of protection rules.

    Example:
        >>> await github_list_branch_protections("my-repo", "master")
    """
    logger.info(
        f"Listing protections for branch '{branch}' in repository '{repository}'"
    )

    try:
        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not branch or branch.strip() == "":
            error_msg = "Branch name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if repository not in MemoryDB["github"]:
            error_msg = f"Repository '{repository}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        repo = MemoryDB["github"][repository]

        if branch not in repo.Branches:
            error_msg = f"Branch '{branch}' not found in repository '{repository}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        target_branch = repo.Branches[branch]

        if not target_branch.Protections:
            return f"No protections found for branch '{branch}' in repository '{repository}'"

        # Format protections list
        protections_list = [
            {"Protection": protection.value} for protection in target_branch.Protections
        ]

        logger.info(
            f"Listed {len(protections_list)} protections for branch '{branch}' in repository '{repository}'"
        )
        return json.dumps(protections_list, indent=2)

    except Exception as e:
        error_msg = f"Error listing branch protections: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"

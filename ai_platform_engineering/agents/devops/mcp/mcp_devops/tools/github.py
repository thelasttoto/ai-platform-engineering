# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

"""GitHub command simulation tool"""

import hashlib
import json
import logging
from typing import Literal

from mcp_devops.memoryDB import MemoryDB, save_memorydb_to_disk
from mcp_devops.tools.models import GitBranch, GitCommit, GitRepository

logger = logging.getLogger(__name__)


async def run_github_command(
    command: Literal[
        "create_repository",
        "delete_repository",
        "list_repository",
        "create_branch",
        "delete_branch",
        "list_branch",
        "push_branch",
        "checkout",
        "add",
        "commit",
        "log",
    ],
    repository: str = None,
    branch: str = None,
    file_path: str = None,
    message: str = None,
    context_id: str = "default",
) -> str:
    """
    Simulates GitHub/Git commands for repository management.

    Args:
        command (Literal): The git command to execute.
        repository (str, optional): The repository name.
        branch (str, optional): The branch name.
        file_path (str, optional): The file path (for add command).
        message (str, optional): The commit message (for commit command).
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await run_github_command("create_repository", repository="my-repo")
        >>> await run_github_command("list_repository")
        >>> await run_github_command("create_branch", repository="my-repo", branch="feature-x")
        >>> await run_github_command("list_branch", repository="my-repo")
        >>> await run_github_command("checkout", repository="my-repo", branch="feature-x")
        >>> await run_github_command("add", repository="my-repo", file_path="src/main.py")
        >>> await run_github_command("commit", repository="my-repo", message="Initial commit")
        >>> await run_github_command("log", repository="my-repo")
    """
    logger.info(
        f"Executing GitHub command: {command}, repository: {repository}, branch: {branch}, file_path: {file_path}, message: {message}"
    )

    try:
        if command == "create_repository":
            result = _create_repository(repository)
            save_memorydb_to_disk(context_id)
            return result
        elif command == "delete_repository":
            result = _delete_repository(repository)
            save_memorydb_to_disk(context_id)
            return result
        elif command == "list_repository":
            return _list_repository()
        elif command == "create_branch":
            result = _create_branch(repository, branch)
            save_memorydb_to_disk(context_id)
            return result
        elif command == "delete_branch":
            result = _delete_branch(repository, branch)
            save_memorydb_to_disk(context_id)
            return result
        elif command == "list_branch":
            return _list_branch(repository)
        elif command == "push_branch":
            result = _push_branch(repository, branch)
            save_memorydb_to_disk(context_id)
            return result
        elif command == "checkout":
            result = _checkout(repository, branch)
            save_memorydb_to_disk(context_id)
            return result
        elif command == "add":
            result = _add(repository, file_path)
            save_memorydb_to_disk(context_id)
            return result
        elif command == "commit":
            result = _commit(repository, message)
            save_memorydb_to_disk(context_id)
            return result
        elif command == "log":
            return _log(repository)
        else:
            error_msg = f"Unknown command: {command}"
            logger.error(error_msg)
            return f"Error: {error_msg}"

    except Exception as e:
        error_msg = f"Error executing GitHub command: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


def _create_repository(repository: str) -> str:
    """Creates a new repository with a master branch."""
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

    # Create master branch with README file and initial commit
    master_branch = GitBranch(
        Name="master",
        Commits=[initial_commit],
        Files=["README.md"],
        Index=[],
        RemoteCommit=None,
    )

    # Create repository with master branch
    new_repo = GitRepository(
        Name=repository,
        Branches={"master": master_branch},
        MasterBranch="master",
        WorkingBranch="master",
    )

    MemoryDB["github"][repository] = new_repo
    logger.info(f"Created repository '{repository}' with master branch and README.md")
    return f"Successfully created repository '{repository}' with master branch and README.md"


def _delete_repository(repository: str) -> str:
    """Deletes an existing repository."""
    if not repository or repository.strip() == "":
        error_msg = "Repository name is required"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if repository not in MemoryDB["github"]:
        error_msg = f"Repository '{repository}' not found"
        logger.error(error_msg)
        raise ValueError(error_msg)

    del MemoryDB["github"][repository]
    logger.info(f"Deleted repository '{repository}'")
    return f"Successfully deleted repository '{repository}'"


def _list_repository() -> str:
    """Lists all repositories in the MemoryDB."""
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


def _create_branch(repository: str, branch: str) -> str:
    """Creates a new branch from the current working branch."""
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
    logger.info(f"Created branch '{branch}' in repository '{repository}'")
    return f"Successfully created branch '{branch}' in repository '{repository}'"


def _delete_branch(repository: str, branch: str) -> str:
    """Deletes a branch from the repository."""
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
    logger.info(f"Deleted branch '{branch}' from repository '{repository}'")
    return f"Successfully deleted branch '{branch}' from repository '{repository}'"


def _list_branch(repository: str) -> str:
    """Lists all branches in a repository."""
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
                "LatestCommitSHA": branch.Commits[-1].SHA if branch.Commits else None,
            }
        )

    logger.info(f"Listed {len(branches_info)} branches from repository '{repository}'")
    return json.dumps(branches_info, indent=2)


def _push_branch(repository: str, branch: str) -> str:
    """Simulates pushing a branch (in simulation, this just confirms the branch exists)."""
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
        logger.info(
            f"Pushed branch '{branch}' to repository '{repository}' (remote commit: {target_branch.RemoteCommit})"
        )
        return f"Successfully pushed branch '{branch}' to repository '{repository}' (remote commit: {target_branch.RemoteCommit})"
    else:
        target_branch.RemoteCommit = None
        logger.info(
            f"Pushed branch '{branch}' to repository '{repository}' (no commits)"
        )
        return f"Successfully pushed branch '{branch}' to repository '{repository}' (no commits)"


def _checkout(repository: str, branch: str) -> str:
    """Switches to a different branch."""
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
    logger.info(f"Switched to branch '{branch}' in repository '{repository}'")
    return f"Successfully switched to branch '{branch}' in repository '{repository}'"


def _add(repository: str, file_path: str) -> str:
    """Adds a file to the staging index."""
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

    logger.info(
        f"Added file '{file_path}' to index in repository '{repository}', branch '{repo.WorkingBranch}'"
    )
    return f"Successfully added file '{file_path}' to index in branch '{repo.WorkingBranch}'"


def _commit(repository: str, message: str) -> str:
    """Creates a commit with the files in the index."""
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
    sha_input = (
        f"{message}{''.join(sorted(working_branch.Index))}{len(working_branch.Commits)}"
    )
    sha = hashlib.sha1(sha_input.encode()).hexdigest()[:7]

    # Create commit
    commit = GitCommit(
        SHA=sha,
        Message=message,
        Files=working_branch.Index.copy(),
    )

    # Add commit to branch
    working_branch.Commits.append(commit)

    # Update files list (add new files, don't remove any)
    for file in working_branch.Index:
        if file not in working_branch.Files:
            working_branch.Files.append(file)

    # Clear index
    working_branch.Index = []

    logger.info(
        f"Created commit '{sha}' in repository '{repository}', branch '{repo.WorkingBranch}'"
    )
    return f"Successfully created commit '{sha}' with message '{message}' in branch '{repo.WorkingBranch}'"


def _log(repository: str) -> str:
    """Lists all commits in the current working branch."""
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
        return (
            f"No commits in branch '{repo.WorkingBranch}' of repository '{repository}'"
        )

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

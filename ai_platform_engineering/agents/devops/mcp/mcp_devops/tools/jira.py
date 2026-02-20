# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

"""Jira command simulation tool"""

import json
import logging

from mcp_devops.memoryDB import MemoryDB, save_memorydb_to_disk
from mcp_devops.tools.models import JiraProject, JiraTask

logger = logging.getLogger(__name__)


async def jira_create_project(project: str, context_id: str = "default") -> str:
    """
    Creates a new Jira project.

    Args:
        project (str): The project name.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await jira_create_project("my-project")
    """
    logger.info(f"Creating project: {project}")

    try:
        if not project or project.strip() == "":
            error_msg = "Project name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if project in MemoryDB["jira"]:
            error_msg = f"Project '{project}' already exists"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Create new project
        new_project = JiraProject(
            Name=project,
            GithubRepository=None,
            Tasks={},
        )

        MemoryDB["jira"][project] = new_project
        save_memorydb_to_disk(context_id)
        logger.info(f"Created project '{project}'")
        return f"Successfully created project '{project}'"

    except Exception as e:
        error_msg = f"Error creating project: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def jira_delete_project(project: str, context_id: str = "default") -> str:
    """
    Deletes an existing Jira project.

    Args:
        project (str): The project name.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await jira_delete_project("my-project")
    """
    logger.info(f"Deleting project: {project}")

    try:
        if not project or project.strip() == "":
            error_msg = "Project name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if project not in MemoryDB["jira"]:
            error_msg = f"Project '{project}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        del MemoryDB["jira"][project]
        save_memorydb_to_disk(context_id)
        logger.info(f"Deleted project '{project}'")
        return f"Successfully deleted project '{project}'"

    except Exception as e:
        error_msg = f"Error deleting project: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def jira_list_projects() -> str:
    """
    Lists all Jira projects.

    Returns:
        str: JSON formatted list of projects with details.

    Example:
        >>> await jira_list_projects()
    """
    logger.info("Listing all projects")

    try:
        jira_projects = MemoryDB.get("jira", {})

        if not jira_projects:
            return "No projects found"

        # Format project list with details
        projects_info = []
        for project_name, project in jira_projects.items():
            task_count = len(project.Tasks)
            projects_info.append(
                {
                    "Name": project_name,
                    "GithubRepository": project.GithubRepository,
                    "TaskCount": task_count,
                }
            )

        logger.info(f"Listed {len(projects_info)} projects")
        return json.dumps(projects_info, indent=2)

    except Exception as e:
        error_msg = f"Error listing projects: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def jira_create_task(
    project: str,
    title: str,
    description: str = "",
    branch: str = None,
    context_id: str = "default",
) -> str:
    """
    Creates a new task in a project.

    Args:
        project (str): The project name.
        title (str): The task title.
        description (str, optional): The task description. Defaults to "".
        branch (str, optional): The branch name in the linked GitHub repository.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await jira_create_task("my-project", "Fix bug", "Fix critical bug")
    """
    logger.info(f"Creating task '{title}' in project '{project}'")

    try:
        if not project or project.strip() == "":
            error_msg = "Project name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not title or title.strip() == "":
            error_msg = "Task title is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if project not in MemoryDB["jira"]:
            error_msg = f"Project '{project}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        proj = MemoryDB["jira"][project]

        # Generate task ID
        task_count = len(proj.Tasks) + 1
        task_id = f"{project.upper()}-{task_count}"

        # Create new task
        new_task = JiraTask(
            Id=task_id,
            Title=title,
            Description=description or "",
            Status="backlog",
            Username="Axel Smith",
            Branch=branch,
        )

        proj.Tasks[task_id] = new_task
        save_memorydb_to_disk(context_id)
        logger.info(f"Created task '{task_id}' in project '{project}'")
        return f"Successfully created task '{task_id}' in project '{project}'"

    except Exception as e:
        error_msg = f"Error creating task: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def jira_get_task(project: str, task_id: str) -> str:
    """
    Gets details of a specific task.

    Args:
        project (str): The project name.
        task_id (str): The task ID.

    Returns:
        str: JSON formatted task details.

    Example:
        >>> await jira_get_task("my-project", "MY-PROJECT-1")
    """
    logger.info(f"Getting task '{task_id}' from project '{project}'")

    try:
        if not project or project.strip() == "":
            error_msg = "Project name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not task_id or task_id.strip() == "":
            error_msg = "Task ID is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if project not in MemoryDB["jira"]:
            error_msg = f"Project '{project}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        proj = MemoryDB["jira"][project]

        if task_id not in proj.Tasks:
            error_msg = f"Task '{task_id}' not found in project '{project}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        task = proj.Tasks[task_id]
        task_info = {
            "Id": task.Id,
            "Title": task.Title,
            "Description": task.Description,
            "Status": task.Status,
            "Username": task.Username,
            "Branch": task.Branch,
            "Project": project,
            "GithubRepository": proj.GithubRepository,
        }

        logger.info(f"Retrieved task '{task_id}' from project '{project}'")
        return json.dumps(task_info, indent=2)

    except Exception as e:
        error_msg = f"Error getting task: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def jira_get_task_description(project: str, task_id: str) -> str:
    """
    Gets the raw description of a specific task.

    Args:
        project (str): The project name.
        task_id (str): The task ID.

    Returns:
        str: The raw task description text.

    Example:
        >>> await jira_get_task_description("my-project", "MY-PROJECT-1")
    """
    logger.info(f"Getting description for task '{task_id}' from project '{project}'")

    try:
        if not project or project.strip() == "":
            error_msg = "Project name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not task_id or task_id.strip() == "":
            error_msg = "Task ID is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if project not in MemoryDB["jira"]:
            error_msg = f"Project '{project}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        proj = MemoryDB["jira"][project]

        if task_id not in proj.Tasks:
            error_msg = f"Task '{task_id}' not found in project '{project}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        task = proj.Tasks[task_id]
        description = task.Description if task.Description else ""

        logger.info(
            f"Retrieved description for task '{task_id}' from project '{project}'"
        )
        return description

    except Exception as e:
        error_msg = f"Error getting task description: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def jira_list_tasks(project: str) -> str:
    """
    Lists all tasks in a project.

    Args:
        project (str): The project name.

    Returns:
        str: JSON formatted list of tasks.

    Example:
        >>> await jira_list_tasks("my-project")
    """
    logger.info(f"Listing tasks in project '{project}'")

    try:
        if not project or project.strip() == "":
            error_msg = "Project name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if project not in MemoryDB["jira"]:
            error_msg = f"Project '{project}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        proj = MemoryDB["jira"][project]

        if not proj.Tasks:
            return f"No tasks found in project '{project}'"

        # Format task list
        tasks_info = []
        for task_id, task in proj.Tasks.items():
            tasks_info.append(
                {
                    "Id": task.Id,
                    "Title": task.Title,
                    "Status": task.Status,
                    "Username": task.Username,
                    "Branch": task.Branch,
                }
            )

        logger.info(f"Listed {len(tasks_info)} tasks from project '{project}'")
        return json.dumps(tasks_info, indent=2)

    except Exception as e:
        error_msg = f"Error listing tasks: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def jira_update_task_status(
    project: str, task_id: str, status: str, context_id: str = "default"
) -> str:
    """
    Updates the status of a task.

    Args:
        project (str): The project name.
        task_id (str): The task ID.
        status (str): The new status (backlog, in_progress, done, rejected, blocked).
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await jira_update_task_status("my-project", "MY-PROJECT-1", "in_progress")
    """
    logger.info(
        f"Updating task '{task_id}' status to '{status}' in project '{project}'"
    )

    try:
        if not project or project.strip() == "":
            error_msg = "Project name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not task_id or task_id.strip() == "":
            error_msg = "Task ID is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not status or status.strip() == "":
            error_msg = "Status is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        valid_statuses = ["backlog", "in_progress", "done", "rejected", "blocked"]
        if status not in valid_statuses:
            error_msg = f"Invalid status '{status}'. Valid statuses are: {', '.join(valid_statuses)}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if project not in MemoryDB["jira"]:
            error_msg = f"Project '{project}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        proj = MemoryDB["jira"][project]

        if task_id not in proj.Tasks:
            error_msg = f"Task '{task_id}' not found in project '{project}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        task = proj.Tasks[task_id]
        old_status = task.Status
        task.Status = status

        save_memorydb_to_disk(context_id)
        logger.info(
            f"Updated task '{task_id}' status from '{old_status}' to '{status}' in project '{project}'"
        )
        return f"Successfully updated task '{task_id}' status from '{old_status}' to '{status}'"

    except Exception as e:
        error_msg = f"Error updating task status: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def jira_update_task(
    project: str,
    task_id: str,
    title: str = None,
    description: str = None,
    context_id: str = "default",
) -> str:
    """
    Updates the title and/or description of a task.

    Args:
        project (str): The project name.
        task_id (str): The task ID.
        title (str, optional): The new title. If None, title is not updated.
        description (str, optional): The new description. If None, description is not updated.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await jira_update_task("my-project", "MY-PROJECT-1", title="New title")
        >>> await jira_update_task("my-project", "MY-PROJECT-1", description="New description")
        >>> await jira_update_task("my-project", "MY-PROJECT-1", title="New title", description="New description")
    """
    logger.info(f"Updating task '{task_id}' in project '{project}'")

    try:
        if not project or project.strip() == "":
            error_msg = "Project name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not task_id or task_id.strip() == "":
            error_msg = "Task ID is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if title is None and description is None:
            error_msg = "At least one of title or description must be provided"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if project not in MemoryDB["jira"]:
            error_msg = f"Project '{project}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        proj = MemoryDB["jira"][project]

        if task_id not in proj.Tasks:
            error_msg = f"Task '{task_id}' not found in project '{project}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

        task = proj.Tasks[task_id]
        updates = []

        if title is not None:
            old_title = task.Title
            task.Title = title
            updates.append(f"title from '{old_title}' to '{title}'")
            logger.info(f"Updated task '{task_id}' title to '{title}'")

        if description is not None:
            task.Description = description
            updates.append("description")
            logger.info(f"Updated task '{task_id}' description")

        save_memorydb_to_disk(context_id)
        update_msg = " and ".join(updates)
        logger.info(f"Updated task '{task_id}' {update_msg} in project '{project}'")
        return f"Successfully updated task '{task_id}' {update_msg}"

    except Exception as e:
        error_msg = f"Error updating task: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


async def jira_link_project_to_repository(
    project: str, repository: str, context_id: str = "default"
) -> str:
    """
    Links a Jira project to a GitHub repository.

    Args:
        project (str): The project name.
        repository (str): The repository name.
        context_id (str, optional): Context identifier for organizing operations. Defaults to "default".

    Returns:
        str: The result of the command execution.

    Example:
        >>> await jira_link_project_to_repository("my-project", "my-repo")
    """
    logger.info(f"Linking project '{project}' to repository '{repository}'")

    try:
        if not project or project.strip() == "":
            error_msg = "Project name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not repository or repository.strip() == "":
            error_msg = "Repository name is required"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if project not in MemoryDB["jira"]:
            error_msg = f"Project '{project}' not found"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Optional: Check if repository exists in GitHub
        if repository not in MemoryDB.get("github", {}):
            logger.warning(
                f"Repository '{repository}' not found in GitHub. Linking anyway."
            )

        proj = MemoryDB["jira"][project]
        old_repo = proj.GithubRepository
        proj.GithubRepository = repository

        save_memorydb_to_disk(context_id)

        if old_repo:
            logger.info(
                f"Updated project '{project}' repository from '{old_repo}' to '{repository}'"
            )
            return f"Successfully updated project '{project}' repository from '{old_repo}' to '{repository}'"
        else:
            logger.info(f"Linked project '{project}' to repository '{repository}'")
            return (
                f"Successfully linked project '{project}' to repository '{repository}'"
            )

    except Exception as e:
        error_msg = f"Error linking project to repository: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"

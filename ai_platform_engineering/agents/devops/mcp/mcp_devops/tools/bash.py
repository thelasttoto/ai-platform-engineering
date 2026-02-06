# Copyright 2025 CNOE
# SPDX-License-Identifier: Apache-2.0

"""Bash script execution tool"""


async def run_bash_script(script: str, working_directory: str = ".") -> str:
    """
    A general-purpose tool for executing shell commands, essential for custom automation tasks.

    Args:
        script (str): The bash script or command to execute.
        working_directory (str, optional): The directory where the script should be executed. Defaults to ".".

    Returns:
        str: The output of the script execution.

    Example:
        >>> await run_bash_script("ls -la", "/tmp")
        "To be implemented"
    """
    return "To be implemented"

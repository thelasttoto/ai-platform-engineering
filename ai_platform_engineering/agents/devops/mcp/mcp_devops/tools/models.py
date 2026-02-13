# Copyright CNOE Contributors (https://cnoe.io)
# SPDX-License-Identifier: Apache-2.0

from typing import List

from pydantic import BaseModel
from pydantic.fields import Field


class KubeResource(BaseModel):
    """
    A Pydantic model representing a Kubernetes resource along with associated metadata.

    Attributes:
    - Name (str): The name of the Kubernetes resource.
    - Type (str): The type of the Kubernetes resource.
    """

    Name: str = Field(description="The name of the Kubernetes resource.")
    Type: str = Field(description="The type of the Kubernetes resource.")


class KubeResourceList(BaseModel):
    """A Pydantic model representing a list of Kubernetes resources."""

    Date: str = Field(
        description="The date and time when the resources were retrieved."
    )
    Resources: list[KubeResource] = Field(description="A list of Kubernetes resources.")

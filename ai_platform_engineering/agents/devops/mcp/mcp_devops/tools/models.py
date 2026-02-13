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
    Metadata: dict = Field(description="Additional metadata about the Kubernetes resource.")
    Parameters: dict = Field(description="Specific parameters of the Kubernetes resource.")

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
    Metadata: dict = Field(description="Additional metadata about the Kubernetes namespace.")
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
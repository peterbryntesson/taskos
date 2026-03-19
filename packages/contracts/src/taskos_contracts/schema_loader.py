"""Schema loading and JSON Schema validation utilities."""

from __future__ import annotations

import json
from importlib.resources import files
from importlib.resources.abc import Traversable
from typing import Any

import jsonschema


def _schema_root() -> Traversable:
    """Return the packaged schema resource directory."""
    return files("taskos_contracts.schemas")


def load_schema(schema_name: str) -> dict[str, Any]:
    """Load a JSON Schema file by name from packaged schema resources.

    Args:
        schema_name: Filename of the schema (e.g., 'task-contract.schema.json').

    Returns:
        Parsed JSON Schema as a dictionary.
    """
    schema_path = _schema_root().joinpath(schema_name)
    with schema_path.open(encoding="utf-8") as f:
        return json.load(f)


def validate_instance(instance: dict[str, Any], schema_name: str) -> None:
    """Validate a JSON instance against a named schema.

    Args:
        instance: The JSON data to validate.
        schema_name: Filename of the schema to validate against.

    Raises:
        jsonschema.ValidationError: When the instance does not conform to the schema.
    """
    schema = load_schema(schema_name)
    jsonschema.validate(instance=instance, schema=schema)


def list_schemas() -> list[str]:
    """Return all available schema filenames."""
    return sorted(resource.name for resource in _schema_root().iterdir() if resource.name.endswith(".schema.json"))

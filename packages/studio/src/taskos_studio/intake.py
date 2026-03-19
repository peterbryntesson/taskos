"""Task intake and draft contract generation."""

from __future__ import annotations

from taskos_contracts.models.contract import TaskContract

from taskos_studio.templates import TEMPLATE_REGISTRY, list_task_types


def intake(task_brief: str, *, task_type: str | None = None) -> TaskContract:
    """Accept a plain-English task brief and return a draft TaskContract.

    Args:
        task_brief: Plain-English description of the task.
        task_type: Optional task type hint (e.g., "workflow-hardening").
            When provided, uses the matching template. When omitted,
            raises ValueError (LLM-inferred type selection is a future slice).

    Returns:
        A draft TaskContract instance populated from the matching template.

    Raises:
        ValueError: If task_type is not provided or not recognized.
    """
    if task_type is None:
        available = list_task_types()
        raise ValueError(
            f"task_type is required for template-based intake. Available types: {available}. "
            "LLM-assisted type inference is a future slice."
        )

    template_fn = TEMPLATE_REGISTRY.get(task_type)
    if template_fn is None:
        available = list_task_types()
        raise ValueError(f"Unknown task_type '{task_type}'. Available types: {available}")

    contract = template_fn(task_brief)

    # Override the task_brief from the template with the user-provided one
    contract.inputs.task_brief = task_brief

    return contract

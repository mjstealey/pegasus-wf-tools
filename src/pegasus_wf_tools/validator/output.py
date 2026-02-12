"""Output formatters for validation results."""

from __future__ import annotations

import json

from pegasus_wf_tools.models.results import Severity, ValidationResult


def format_text(result: ValidationResult, verbose: bool = False) -> str:
    """Format validation result as human-readable text."""
    lines: list[str] = []

    # Header
    status = "VALID" if result.valid else "INVALID"
    lines.append(f"Workflow: {result.workflow_name}")
    lines.append(f"Status: {status}")
    lines.append(f"Files checked: {len(result.files_checked)}")
    lines.append("")

    # Summary
    lines.append(
        f"Errors: {result.error_count}  "
        f"Warnings: {result.warning_count}  "
        f"Info: {len(result.info)}"
    )

    if not result.diagnostics:
        lines.append("")
        lines.append("No issues found.")
        return "\n".join(lines)

    lines.append("")

    # Show errors first, then warnings, then info (if verbose)
    for severity in (Severity.ERROR, Severity.WARNING, Severity.INFO):
        items = [d for d in result.diagnostics if d.severity == severity]
        if not items:
            continue
        if severity == Severity.INFO and not verbose:
            continue

        lines.append(f"--- {severity.value.upper()} ---")
        for d in items:
            prefix = f"[{d.rule}]"
            location = ""
            if d.file:
                location = f" ({d.file}"
                if d.path:
                    location += f":{d.path}"
                location += ")"
            lines.append(f"  {prefix}{location}: {d.message}")
            if d.suggestion and verbose:
                lines.append(f"    -> {d.suggestion}")
        lines.append("")

    return "\n".join(lines)


def format_json(result: ValidationResult) -> str:
    """Format validation result as JSON."""
    return json.dumps(result.to_dict(), indent=2)

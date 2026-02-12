"""Provenance report (stubbed for v1)."""

from __future__ import annotations

from pegasus_wf_tools.models.workflow import Workflow
from pegasus_wf_tools.models.trust import TrustProfile


def generate_provenance_report(
    workflow: Workflow,
    trust_profile: TrustProfile | None = None,
) -> str:
    """Generate a provenance report for the workflow.

    Stubbed in v1 — returns minimal information about workflow origin.
    """
    lines: list[str] = []
    lines.append("## Provenance Report")
    lines.append("")

    # Extract source hints from metadata
    meta = workflow.metadata
    x_pegasus = meta.get("x-pegasus", {})
    api_lang = x_pegasus.get("apiLang", "unknown")
    created_by = x_pegasus.get("createdBy", "unknown")
    created_on = x_pegasus.get("createdOn", "unknown")

    lines.append(f"- **Created by**: {created_by}")
    lines.append(f"- **Created on**: {created_on}")
    lines.append(f"- **API language**: {api_lang}")

    if trust_profile:
        lines.append(f"- **Trust profile**: {trust_profile.name}")
        lines.append("")
        lines.append("*Trust enforcement is stubbed in v1. "
                      "Active policy checks will be available in v2.*")
    else:
        lines.append("")
        lines.append("*No trust profile specified. Run with `--trust-profile` to enable trust checks.*")

    lines.append("")
    return "\n".join(lines)

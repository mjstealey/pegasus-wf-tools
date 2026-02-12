"""HTML/SVG rendering helpers for Jupyter display."""

from __future__ import annotations

from pegasus_wf_tools.models.results import Severity, ValidationResult, ExplanationResult


def validation_result_to_html(result: ValidationResult) -> str:
    """Render a ValidationResult as an HTML table."""
    status_color = "#28a745" if result.valid else "#dc3545"
    status_text = "VALID" if result.valid else "INVALID"

    rows = []
    rows.append("<div style='font-family: sans-serif;'>")
    rows.append(
        f"<h3>Workflow: {result.workflow_name} "
        f"<span style='color: {status_color};'>[{status_text}]</span></h3>"
    )
    rows.append(
        f"<p>Files checked: {len(result.files_checked)} | "
        f"Errors: {result.error_count} | "
        f"Warnings: {result.warning_count} | "
        f"Info: {len(result.info)}</p>"
    )

    if result.diagnostics:
        rows.append("<table style='border-collapse: collapse; width: 100%;'>")
        rows.append(
            "<tr style='background: #f0f0f0;'>"
            "<th style='padding: 6px; border: 1px solid #ddd;'>Severity</th>"
            "<th style='padding: 6px; border: 1px solid #ddd;'>Rule</th>"
            "<th style='padding: 6px; border: 1px solid #ddd;'>Message</th>"
            "<th style='padding: 6px; border: 1px solid #ddd;'>Location</th>"
            "</tr>"
        )
        for d in result.diagnostics:
            color = _severity_color(d.severity)
            location = ""
            if d.file:
                location = d.file
                if d.path:
                    location += f":{d.path}"
            rows.append(
                f"<tr>"
                f"<td style='padding: 6px; border: 1px solid #ddd; color: {color};'>"
                f"{d.severity.value.upper()}</td>"
                f"<td style='padding: 6px; border: 1px solid #ddd;'>{d.rule}</td>"
                f"<td style='padding: 6px; border: 1px solid #ddd;'>{d.message}</td>"
                f"<td style='padding: 6px; border: 1px solid #ddd;'>{location}</td>"
                f"</tr>"
            )
        rows.append("</table>")
    else:
        rows.append("<p style='color: #28a745;'>No issues found.</p>")

    rows.append("</div>")
    return "\n".join(rows)


def explanation_result_to_html(result: ExplanationResult) -> str:
    """Render an ExplanationResult as HTML with embedded narrative."""
    rows = []
    rows.append("<div style='font-family: sans-serif;'>")
    rows.append(f"<h3>Workflow: {result.workflow_name}</h3>")

    # Stats table
    if result.stats:
        rows.append("<table style='border-collapse: collapse;'>")
        for key, val in result.stats.items():
            rows.append(
                f"<tr>"
                f"<td style='padding: 4px 12px; font-weight: bold;'>{key}</td>"
                f"<td style='padding: 4px 12px;'>{val}</td>"
                f"</tr>"
            )
        rows.append("</table>")

    # Narrative as pre-formatted markdown
    if result.narrative:
        rows.append("<details open><summary><b>Narrative</b></summary>")
        rows.append(f"<pre style='white-space: pre-wrap;'>{result.narrative}</pre>")
        rows.append("</details>")

    # ASCII DAG
    if result.ascii_dag:
        rows.append("<details><summary><b>ASCII DAG</b></summary>")
        rows.append(f"<pre>{result.ascii_dag}</pre>")
        rows.append("</details>")

    # DOT graph
    if result.dot_graph:
        rows.append("<details><summary><b>DOT Graph</b></summary>")
        rows.append(f"<pre>{result.dot_graph}</pre>")
        rows.append("</details>")

    rows.append("</div>")
    return "\n".join(rows)


def _severity_color(severity: Severity) -> str:
    return {
        Severity.ERROR: "#dc3545",
        Severity.WARNING: "#ffc107",
        Severity.INFO: "#17a2b8",
    }.get(severity, "#000")

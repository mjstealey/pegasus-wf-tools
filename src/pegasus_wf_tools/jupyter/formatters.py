"""IPython display formatter registration."""

from __future__ import annotations


def register_formatters() -> None:
    """Register HTML formatters for ValidationResult and ExplanationResult in IPython."""
    try:
        from IPython import get_ipython
        shell = get_ipython()
        if shell is None:
            return

        from pegasus_wf_tools.models.results import ValidationResult, ExplanationResult
        from pegasus_wf_tools.jupyter.display import (
            validation_result_to_html,
            explanation_result_to_html,
        )

        html_formatter = shell.display_formatter.formatters["text/html"]
        html_formatter.for_type(ValidationResult, lambda obj: validation_result_to_html(obj))
        html_formatter.for_type(ExplanationResult, lambda obj: explanation_result_to_html(obj))
    except ImportError:
        pass


# Add _repr_html_ methods to result classes for automatic Jupyter display
def _patch_repr_html() -> None:
    """Patch result classes with _repr_html_ methods."""
    from pegasus_wf_tools.models.results import ValidationResult, ExplanationResult
    from pegasus_wf_tools.jupyter.display import (
        validation_result_to_html,
        explanation_result_to_html,
    )

    if not hasattr(ValidationResult, "_repr_html_"):
        setattr(ValidationResult, "_repr_html_", lambda self: validation_result_to_html(self))

    if not hasattr(ExplanationResult, "_repr_html_"):
        setattr(ExplanationResult, "_repr_html_", lambda self: explanation_result_to_html(self))


_patch_repr_html()

"""Validation and explanation tools for Pegasus WMS workflows."""

__version__ = "0.1.0"


def validate(source, *, tc=None, rc=None, sc=None, trust_profile=None, verbose=False):
    """Validate a Pegasus workflow.

    Args:
        source: A directory path, dict of file paths, or Pegasus API objects.
        tc: Optional path to transformations catalog.
        rc: Optional path to replica catalog.
        sc: Optional path to site catalog.
        trust_profile: Optional path to trust profile YAML.
        verbose: Enable verbose output.

    Returns:
        ValidationResult with diagnostics.
    """
    from pegasus_wf_tools.validator import validate as _validate

    return _validate(
        source, tc=tc, rc=rc, sc=sc, trust_profile=trust_profile, verbose=verbose
    )


def explain(source, *, tc=None, rc=None, sc=None, trust_profile=None, verbose=False):
    """Explain a Pegasus workflow.

    Args:
        source: A directory path, dict of file paths, or Pegasus API objects.
        tc: Optional path to transformations catalog.
        rc: Optional path to replica catalog.
        sc: Optional path to site catalog.
        trust_profile: Optional path to trust profile YAML.
        verbose: Enable verbose output.

    Returns:
        ExplanationResult with narrative, visuals, and analysis.
    """
    from pegasus_wf_tools.explainer import explain as _explain

    return _explain(
        source, tc=tc, rc=rc, sc=sc, trust_profile=trust_profile, verbose=verbose
    )

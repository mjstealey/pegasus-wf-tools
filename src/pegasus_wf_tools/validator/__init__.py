"""Validation engine."""


def validate(source, *, tc=None, rc=None, sc=None, trust_profile=None, verbose=False):
    """Top-level validate function — delegates to the engine."""
    from pegasus_wf_tools.validator.engine import ValidationEngine

    engine = ValidationEngine()
    return engine.validate(source, tc=tc, rc=rc, sc=sc, trust_profile=trust_profile, verbose=verbose)

"""Explanation engine."""


def explain(source, *, tc=None, rc=None, sc=None, trust_profile=None, verbose=False):
    """Top-level explain function — delegates to the engine."""
    from pegasus_wf_tools.explainer.engine import ExplanationEngine

    engine = ExplanationEngine()
    return engine.explain(source, tc=tc, rc=rc, sc=sc, trust_profile=trust_profile, verbose=verbose)

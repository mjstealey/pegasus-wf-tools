"""Jupyter rich display integration."""

from __future__ import annotations


def is_jupyter() -> bool:
    """Detect if running in a Jupyter environment."""
    try:
        from IPython import get_ipython
        shell = get_ipython()
        if shell is None:
            return False
        return shell.__class__.__name__ in ("ZMQInteractiveShell", "TerminalInteractiveShell")
    except ImportError:
        return False

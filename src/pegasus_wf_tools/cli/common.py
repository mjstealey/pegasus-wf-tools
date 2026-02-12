"""Shared CLI options and output helpers."""

from __future__ import annotations

import click


def source_argument(fn):
    """Common SOURCE argument for both CLI commands."""
    return click.argument("source", type=click.Path(exists=True))(fn)


def catalog_options(fn):
    """Common catalog file options."""
    fn = click.option("--tc", type=click.Path(exists=True), default=None,
                       help="Path to transformation catalog (transformations.yml)")(fn)
    fn = click.option("--rc", type=click.Path(exists=True), default=None,
                       help="Path to replica catalog (replicas.yml)")(fn)
    fn = click.option("--sc", type=click.Path(exists=True), default=None,
                       help="Path to site catalog (sites.yml)")(fn)
    return fn


def common_options(fn):
    """Common output options."""
    fn = click.option("--json", "output_json", is_flag=True, default=False,
                       help="Output in JSON format")(fn)
    fn = click.option("--trust-profile", type=click.Path(exists=True), default=None,
                       help="Path to trust profile YAML")(fn)
    fn = click.option("-v", "--verbose", is_flag=True, default=False,
                       help="Enable verbose output")(fn)
    return fn

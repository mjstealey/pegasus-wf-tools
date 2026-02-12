"""pegasus-validator CLI command."""

from __future__ import annotations

import sys

import click

from pegasus_wf_tools.cli.common import source_argument, catalog_options, common_options


@click.command(name="pegasus-validator")
@source_argument
@catalog_options
@common_options
def main(source: str, tc: str | None, rc: str | None, sc: str | None,
         output_json: bool, trust_profile: str | None, verbose: bool) -> None:
    """Validate a Pegasus WMS workflow.

    SOURCE is a directory containing workflow files, or a path to workflow.yml.
    """
    from pegasus_wf_tools.validator.engine import ValidationEngine
    from pegasus_wf_tools.validator.output import format_text, format_json

    engine = ValidationEngine()
    result = engine.validate(
        source, tc=tc, rc=rc, sc=sc, trust_profile=trust_profile, verbose=verbose
    )

    if output_json:
        click.echo(format_json(result))
    else:
        click.echo(format_text(result, verbose=verbose))

    if not result.valid:
        sys.exit(1)


if __name__ == "__main__":
    main()

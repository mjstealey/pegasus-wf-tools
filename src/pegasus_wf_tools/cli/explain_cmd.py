"""pegasus-explainer CLI command."""

from __future__ import annotations

import click

from pegasus_wf_tools.cli.common import source_argument, catalog_options, common_options


@click.command(name="pegasus-explainer")
@source_argument
@catalog_options
@common_options
@click.option("--dot", "output_dot", is_flag=True, default=False,
              help="Output DOT graph only")
@click.option("--dot-data", "output_dot_data", is_flag=True, default=False,
              help="Output DOT graph with files as distinct data-flow nodes")
@click.option("--ascii", "output_ascii", is_flag=True, default=False,
              help="Output ASCII DAG only")
def main(source: str, tc: str | None, rc: str | None, sc: str | None,
         output_json: bool, trust_profile: str | None, verbose: bool,
         output_dot: bool, output_dot_data: bool, output_ascii: bool) -> None:
    """Explain a Pegasus WMS workflow.

    SOURCE is a directory containing workflow files, or a path to workflow.yml.
    """
    import json

    from pegasus_wf_tools.explainer.engine import ExplanationEngine

    engine = ExplanationEngine()
    result = engine.explain(
        source, tc=tc, rc=rc, sc=sc, trust_profile=trust_profile, verbose=verbose
    )

    if output_json:
        click.echo(json.dumps(result.to_dict(), indent=2))
    elif output_dot:
        click.echo(result.dot_graph)
    elif output_dot_data:
        click.echo(result.dot_dataflow)
    elif output_ascii:
        click.echo(result.ascii_dag)
    else:
        # Full narrative output
        click.echo(result.narrative)
        click.echo()
        click.echo(result.shape_analysis)
        click.echo()
        click.echo(result.file_lineage)
        click.echo()
        click.echo(result.provenance_report)


if __name__ == "__main__":
    main()

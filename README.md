# pegasus-wf-tools

Validation and explanation tools for [Pegasus WMS](https://pegasus.isi.edu/) workflows (v5.0+).

## Installation

```bash
# From source
uv pip install -e .

# With Jupyter support
uv pip install -e ".[jupyter]"

# With Pegasus API integration
uv pip install -e ".[pegasus]"
```

## CLI Tools

### pegasus-validator

Validate a Pegasus workflow against JSON Schema and structural rules.

```bash
# Validate a directory containing workflow files
pegasus-validator /path/to/workflow/

# Validate with explicit catalog paths
pegasus-validator /path/to/workflow/ --tc transformations.yml --rc replicas.yml --sc sites.yml

# JSON output
pegasus-validator /path/to/workflow/ --json

# Verbose (includes info-level diagnostics)
pegasus-validator /path/to/workflow/ -v

# With trust profile
pegasus-validator /path/to/workflow/ --trust-profile trust.yml
```

**Validation checks:**
- JSON Schema compliance (workflow, transformation, replica, site catalogs)
- Cross-catalog consistency (transformations, replicas, sites, containers)
- DAG structure (cycles, orphan references, duplicate IDs)
- Data flow (unresolved inputs, dead outputs, duplicate outputs)
- Trust policies (stubbed for v2)

### pegasus-explainer

Generate human-readable explanations of a workflow.

```bash
# Full narrative explanation
pegasus-explainer /path/to/workflow/

# DOT graph — job dependency view (for Graphviz)
pegasus-explainer /path/to/workflow/ --dot

# DOT graph — data flow view with file nodes (for Graphviz)
pegasus-explainer /path/to/workflow/ --dot-data

# Render either DOT view as PNG
pegasus-explainer /path/to/workflow/ --dot-data | dot -Tpng -o workflow-dataflow.png

# ASCII DAG visualization
pegasus-explainer /path/to/workflow/ --ascii

# JSON output
pegasus-explainer /path/to/workflow/ --json
```

**DOT output modes:**

| Flag | Description |
|------|-------------|
| `--dot` | Job dependency graph — shows processing nodes (boxes) with edges representing parent/child dependencies |
| `--dot-data` | Data flow graph — shows processing nodes (boxes) and file nodes (ellipses) with directed edges tracing data movement through the workflow |

The `--dot-data` view color-codes file nodes by role:

| Color | Role |
|-------|------|
| Green | Workflow input files (not produced by any job) |
| Yellow | Workflow output files (staged out) |
| Lavender | Intermediate files (passed between jobs) |

## Python API

```python
from pegasus_wf_tools import validate, explain

# Validate from a directory
result = validate("/path/to/workflow/")
print(result.valid)        # True/False
print(result.error_count)  # Number of errors

# Explain from a directory
explanation = explain("/path/to/workflow/")
print(explanation.narrative)      # Markdown narrative
print(explanation.ascii_dag)      # ASCII visualization
print(explanation.dot_graph)      # Graphviz DOT (job dependencies)
print(explanation.dot_dataflow)   # Graphviz DOT (data flow with file nodes)
print(explanation.shape_analysis) # Shape analysis

# Validate from dicts
result = validate(workflow_data, tc=tc_data, rc=rc_data, sc=sc_data)
```

## Workflow File Discovery

When given a directory, both tools auto-discover standard Pegasus files:

| File | Alternatives | Required |
|------|-------------|----------|
| `workflow.yml` | `workflow.yaml` | Yes |
| `transformations.yml` | `transformations.yaml`, `tc.yml` | No |
| `replicas.yml` | `replicas.yaml`, `rc.yml` | No |
| `sites.yml` | `sites.yaml`, `sc.yml` | No |

Missing catalogs produce warnings, not errors. Only `workflow.yml` is required.

## Development

```bash
# Install with dev dependencies
uv sync --group dev

# Run tests
uv run pytest

# Run tests with coverage
uv run pytest --cov=pegasus_wf_tools

# Type checking
uv run mypy src/

# Linting
uv run ruff check src/
```

## Architecture

The package is organized into layers:

- **models/**: Internal dataclasses independent of the Pegasus API
- **schemas/**: Bundled Pegasus v5.0 JSON Schema files
- **parsing/**: YAML loading, directory discovery, model hydration
- **dag/**: DAG construction, analysis, and aggregation
- **validator/**: Rule-based validation engine
- **explainer/**: Narrative, visual, shape, and lineage generation
- **cli/**: Click-based CLI entry points
- **jupyter/**: Rich display integration for Jupyter notebooks

## License

Apache-2.0

## Authors

Michael J. Stealey (michael.j.stealey@gmail.com)

Built with the assistance of Claude
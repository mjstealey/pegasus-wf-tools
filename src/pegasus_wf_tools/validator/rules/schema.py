"""JSON Schema validation rule."""

from __future__ import annotations

from typing import Any

import jsonschema
from referencing import Registry, Resource

from pegasus_wf_tools.models.dag import DAG
from pegasus_wf_tools.models.results import DiagnosticItem, Severity
from pegasus_wf_tools.models.trust import TrustProfile
from pegasus_wf_tools.parsing.resolver import ResolvedInput
from pegasus_wf_tools.schemas import load_all_schemas
from pegasus_wf_tools.validator.rules import ValidationRule


def _build_registry(schemas: dict[str, dict[str, Any]]) -> Registry:
    """Build a referencing.Registry for cross-file $ref resolution."""
    resources: list[tuple[str, Resource]] = []
    # Map schema filenames to their URIs for $ref resolution
    uri_map = {
        "common": "common.yml",
        "wf": "wf-5.0.yml",
        "tc": "tc-5.0.yml",
        "rc": "rc-5.0.yml",
        "sc": "sc-5.0.yml",
    }
    for name, schema in schemas.items():
        uri = uri_map[name]
        resource = Resource.from_contents(schema)
        resources.append((uri, resource))
    return Registry().with_resources(resources)


class SchemaValidationRule(ValidationRule):
    name = "schema"
    description = "Validate YAML files against Pegasus JSON Schema"

    def check(
        self,
        resolved: ResolvedInput,
        dag: DAG | None = None,
        trust_profile: TrustProfile | None = None,
    ) -> list[DiagnosticItem]:
        diagnostics: list[DiagnosticItem] = []
        schemas = load_all_schemas()
        registry = _build_registry(schemas)

        # Validate workflow
        if "workflow" in resolved.raw_data:
            diagnostics.extend(
                self._validate_one(resolved.raw_data["workflow"], schemas["wf"], registry, "workflow")
            )

        # Validate TC (standalone schema requires pegasus version)
        if "tc" in resolved.raw_data:
            diagnostics.extend(
                self._validate_one(
                    resolved.raw_data["tc"],
                    schemas["tc"],
                    registry,
                    "transformations",
                )
            )

        # Validate RC
        if "rc" in resolved.raw_data:
            diagnostics.extend(
                self._validate_one(
                    resolved.raw_data["rc"], schemas["rc"], registry, "replicas"
                )
            )

        # Validate SC
        if "sc" in resolved.raw_data:
            diagnostics.extend(
                self._validate_one(
                    resolved.raw_data["sc"], schemas["sc"], registry, "sites"
                )
            )

        return diagnostics

    def _validate_one(
        self,
        data: dict[str, Any],
        schema: dict[str, Any],
        registry: Registry,
        file_label: str,
    ) -> list[DiagnosticItem]:
        diagnostics: list[DiagnosticItem] = []
        validator = jsonschema.Draft7Validator(schema, registry=registry)
        for error in validator.iter_errors(data):
            path = ".".join(str(p) for p in error.absolute_path) or "(root)"
            diagnostics.append(
                DiagnosticItem(
                    rule="schema",
                    severity=Severity.ERROR,
                    message=error.message,
                    file=file_label,
                    path=path,
                )
            )
        return diagnostics

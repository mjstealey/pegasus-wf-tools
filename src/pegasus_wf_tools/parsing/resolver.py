"""Input resolution: directory, explicit files, or API objects."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pegasus_wf_tools.models.workflow import Workflow
from pegasus_wf_tools.models.catalog import (
    ReplicaCatalog,
    SiteCatalog,
    TransformationCatalog,
)
from pegasus_wf_tools.parsing.loader import discover_files, load_yaml
from pegasus_wf_tools.parsing.hydrator import (
    hydrate_replica_catalog,
    hydrate_site_catalog,
    hydrate_transformation_catalog,
    hydrate_workflow,
)


@dataclass
class ResolvedInput:
    """Fully resolved workflow input with all available catalogs."""

    workflow: Workflow
    tc: TransformationCatalog | None = None
    rc: ReplicaCatalog | None = None
    sc: SiteCatalog | None = None
    raw_data: dict[str, dict[str, Any]] = field(default_factory=dict)
    files_loaded: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class InputResolver:
    """Resolves workflow input from various sources."""

    @staticmethod
    def from_directory(
        directory: str | Path,
        *,
        tc_path: str | Path | None = None,
        rc_path: str | Path | None = None,
        sc_path: str | Path | None = None,
    ) -> ResolvedInput:
        """Mode 1: Load from a directory with auto-discovery.

        Explicit paths override auto-discovered files.
        """
        discovered = discover_files(directory)
        wf_path = discovered["workflow"]
        if wf_path is None:
            raise FileNotFoundError(
                f"No workflow.yml found in {directory}. "
                f"Looked for: workflow.yml, workflow.yaml"
            )

        # Override with explicit paths
        tc_file = Path(tc_path) if tc_path else discovered["tc"]
        rc_file = Path(rc_path) if rc_path else discovered["rc"]
        sc_file = Path(sc_path) if sc_path else discovered["sc"]

        return InputResolver._load_files(wf_path, tc_file, rc_file, sc_file)

    @staticmethod
    def from_files(
        workflow_path: str | Path,
        *,
        tc_path: str | Path | None = None,
        rc_path: str | Path | None = None,
        sc_path: str | Path | None = None,
    ) -> ResolvedInput:
        """Mode 2: Load from explicit file paths."""
        wf_path = Path(workflow_path)
        if not wf_path.exists():
            raise FileNotFoundError(f"Workflow file not found: {wf_path}")

        tc_file = Path(tc_path) if tc_path else None
        rc_file = Path(rc_path) if rc_path else None
        sc_file = Path(sc_path) if sc_path else None

        return InputResolver._load_files(wf_path, tc_file, rc_file, sc_file)

    @staticmethod
    def from_dicts(
        workflow_data: dict[str, Any],
        *,
        tc_data: dict[str, Any] | None = None,
        rc_data: dict[str, Any] | None = None,
        sc_data: dict[str, Any] | None = None,
    ) -> ResolvedInput:
        """Load from raw dictionaries (useful for testing or API integration)."""
        workflow = hydrate_workflow(workflow_data)
        raw_data: dict[str, dict[str, Any]] = {"workflow": workflow_data}
        files_loaded: list[str] = []

        tc = None
        rc = None
        sc = None

        if tc_data:
            tc = hydrate_transformation_catalog(tc_data)
            raw_data["tc"] = tc_data
        if rc_data:
            rc = hydrate_replica_catalog(rc_data)
            raw_data["rc"] = rc_data
        if sc_data:
            sc = hydrate_site_catalog(sc_data)
            raw_data["sc"] = sc_data

        return ResolvedInput(
            workflow=workflow,
            tc=tc,
            rc=rc,
            sc=sc,
            raw_data=raw_data,
            files_loaded=files_loaded,
        )

    @staticmethod
    def from_api_objects(
        workflow_obj: Any,
        *,
        tc_obj: Any | None = None,
        rc_obj: Any | None = None,
        sc_obj: Any | None = None,
    ) -> ResolvedInput:
        """Mode 3: Load from Pegasus API objects."""
        from pegasus_wf_tools.parsing.pegasus_adapter import (
            convert_workflow,
            convert_tc,
            convert_rc,
            convert_sc,
        )

        workflow = convert_workflow(workflow_obj)
        tc = convert_tc(tc_obj) if tc_obj else None
        rc = convert_rc(rc_obj) if rc_obj else None
        sc = convert_sc(sc_obj) if sc_obj else None

        return ResolvedInput(
            workflow=workflow,
            tc=tc,
            rc=rc,
            sc=sc,
            files_loaded=[],
        )

    @staticmethod
    def _load_files(
        wf_path: Path,
        tc_path: Path | None,
        rc_path: Path | None,
        sc_path: Path | None,
    ) -> ResolvedInput:
        """Internal: load and hydrate from file paths."""
        files_loaded = []
        warnings = []
        raw_data: dict[str, dict[str, Any]] = {}

        # Workflow (required)
        wf_data = load_yaml(wf_path)
        workflow = hydrate_workflow(wf_data)
        raw_data["workflow"] = wf_data
        files_loaded.append(str(wf_path))

        # Check for inline catalogs in the workflow file
        tc = None
        rc = None
        sc = None

        if "transformationCatalog" in wf_data:
            tc = hydrate_transformation_catalog(wf_data["transformationCatalog"])
            raw_data["tc"] = wf_data["transformationCatalog"]
        if "replicaCatalog" in wf_data:
            rc = hydrate_replica_catalog(wf_data["replicaCatalog"])
            raw_data["rc"] = wf_data["replicaCatalog"]
        if "siteCatalog" in wf_data:
            sc = hydrate_site_catalog(wf_data["siteCatalog"])
            raw_data["sc"] = wf_data["siteCatalog"]

        # External catalogs (override inline)
        if tc_path:
            try:
                tc_data = load_yaml(tc_path)
                tc = hydrate_transformation_catalog(tc_data)
                raw_data["tc"] = tc_data
                files_loaded.append(str(tc_path))
            except FileNotFoundError:
                warnings.append(f"Transformation catalog not found: {tc_path}")
        elif tc is None:
            warnings.append("No transformation catalog provided")

        if rc_path:
            try:
                rc_data = load_yaml(rc_path)
                rc = hydrate_replica_catalog(rc_data)
                raw_data["rc"] = rc_data
                files_loaded.append(str(rc_path))
            except FileNotFoundError:
                warnings.append(f"Replica catalog not found: {rc_path}")
        elif rc is None:
            warnings.append("No replica catalog provided")

        if sc_path:
            try:
                sc_data = load_yaml(sc_path)
                sc = hydrate_site_catalog(sc_data)
                raw_data["sc"] = sc_data
                files_loaded.append(str(sc_path))
            except FileNotFoundError:
                warnings.append(f"Site catalog not found: {sc_path}")
        elif sc is None:
            warnings.append("No site catalog provided")

        return ResolvedInput(
            workflow=workflow,
            tc=tc,
            rc=rc,
            sc=sc,
            raw_data=raw_data,
            files_loaded=files_loaded,
            warnings=warnings,
        )

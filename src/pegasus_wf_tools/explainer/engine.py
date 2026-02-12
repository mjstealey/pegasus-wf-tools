"""Explanation engine: orchestrates all explanation components."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pegasus_wf_tools.models.results import ExplanationResult
from pegasus_wf_tools.models.trust import TrustProfile
from pegasus_wf_tools.parsing.resolver import InputResolver, ResolvedInput
from pegasus_wf_tools.dag.builder import build_dag
from pegasus_wf_tools.dag.analysis import analyze_dag
from pegasus_wf_tools.explainer.narrative import generate_narrative
from pegasus_wf_tools.explainer.visual import generate_dot, generate_dot_dataflow, generate_ascii
from pegasus_wf_tools.explainer.shape import generate_shape_analysis
from pegasus_wf_tools.explainer.lineage import generate_lineage
from pegasus_wf_tools.explainer.provenance import generate_provenance_report


class ExplanationEngine:
    """Orchestrates all explanation components."""

    def explain(
        self,
        source: str | Path | dict[str, Any] | Any,
        *,
        tc: str | Path | None = None,
        rc: str | Path | None = None,
        sc: str | Path | None = None,
        trust_profile: str | Path | TrustProfile | None = None,
        verbose: bool = False,
    ) -> ExplanationResult:
        """Generate a full explanation of the workflow."""
        resolved = self._resolve_input(source, tc=tc, rc=rc, sc=sc)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        tp = self._load_trust_profile(trust_profile)

        narrative = generate_narrative(
            resolved.workflow, dag, stats,
            tc=resolved.tc, rc=resolved.rc, sc=resolved.sc,
        )
        dot_graph = generate_dot(resolved.workflow, dag, stats)
        dot_dataflow = generate_dot_dataflow(resolved.workflow, dag, stats)
        ascii_dag = generate_ascii(resolved.workflow, dag, stats)
        shape_analysis = generate_shape_analysis(resolved.workflow, dag, stats)
        file_lineage = generate_lineage(resolved.workflow, dag)
        provenance = generate_provenance_report(resolved.workflow, trust_profile=tp)

        return ExplanationResult(
            workflow_name=resolved.workflow.name,
            narrative=narrative,
            dot_graph=dot_graph,
            dot_dataflow=dot_dataflow,
            ascii_dag=ascii_dag,
            shape_analysis=shape_analysis,
            file_lineage=file_lineage,
            provenance_report=provenance,
            stats={
                "num_nodes": stats.num_nodes,
                "num_edges": stats.num_edges,
                "num_roots": stats.num_roots,
                "num_leaves": stats.num_leaves,
                "max_depth": stats.max_depth,
                "num_levels": stats.num_levels,
                "max_parallelism": stats.max_parallelism,
                "shape": stats.shape,
                "has_cycles": stats.has_cycles,
            },
        )

    def _resolve_input(
        self,
        source: str | Path | dict[str, Any] | Any,
        *,
        tc: str | Path | None = None,
        rc: str | Path | None = None,
        sc: str | Path | None = None,
    ) -> ResolvedInput:
        if isinstance(source, (str, Path)):
            p = Path(source)
            if p.is_dir():
                return InputResolver.from_directory(p, tc_path=tc, rc_path=rc, sc_path=sc)
            else:
                return InputResolver.from_files(p, tc_path=tc, rc_path=rc, sc_path=sc)
        elif isinstance(source, dict):
            return InputResolver.from_dicts(
                source,
                tc_data=tc if isinstance(tc, dict) else None,
                rc_data=rc if isinstance(rc, dict) else None,
                sc_data=sc if isinstance(sc, dict) else None,
            )
        else:
            return InputResolver.from_api_objects(source, tc_obj=tc, rc_obj=rc, sc_obj=sc)

    def _load_trust_profile(
        self, trust_profile: str | Path | TrustProfile | None
    ) -> TrustProfile | None:
        if trust_profile is None:
            return None
        if isinstance(trust_profile, TrustProfile):
            return trust_profile
        return TrustProfile.from_yaml(str(trust_profile))

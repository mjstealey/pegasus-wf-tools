"""Tests for narrative generation."""

from pegasus_wf_tools.parsing.resolver import InputResolver
from pegasus_wf_tools.dag.builder import build_dag
from pegasus_wf_tools.dag.analysis import analyze_dag
from pegasus_wf_tools.explainer.narrative import generate_narrative


class TestNarrative:
    def test_diamond_narrative(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        narrative = generate_narrative(
            resolved.workflow, dag, stats,
            tc=resolved.tc, rc=resolved.rc, sc=resolved.sc,
        )
        assert "# Workflow: diamond" in narrative
        assert "**Shape**: diamond" in narrative
        assert "**Jobs**: 4" in narrative
        assert "preprocess" in narrative
        assert "findrange" in narrative
        assert "analyze" in narrative

    def test_diamond_has_sections(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        narrative = generate_narrative(
            resolved.workflow, dag, stats,
            tc=resolved.tc, rc=resolved.rc, sc=resolved.sc,
        )
        assert "## Jobs" in narrative or "## Job Groups" in narrative
        assert "## External Inputs" in narrative
        assert "## Final Outputs" in narrative
        assert "## Sites" in narrative

    def test_pipeline_narrative(self, pipeline_dir):
        resolved = InputResolver.from_directory(pipeline_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        narrative = generate_narrative(resolved.workflow, dag, stats)
        assert "pipeline" in narrative.lower()

    def test_minimal_narrative(self, minimal_dir):
        resolved = InputResolver.from_directory(minimal_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        narrative = generate_narrative(resolved.workflow, dag, stats)
        assert "# Workflow: minimal" in narrative

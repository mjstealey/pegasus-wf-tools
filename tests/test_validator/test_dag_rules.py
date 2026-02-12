"""Tests for DAG validation rules."""

from pegasus_wf_tools.validator.rules.dag_rules import DAGValidationRule
from pegasus_wf_tools.parsing.resolver import InputResolver
from pegasus_wf_tools.dag.builder import build_dag
from pegasus_wf_tools.models.results import Severity
from pegasus_wf_tools.models.workflow import FileRef, Job, JobDependency, Workflow


class TestDAGValidationRule:
    def test_diamond_valid(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        rule = DAGValidationRule()
        diagnostics = rule.check(resolved, dag=dag)
        errors = [d for d in diagnostics if d.severity == Severity.ERROR]
        assert len(errors) == 0

    def test_orphan_dependency_parent(self):
        """Parent ID in dependency doesn't match any job."""
        wf_data = {
            "pegasus": "5.0",
            "name": "test",
            "jobs": [
                {"type": "job", "name": "a", "id": "ID1", "arguments": [], "uses": []},
            ],
            "jobDependencies": [
                {"id": "GHOST", "children": ["ID1"]},
            ],
        }
        resolved = InputResolver.from_dicts(wf_data)
        dag = build_dag(resolved.workflow)
        rule = DAGValidationRule()
        diagnostics = rule.check(resolved, dag=dag)
        errors = [d for d in diagnostics if d.rule == "dag.no_orphans"]
        assert len(errors) == 1
        assert "GHOST" in errors[0].message

    def test_orphan_dependency_child(self):
        """Child ID in dependency doesn't match any job."""
        wf_data = {
            "pegasus": "5.0",
            "name": "test",
            "jobs": [
                {"type": "job", "name": "a", "id": "ID1", "arguments": [], "uses": []},
            ],
            "jobDependencies": [
                {"id": "ID1", "children": ["GHOST"]},
            ],
        }
        resolved = InputResolver.from_dicts(wf_data)
        dag = build_dag(resolved.workflow)
        rule = DAGValidationRule()
        diagnostics = rule.check(resolved, dag=dag)
        errors = [d for d in diagnostics if d.rule == "dag.no_orphans"]
        assert len(errors) == 1
        assert "GHOST" in errors[0].message

    def test_duplicate_job_ids(self):
        wf_data = {
            "pegasus": "5.0",
            "name": "test",
            "jobs": [
                {"type": "job", "name": "a", "id": "ID1", "arguments": [], "uses": []},
                {"type": "job", "name": "b", "id": "ID1", "arguments": [], "uses": []},
            ],
        }
        resolved = InputResolver.from_dicts(wf_data)
        dag = build_dag(resolved.workflow)
        rule = DAGValidationRule()
        diagnostics = rule.check(resolved, dag=dag)
        errors = [d for d in diagnostics if d.rule == "dag.unique_ids"]
        assert len(errors) == 1

    def test_implicit_dependency_info(self):
        """Data flow edge not backed by explicit dep should produce info."""
        wf_data = {
            "pegasus": "5.0",
            "name": "test",
            "jobs": [
                {
                    "type": "job", "name": "a", "id": "ID1",
                    "arguments": [],
                    "uses": [{"lfn": "data.txt", "type": "output"}],
                },
                {
                    "type": "job", "name": "b", "id": "ID2",
                    "arguments": [],
                    "uses": [{"lfn": "data.txt", "type": "input"}],
                },
            ],
            # No jobDependencies — the data flow edge is implicit
        }
        resolved = InputResolver.from_dicts(wf_data)
        dag = build_dag(resolved.workflow)
        rule = DAGValidationRule()
        diagnostics = rule.check(resolved, dag=dag)
        infos = [d for d in diagnostics if d.rule == "dag.implicit_dependency"]
        assert len(infos) == 1
        assert "data.txt" in infos[0].message

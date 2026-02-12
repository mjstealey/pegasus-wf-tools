"""Tests for data flow validation rules."""

from pegasus_wf_tools.validator.rules.dataflow import DataflowValidationRule
from pegasus_wf_tools.parsing.resolver import InputResolver
from pegasus_wf_tools.models.results import Severity


class TestDataflowValidationRule:
    def test_diamond_dataflow(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        rule = DataflowValidationRule()
        diagnostics = rule.check(resolved)
        # Diamond is well-formed, no unresolved inputs or duplicate outputs
        errors = [d for d in diagnostics if d.severity == Severity.ERROR]
        assert len(errors) == 0

    def test_unresolved_input(self):
        wf_data = {
            "pegasus": "5.0",
            "name": "test",
            "jobs": [
                {
                    "type": "job", "name": "a", "id": "ID1",
                    "arguments": [],
                    "uses": [{"lfn": "missing.txt", "type": "input"}],
                },
            ],
        }
        resolved = InputResolver.from_dicts(wf_data)
        rule = DataflowValidationRule()
        diagnostics = rule.check(resolved)
        warnings = [d for d in diagnostics if d.rule == "dataflow.unresolved_input"]
        assert len(warnings) == 1
        assert "missing.txt" in warnings[0].message

    def test_dead_output(self):
        wf_data = {
            "pegasus": "5.0",
            "name": "test",
            "jobs": [
                {
                    "type": "job", "name": "a", "id": "ID1",
                    "arguments": [],
                    "uses": [
                        {"lfn": "dead.txt", "type": "output", "stageOut": False, "registerReplica": False},
                    ],
                },
            ],
        }
        resolved = InputResolver.from_dicts(wf_data)
        rule = DataflowValidationRule()
        diagnostics = rule.check(resolved)
        infos = [d for d in diagnostics if d.rule == "dataflow.dead_output"]
        assert len(infos) == 1
        assert "dead.txt" in infos[0].message

    def test_duplicate_output(self):
        wf_data = {
            "pegasus": "5.0",
            "name": "test",
            "jobs": [
                {
                    "type": "job", "name": "a", "id": "ID1",
                    "arguments": [],
                    "uses": [{"lfn": "shared.txt", "type": "output"}],
                },
                {
                    "type": "job", "name": "b", "id": "ID2",
                    "arguments": [],
                    "uses": [{"lfn": "shared.txt", "type": "output"}],
                },
            ],
        }
        resolved = InputResolver.from_dicts(wf_data)
        rule = DataflowValidationRule()
        diagnostics = rule.check(resolved)
        warnings = [d for d in diagnostics if d.rule == "dataflow.duplicate_output"]
        assert len(warnings) == 1
        assert "shared.txt" in warnings[0].message

    def test_staged_out_not_dead(self):
        """Files staged out are not dead outputs even if not consumed."""
        wf_data = {
            "pegasus": "5.0",
            "name": "test",
            "jobs": [
                {
                    "type": "job", "name": "a", "id": "ID1",
                    "arguments": [],
                    "uses": [
                        {"lfn": "result.txt", "type": "output", "stageOut": True},
                    ],
                },
            ],
        }
        resolved = InputResolver.from_dicts(wf_data)
        rule = DataflowValidationRule()
        diagnostics = rule.check(resolved)
        dead = [d for d in diagnostics if d.rule == "dataflow.dead_output"]
        assert len(dead) == 0

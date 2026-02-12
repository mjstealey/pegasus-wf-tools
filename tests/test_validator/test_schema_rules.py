"""Tests for JSON Schema validation rules."""

from pegasus_wf_tools.validator.rules.schema import SchemaValidationRule
from pegasus_wf_tools.parsing.resolver import InputResolver, ResolvedInput
from pegasus_wf_tools.models.results import Severity


class TestSchemaValidationRule:
    def test_valid_diamond(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        rule = SchemaValidationRule()
        diagnostics = rule.check(resolved)
        errors = [d for d in diagnostics if d.severity == Severity.ERROR]
        assert len(errors) == 0

    def test_invalid_workflow(self, invalid_dir):
        resolved = InputResolver.from_directory(invalid_dir)
        rule = SchemaValidationRule()
        diagnostics = rule.check(resolved)
        errors = [d for d in diagnostics if d.severity == Severity.ERROR]
        assert len(errors) > 0
        # Should mention missing required fields
        error_messages = " ".join(d.message for d in errors)
        assert "required" in error_messages.lower() or "name" in error_messages.lower()

    def test_valid_pipeline(self, pipeline_dir):
        resolved = InputResolver.from_directory(pipeline_dir)
        rule = SchemaValidationRule()
        diagnostics = rule.check(resolved)
        errors = [d for d in diagnostics if d.severity == Severity.ERROR]
        assert len(errors) == 0

    def test_from_dicts_valid(self):
        wf_data = {
            "pegasus": "5.0",
            "name": "test",
            "jobs": [
                {
                    "type": "job",
                    "name": "hello",
                    "id": "ID1",
                    "arguments": [],
                    "uses": [],
                }
            ],
        }
        resolved = InputResolver.from_dicts(wf_data)
        rule = SchemaValidationRule()
        diagnostics = rule.check(resolved)
        errors = [d for d in diagnostics if d.severity == Severity.ERROR]
        assert len(errors) == 0

    def test_from_dicts_missing_name(self):
        wf_data = {
            "pegasus": "5.0",
            "jobs": [
                {
                    "type": "job",
                    "name": "hello",
                    "id": "ID1",
                    "arguments": [],
                    "uses": [],
                }
            ],
        }
        resolved = InputResolver.from_dicts(wf_data)
        rule = SchemaValidationRule()
        diagnostics = rule.check(resolved)
        errors = [d for d in diagnostics if d.severity == Severity.ERROR]
        assert len(errors) > 0

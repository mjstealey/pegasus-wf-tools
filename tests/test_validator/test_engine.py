"""Tests for the validation engine."""

from pegasus_wf_tools.validator.engine import ValidationEngine
from pegasus_wf_tools.models.results import Severity


class TestValidationEngine:
    def test_validate_diamond_directory(self, diamond_dir):
        engine = ValidationEngine()
        result = engine.validate(diamond_dir)
        assert result.workflow_name == "diamond"
        assert len(result.files_checked) == 4

    def test_validate_minimal_directory(self, minimal_dir):
        engine = ValidationEngine()
        result = engine.validate(minimal_dir)
        assert result.workflow_name == "minimal"
        # Should have warnings about missing catalogs
        warnings = [d for d in result.diagnostics if d.severity == Severity.WARNING]
        assert len(warnings) > 0

    def test_validate_invalid_directory(self, invalid_dir):
        engine = ValidationEngine()
        result = engine.validate(invalid_dir)
        # Should have schema errors (missing 'name' field, missing 'id' in job)
        errors = [d for d in result.diagnostics if d.severity == Severity.ERROR]
        assert len(errors) > 0
        assert not result.valid

    def test_validate_from_dict(self):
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
        engine = ValidationEngine()
        result = engine.validate(wf_data)
        assert result.workflow_name == "test"

    def test_validate_pipeline(self, pipeline_dir):
        engine = ValidationEngine()
        result = engine.validate(pipeline_dir)
        assert result.workflow_name == "pipeline"

    def test_validate_split(self, split_dir):
        engine = ValidationEngine()
        result = engine.validate(split_dir)
        assert result.workflow_name == "split"

    def test_validate_merge(self, merge_dir):
        engine = ValidationEngine()
        result = engine.validate(merge_dir)
        assert result.workflow_name == "merge"

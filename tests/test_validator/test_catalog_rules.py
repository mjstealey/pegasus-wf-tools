"""Tests for catalog consistency rules."""

from pegasus_wf_tools.validator.rules.catalog import CatalogConsistencyRule
from pegasus_wf_tools.parsing.resolver import InputResolver
from pegasus_wf_tools.models.results import Severity


class TestCatalogConsistencyRule:
    def test_diamond_consistent(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        rule = CatalogConsistencyRule()
        diagnostics = rule.check(resolved)
        # Diamond should be fully consistent
        errors = [d for d in diagnostics if d.severity == Severity.ERROR]
        assert len(errors) == 0

    def test_missing_transformation(self):
        """Job uses a transformation not in the TC."""
        wf_data = {
            "pegasus": "5.0",
            "name": "test",
            "jobs": [
                {
                    "type": "job",
                    "name": "mystery_tool",
                    "id": "ID1",
                    "arguments": [],
                    "uses": [],
                }
            ],
        }
        tc_data = {
            "pegasus": "5.0",
            "transformations": [
                {"name": "other_tool", "sites": [{"name": "local", "pfn": "/bin/x", "type": "installed"}]}
            ],
        }
        resolved = InputResolver.from_dicts(wf_data, tc_data=tc_data)
        rule = CatalogConsistencyRule()
        diagnostics = rule.check(resolved)
        warnings = [d for d in diagnostics if d.rule == "catalog.transformation_defined"]
        assert len(warnings) == 1
        assert "mystery_tool" in warnings[0].message

    def test_missing_input_replica(self):
        """Input file not produced by any job and not in RC."""
        wf_data = {
            "pegasus": "5.0",
            "name": "test",
            "jobs": [
                {
                    "type": "job",
                    "name": "consumer",
                    "id": "ID1",
                    "arguments": [],
                    "uses": [{"lfn": "missing_file.txt", "type": "input"}],
                }
            ],
        }
        rc_data = {"pegasus": "5.0", "replicas": []}
        resolved = InputResolver.from_dicts(wf_data, rc_data=rc_data)
        rule = CatalogConsistencyRule()
        diagnostics = rule.check(resolved)
        warnings = [d for d in diagnostics if d.rule == "catalog.replica_for_input"]
        assert len(warnings) == 1
        assert "missing_file.txt" in warnings[0].message

    def test_no_catalogs_skips_cleanly(self):
        """With no catalogs, rule should not crash."""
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
        rule = CatalogConsistencyRule()
        diagnostics = rule.check(resolved)
        # No catalogs = no catalog-specific diagnostics
        assert len(diagnostics) == 0

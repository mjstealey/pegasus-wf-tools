"""Tests for parsing layer."""

from pathlib import Path

import pytest

from pegasus_wf_tools.parsing.loader import load_yaml, discover_files
from pegasus_wf_tools.parsing.hydrator import (
    hydrate_workflow,
    hydrate_transformation_catalog,
    hydrate_replica_catalog,
    hydrate_site_catalog,
)
from pegasus_wf_tools.parsing.resolver import InputResolver


class TestLoader:
    def test_load_yaml(self, diamond_dir):
        data = load_yaml(diamond_dir / "workflow.yml")
        assert data["name"] == "diamond"
        assert data["pegasus"] == "5.0.4"
        assert len(data["jobs"]) == 4

    def test_load_yaml_missing(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            load_yaml(tmp_path / "nonexistent.yml")

    def test_discover_files_diamond(self, diamond_dir):
        found = discover_files(diamond_dir)
        assert found["workflow"] is not None
        assert found["tc"] is not None
        assert found["rc"] is not None
        assert found["sc"] is not None

    def test_discover_files_minimal(self, minimal_dir):
        found = discover_files(minimal_dir)
        assert found["workflow"] is not None
        assert found["tc"] is None
        assert found["rc"] is None
        assert found["sc"] is None


class TestHydrator:
    def test_hydrate_workflow(self, diamond_dir):
        data = load_yaml(diamond_dir / "workflow.yml")
        wf = hydrate_workflow(data)
        assert wf.name == "diamond"
        assert wf.pegasus_version == "5.0.4"
        assert len(wf.jobs) == 4
        assert len(wf.job_dependencies) == 3

        # Check first job
        j = wf.jobs[0]
        assert j.id == "ID0000001"
        assert j.name == "preprocess"
        assert j.job_type == "job"
        assert len(j.uses) == 3
        assert len(j.inputs) == 1
        assert len(j.outputs) == 2

    def test_hydrate_tc(self, diamond_dir):
        data = load_yaml(diamond_dir / "transformations.yml")
        tc = hydrate_transformation_catalog(data)
        assert tc.pegasus_version == "5.0.4"
        assert len(tc.transformations) == 3
        assert tc.lookup("preprocess") is not None
        assert tc.lookup("findrange") is not None
        assert tc.lookup("analyze") is not None

        t = tc.lookup("preprocess")
        assert len(t.sites) == 1
        assert t.sites[0].name == "condorpool"
        assert t.sites[0].site_type == "stageable"

    def test_hydrate_rc(self, diamond_dir):
        data = load_yaml(diamond_dir / "replicas.yml")
        rc = hydrate_replica_catalog(data)
        assert rc.pegasus_version == "5.0.4"
        assert len(rc.replicas) == 1
        assert rc.lookup("f.a") is not None
        assert rc.lookup("f.a").pfns[0].site == "local"

    def test_hydrate_sc(self, diamond_dir):
        data = load_yaml(diamond_dir / "sites.yml")
        sc = hydrate_site_catalog(data)
        assert sc.pegasus_version == "5.0.4"
        assert len(sc.sites) == 2
        assert sc.lookup("local") is not None
        assert sc.lookup("condorpool") is not None

        local = sc.lookup("local")
        assert len(local.directories) == 2
        assert local.directories[0].dir_type == "sharedScratch"


class TestResolver:
    def test_from_directory_diamond(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        assert resolved.workflow.name == "diamond"
        assert resolved.tc is not None
        assert resolved.rc is not None
        assert resolved.sc is not None
        assert len(resolved.files_loaded) == 4
        assert len(resolved.warnings) == 0

    def test_from_directory_minimal(self, minimal_dir):
        resolved = InputResolver.from_directory(minimal_dir)
        assert resolved.workflow.name == "minimal"
        assert resolved.tc is None
        assert resolved.rc is None
        assert resolved.sc is None
        assert len(resolved.files_loaded) == 1
        assert len(resolved.warnings) == 3  # missing tc, rc, sc

    def test_from_files(self, diamond_dir):
        resolved = InputResolver.from_files(
            diamond_dir / "workflow.yml",
            tc_path=diamond_dir / "transformations.yml",
            rc_path=diamond_dir / "replicas.yml",
            sc_path=diamond_dir / "sites.yml",
        )
        assert resolved.workflow.name == "diamond"
        assert resolved.tc is not None

    def test_from_dicts(self):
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
        assert resolved.workflow.name == "test"
        assert len(resolved.workflow.jobs) == 1

    def test_from_directory_missing_workflow(self, tmp_path):
        with pytest.raises(FileNotFoundError, match="No workflow.yml found"):
            InputResolver.from_directory(tmp_path)

    def test_from_directory_pipeline(self, pipeline_dir):
        resolved = InputResolver.from_directory(pipeline_dir)
        assert resolved.workflow.name is not None
        assert len(resolved.workflow.jobs) > 0

    def test_from_directory_split(self, split_dir):
        resolved = InputResolver.from_directory(split_dir)
        assert resolved.workflow.name is not None
        assert len(resolved.workflow.jobs) > 0

    def test_from_directory_merge(self, merge_dir):
        resolved = InputResolver.from_directory(merge_dir)
        assert resolved.workflow.name is not None
        assert len(resolved.workflow.jobs) > 0

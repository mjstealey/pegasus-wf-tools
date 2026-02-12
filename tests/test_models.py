"""Tests for internal data models."""

from pegasus_wf_tools.models.workflow import FileRef, Job, JobDependency, Workflow
from pegasus_wf_tools.models.catalog import (
    Container,
    Replica,
    ReplicaCatalog,
    ReplicaPFN,
    Site,
    SiteCatalog,
    Transformation,
    TransformationCatalog,
    TransformationSite,
)
from pegasus_wf_tools.models.dag import DAG, DAGEdge, DAGNode, DAGStats
from pegasus_wf_tools.models.trust import TrustProfile, TrustFinding, TrustLevel
from pegasus_wf_tools.models.results import DiagnosticItem, Severity, ValidationResult


class TestFileRef:
    def test_input_detection(self):
        f = FileRef(lfn="test.txt", link_type="input")
        assert f.is_input
        assert not f.is_output

    def test_output_detection(self):
        f = FileRef(lfn="test.txt", link_type="output")
        assert not f.is_input
        assert f.is_output

    def test_inout_detection(self):
        f = FileRef(lfn="test.txt", link_type="inout")
        assert f.is_input
        assert f.is_output


class TestJob:
    def test_transformation_key_simple(self):
        j = Job(id="ID1", name="preprocess")
        assert j.transformation_key == "preprocess"

    def test_transformation_key_with_namespace(self):
        j = Job(id="ID1", name="keg", namespace="example")
        assert j.transformation_key == "example::keg"

    def test_transformation_key_with_version(self):
        j = Job(id="ID1", name="keg", version="1.0")
        assert j.transformation_key == "keg:1.0"

    def test_transformation_key_full(self):
        j = Job(id="ID1", name="keg", namespace="example", version="1.0")
        assert j.transformation_key == "example::keg:1.0"

    def test_inputs_outputs(self):
        j = Job(
            id="ID1",
            name="test",
            uses=[
                FileRef(lfn="in.txt", link_type="input"),
                FileRef(lfn="out.txt", link_type="output"),
                FileRef(lfn="both.txt", link_type="inout"),
            ],
        )
        assert len(j.inputs) == 2  # input + inout
        assert len(j.outputs) == 2  # output + inout


class TestWorkflow:
    def test_job_by_id(self):
        wf = Workflow(
            name="test",
            pegasus_version="5.0",
            jobs=[Job(id="ID1", name="a"), Job(id="ID2", name="b")],
        )
        assert wf.job_by_id("ID1").name == "a"
        assert wf.job_by_id("ID2").name == "b"
        assert wf.job_by_id("ID3") is None

    def test_job_ids(self):
        wf = Workflow(
            name="test",
            pegasus_version="5.0",
            jobs=[Job(id="ID1", name="a"), Job(id="ID2", name="b")],
        )
        assert wf.job_ids == {"ID1", "ID2"}

    def test_all_inputs_outputs(self):
        wf = Workflow(
            name="test",
            pegasus_version="5.0",
            jobs=[
                Job(
                    id="ID1",
                    name="a",
                    uses=[
                        FileRef(lfn="f.a", link_type="input"),
                        FileRef(lfn="f.b", link_type="output"),
                    ],
                ),
                Job(
                    id="ID2",
                    name="b",
                    uses=[
                        FileRef(lfn="f.b", link_type="input"),
                        FileRef(lfn="f.c", link_type="output"),
                    ],
                ),
            ],
        )
        assert wf.all_inputs == {"f.a", "f.b"}
        assert wf.all_outputs == {"f.b", "f.c"}

    def test_transformation_names(self):
        wf = Workflow(
            name="test",
            pegasus_version="5.0",
            jobs=[
                Job(id="ID1", name="preprocess"),
                Job(id="ID2", name="findrange"),
                Job(id="ID3", name="findrange"),
            ],
        )
        assert wf.transformation_names == {"preprocess", "findrange"}


class TestTransformation:
    def test_key(self):
        t = Transformation(name="keg", namespace="example", version="1.0")
        assert t.key == "example::keg:1.0"

    def test_site_names(self):
        t = Transformation(
            name="keg",
            sites=[
                TransformationSite(name="local", pfn="/bin/keg", site_type="installed"),
                TransformationSite(name="condorpool", pfn="/bin/keg", site_type="stageable"),
            ],
        )
        assert t.site_names == {"local", "condorpool"}


class TestTransformationCatalog:
    def test_lookup(self):
        tc = TransformationCatalog(
            transformations=[
                Transformation(name="preprocess"),
                Transformation(name="analyze"),
            ]
        )
        assert tc.lookup("preprocess").name == "preprocess"
        assert tc.lookup("analyze").name == "analyze"
        assert tc.lookup("missing") is None


class TestReplicaCatalog:
    def test_lookup(self):
        rc = ReplicaCatalog(
            replicas=[
                Replica(lfn="f.a", pfns=[ReplicaPFN(site="local", pfn="/data/f.a")]),
            ]
        )
        assert rc.lookup("f.a").lfn == "f.a"
        assert rc.lookup("f.b") is None

    def test_lfns(self):
        rc = ReplicaCatalog(
            replicas=[
                Replica(lfn="f.a", pfns=[]),
                Replica(lfn="f.b", pfns=[]),
            ]
        )
        assert rc.lfns == {"f.a", "f.b"}


class TestSiteCatalog:
    def test_lookup(self):
        sc = SiteCatalog(
            sites=[Site(name="local"), Site(name="condorpool")]
        )
        assert sc.lookup("local").name == "local"
        assert sc.lookup("missing") is None

    def test_site_names(self):
        sc = SiteCatalog(
            sites=[Site(name="local"), Site(name="condorpool")]
        )
        assert sc.site_names == {"local", "condorpool"}


class TestDAGNode:
    def test_root_leaf(self):
        root = DAGNode(job_id="1", job_name="a", transformation_key="a", in_degree=0, out_degree=2)
        assert root.is_root
        assert not root.is_leaf

        leaf = DAGNode(job_id="2", job_name="b", transformation_key="b", in_degree=1, out_degree=0)
        assert not leaf.is_root
        assert leaf.is_leaf


class TestValidationResult:
    def test_counts(self):
        result = ValidationResult(
            valid=False,
            diagnostics=[
                DiagnosticItem(rule="r1", severity=Severity.ERROR, message="err1"),
                DiagnosticItem(rule="r2", severity=Severity.ERROR, message="err2"),
                DiagnosticItem(rule="r3", severity=Severity.WARNING, message="warn1"),
                DiagnosticItem(rule="r4", severity=Severity.INFO, message="info1"),
            ],
        )
        assert result.error_count == 2
        assert result.warning_count == 1
        assert len(result.info) == 1

    def test_to_dict(self):
        result = ValidationResult(valid=True, workflow_name="test")
        d = result.to_dict()
        assert d["valid"] is True
        assert d["workflow_name"] == "test"
        assert d["summary"]["errors"] == 0


class TestTrustProfile:
    def test_from_dict(self):
        data = {"name": "strict", "required_checksums": True, "allowed_sites": ["local"]}
        tp = TrustProfile.from_dict(data)
        assert tp.name == "strict"
        assert tp.required_checksums is True
        assert tp.allowed_sites == ["local"]

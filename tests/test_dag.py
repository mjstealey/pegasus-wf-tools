"""Tests for DAG construction and analysis."""

from pegasus_wf_tools.parsing.resolver import InputResolver
from pegasus_wf_tools.dag.builder import build_dag
from pegasus_wf_tools.dag.analysis import analyze_dag, classify_shape, critical_path, detect_cycles
from pegasus_wf_tools.dag.aggregation import aggregate_by_transformation, aggregate_by_level
from pegasus_wf_tools.models.workflow import FileRef, Job, JobDependency, Workflow


def _make_workflow(jobs, deps=None):
    """Helper to create a minimal workflow."""
    return Workflow(name="test", pegasus_version="5.0", jobs=jobs, job_dependencies=deps or [])


class TestBuildDAG:
    def test_diamond(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        assert len(dag.nodes) == 4
        assert len(dag.edges) == 4  # 3 explicit + possibly dataflow
        assert dag.nodes["ID0000001"].in_degree == 0
        assert dag.nodes["ID0000001"].out_degree == 2
        assert dag.nodes["ID0000004"].in_degree == 2
        assert dag.nodes["ID0000004"].out_degree == 0

    def test_pipeline(self, pipeline_dir):
        resolved = InputResolver.from_directory(pipeline_dir)
        dag = build_dag(resolved.workflow)
        assert len(dag.nodes) == 2
        assert dag.nodes["ID0000001"].level == 0
        assert dag.nodes["ID0000002"].level == 1

    def test_split(self, split_dir):
        resolved = InputResolver.from_directory(split_dir)
        dag = build_dag(resolved.workflow)
        assert len(dag.nodes) == 5
        # ID0000005 (split) is the root
        assert dag.nodes["ID0000005"].in_degree == 0
        assert dag.nodes["ID0000005"].out_degree == 4

    def test_merge(self, merge_dir):
        resolved = InputResolver.from_directory(merge_dir)
        dag = build_dag(resolved.workflow)
        assert len(dag.nodes) == 4
        # ID0000004 (cat) is the leaf, receives from 3 roots
        assert dag.nodes["ID0000004"].in_degree == 3
        assert dag.nodes["ID0000004"].out_degree == 0

    def test_single_job(self):
        wf = _make_workflow([Job(id="ID1", name="hello")])
        dag = build_dag(wf)
        assert len(dag.nodes) == 1
        assert dag.nodes["ID1"].level == 0

    def test_dataflow_inference(self):
        """Jobs connected by data flow but no explicit deps."""
        wf = _make_workflow([
            Job(id="ID1", name="producer", uses=[
                FileRef(lfn="data.txt", link_type="output"),
            ]),
            Job(id="ID2", name="consumer", uses=[
                FileRef(lfn="data.txt", link_type="input"),
            ]),
        ])
        dag = build_dag(wf)
        assert len(dag.edges) == 1
        assert dag.edges[0].edge_type == "dataflow"
        assert dag.edges[0].via_file == "data.txt"
        assert dag.nodes["ID1"].level == 0
        assert dag.nodes["ID2"].level == 1

    def test_levels(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        assert dag.nodes["ID0000001"].level == 0
        assert dag.nodes["ID0000002"].level == 1
        assert dag.nodes["ID0000003"].level == 1
        assert dag.nodes["ID0000004"].level == 2


class TestAnalyzeDAG:
    def test_diamond_stats(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        assert stats.num_nodes == 4
        assert stats.num_roots == 1
        assert stats.num_leaves == 1
        assert stats.max_depth == 2
        assert stats.num_levels == 3
        assert stats.max_parallelism == 2  # level 1 has 2 nodes
        assert not stats.has_cycles
        assert stats.shape == "diamond"

    def test_pipeline_stats(self, pipeline_dir):
        resolved = InputResolver.from_directory(pipeline_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        assert stats.shape == "pipeline"
        assert stats.num_roots == 1
        assert stats.num_leaves == 1
        assert stats.max_parallelism == 1

    def test_split_stats(self, split_dir):
        resolved = InputResolver.from_directory(split_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        assert stats.shape == "split"
        assert stats.num_roots == 1
        assert stats.num_leaves == 4

    def test_merge_stats(self, merge_dir):
        resolved = InputResolver.from_directory(merge_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        assert stats.shape == "merge"
        assert stats.num_roots == 3
        assert stats.num_leaves == 1

    def test_single_stats(self):
        wf = _make_workflow([Job(id="ID1", name="hello")])
        dag = build_dag(wf)
        stats = analyze_dag(dag)
        assert stats.shape == "single"

    def test_empty_stats(self):
        wf = _make_workflow([])
        dag = build_dag(wf)
        stats = analyze_dag(dag)
        assert stats.num_nodes == 0
        assert stats.shape == "unknown"  # default


class TestCycleDetection:
    def test_no_cycles(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        assert not detect_cycles(dag)

    def test_no_cycles_pipeline(self, pipeline_dir):
        resolved = InputResolver.from_directory(pipeline_dir)
        dag = build_dag(resolved.workflow)
        assert not detect_cycles(dag)


class TestCriticalPath:
    def test_diamond_critical_path(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        path = critical_path(dag)
        assert len(path) == 3  # root -> one middle -> leaf
        assert path[0] == "ID0000001"
        assert path[-1] == "ID0000004"

    def test_pipeline_critical_path(self, pipeline_dir):
        resolved = InputResolver.from_directory(pipeline_dir)
        dag = build_dag(resolved.workflow)
        path = critical_path(dag)
        assert path == ["ID0000001", "ID0000002"]


class TestAggregation:
    def test_aggregate_by_transformation_diamond(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        agg = aggregate_by_transformation(dag)
        # Diamond has 3 unique transformations: preprocess, findrange, analyze
        assert len(agg.nodes) == 3
        # findrange appears twice
        fr = [n for n in agg.nodes if n.transformation_key == "findrange"]
        assert len(fr) == 1
        assert fr[0].count == 2

    def test_aggregate_by_level_diamond(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        agg = aggregate_by_level(dag)
        assert len(agg.nodes) == 3  # 3 levels

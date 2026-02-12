"""Tests for pegasus-explainer CLI command."""

from click.testing import CliRunner

from pegasus_wf_tools.cli.explain_cmd import main


class TestExplainCmd:
    def test_diamond_explain(self, diamond_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(diamond_dir)])
        assert result.exit_code == 0
        assert "diamond" in result.output
        assert "preprocess" in result.output

    def test_diamond_json(self, diamond_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(diamond_dir), "--json"])
        assert result.exit_code == 0
        assert '"workflow_name"' in result.output
        assert '"diamond"' in result.output

    def test_diamond_dot(self, diamond_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(diamond_dir), "--dot"])
        assert result.exit_code == 0
        assert "digraph" in result.output
        assert "->" in result.output

    def test_diamond_ascii(self, diamond_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(diamond_dir), "--ascii"])
        assert result.exit_code == 0
        assert "diamond" in result.output

    def test_minimal_explain(self, minimal_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(minimal_dir)])
        assert result.exit_code == 0
        assert "minimal" in result.output

    def test_pipeline_explain(self, pipeline_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(pipeline_dir)])
        assert result.exit_code == 0

    def test_verbose_flag(self, diamond_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(diamond_dir), "-v"])
        assert result.exit_code == 0

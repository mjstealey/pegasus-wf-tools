"""Tests for pegasus-validator CLI command."""

from click.testing import CliRunner

from pegasus_wf_tools.cli.validate_cmd import main


class TestValidateCmd:
    def test_diamond_validates(self, diamond_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(diamond_dir)])
        assert result.exit_code == 0
        assert "diamond" in result.output
        assert "VALID" in result.output

    def test_diamond_json(self, diamond_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(diamond_dir), "--json"])
        assert result.exit_code == 0
        assert '"valid"' in result.output
        assert '"diamond"' in result.output

    def test_minimal_validates(self, minimal_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(minimal_dir)])
        assert result.exit_code == 0
        assert "minimal" in result.output

    def test_invalid_fails(self, invalid_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(invalid_dir)])
        assert result.exit_code == 1
        assert "INVALID" in result.output

    def test_verbose_flag(self, diamond_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(diamond_dir), "-v"])
        assert result.exit_code == 0

    def test_pipeline_validates(self, pipeline_dir):
        runner = CliRunner()
        result = runner.invoke(main, [str(pipeline_dir)])
        assert result.exit_code == 0

    def test_explicit_catalogs(self, diamond_dir):
        runner = CliRunner()
        result = runner.invoke(main, [
            str(diamond_dir),
            "--tc", str(diamond_dir / "transformations.yml"),
            "--rc", str(diamond_dir / "replicas.yml"),
            "--sc", str(diamond_dir / "sites.yml"),
        ])
        assert result.exit_code == 0

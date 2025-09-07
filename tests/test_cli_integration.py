"""
Integration tests for the complete CLI application.
"""

import pytest
from click.testing import CliRunner
from systools.__main__ import cli
import tempfile
from pathlib import Path
import json

class TestCLIIntegration:
    """Integration tests for the complete CLI application."""
    
    def test_cli_help(self):
        """Test CLI help output."""
        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        
        assert result.exit_code == 0
        assert "SysTools" in result.output
        assert "log-parse" in result.output
        assert "find-text" in result.output
        assert "convert-csv" in result.output
        assert "sys-info" in result.output
        assert "disk-usage" in result.output
        assert "build-helper" in result.output
    
    def test_cli_version(self):
        """Test CLI version output."""
        runner = CliRunner()
        result = runner.invoke(cli, ["--version"])
        
        assert result.exit_code == 0
        assert "1.0.0" in result.output
    
    def test_cli_verbose_mode(self):
        """Test CLI verbose mode."""
        runner = CliRunner()
        result = runner.invoke(cli, ["--verbose", "--help"])
        
        assert result.exit_code == 0
        assert "Verbose mode enabled" in result.output
    
    def test_log_parse_command(self, sample_log_file):
        """Test log-parse command through CLI."""
        runner = CliRunner()
        result = runner.invoke(cli, ["log-parse", str(sample_log_file)])
        
        assert result.exit_code == 0
        assert "matching log entries" in result.output
    
    def test_log_parse_with_filters(self, sample_log_file):
        """Test log-parse command with filters."""
        runner = CliRunner()
        result = runner.invoke(cli, [
            "log-parse", str(sample_log_file), "--level", "ERROR", "--count", "1"
        ])
        
        assert result.exit_code == 0
        assert "ERROR" in result.output
    
    def test_find_text_command(self, sample_text_files, temp_dir):
        """Test find-text command through CLI."""
        runner = CliRunner()
        result = runner.invoke(cli, ["find-text", "test", str(temp_dir)])
        
        assert result.exit_code == 0
        assert "test" in result.output.lower()
    
    def test_find_text_with_options(self, sample_text_files, temp_dir):
        """Test find-text command with options."""
        runner = CliRunner()
        result = runner.invoke(cli, [
            "find-text", "test", str(temp_dir), "--include", "*.txt", "--count"
        ])
        
        assert result.exit_code == 0
        assert "test" in result.output.lower()
    
    def test_convert_csv_command(self, sample_csv_file, temp_dir):
        """Test convert-csv command through CLI."""
        output_file = temp_dir / "output.json"
        runner = CliRunner()
        result = runner.invoke(cli, [
            "convert-csv", str(sample_csv_file), str(output_file), "--output-format", "json"
        ])
        
        assert result.exit_code == 0
        assert output_file.exists()
    
    def test_convert_csv_preview(self, sample_csv_file):
        """Test convert-csv preview mode."""
        runner = CliRunner()
        result = runner.invoke(cli, [
            "convert-csv", str(sample_csv_file), "-", "--preview"
        ])
        
        assert result.exit_code == 0
        assert "John" in result.output
    
    def test_sys_info_command(self):
        """Test sys-info command through CLI."""
        runner = CliRunner()
        result = runner.invoke(cli, ["sys-info"])
        
        assert result.exit_code == 0
        assert "System Information" in result.output or "Operating System" in result.output
    
    def test_sys_info_with_options(self):
        """Test sys-info command with options."""
        runner = CliRunner()
        result = runner.invoke(cli, ["sys-info", "--help"])
        
        assert result.exit_code == 0
        assert "System Information Utility" in result.output
    
    def test_disk_usage_command(self):
        """Test disk-usage command through CLI."""
        runner = CliRunner()
        result = runner.invoke(cli, ["disk-usage"])
        
        assert result.exit_code == 0
        assert "Disk Usage" in result.output or "Filesystem" in result.output
    
    def test_disk_usage_with_options(self):
        """Test disk-usage command with options."""
        runner = CliRunner()
        result = runner.invoke(cli, ["disk-usage", "--help"])
        
        assert result.exit_code == 0
        assert "Disk Usage Utility" in result.output
    
    def test_build_helper_command(self, sample_makefile):
        """Test build-helper command through CLI."""
        runner = CliRunner()
        result = runner.invoke(cli, [
            "build-helper", "--dir", str(sample_makefile.parent), "--targets"
        ])
        
        assert result.exit_code == 0
        assert "Makefile Targets" in result.output or "Available targets" in result.output
    
    def test_build_helper_check_deps(self):
        """Test build-helper dependency checking."""
        runner = CliRunner()
        result = runner.invoke(cli, ["build-helper", "--check-deps"])
        
        assert result.exit_code == 0
        assert "Dependencies" in result.output or "make" in result.output
    
    def test_invalid_command(self):
        """Test handling of invalid commands."""
        runner = CliRunner()
        result = runner.invoke(cli, ["invalid-command"])
        
        assert result.exit_code != 0
        assert "No such command" in result.output or "Usage:" in result.output
    
    def test_command_with_invalid_options(self, sample_log_file):
        """Test handling of invalid command options."""
        runner = CliRunner()
        result = runner.invoke(cli, [
            "log-parse", str(sample_log_file), "--invalid-option"
        ])
        
        assert result.exit_code != 0
        assert "No such option" in result.output or "Usage:" in result.output
    
    def test_command_with_missing_arguments(self):
        """Test handling of missing required arguments."""
        runner = CliRunner()
        result = runner.invoke(cli, ["log-parse"])
        
        assert result.exit_code != 0
        assert "Missing argument" in result.output or "Usage:" in result.output
    
    def test_command_with_nonexistent_file(self):
        """Test handling of nonexistent files."""
        runner = CliRunner()
        result = runner.invoke(cli, ["log-parse", "nonexistent.log"])
        
        assert result.exit_code != 0
        assert "does not exist" in result.output or "No such file" in result.output
    
    def test_json_output_commands(self, sample_log_file, sample_csv_file, temp_dir):
        """Test commands that support JSON output."""
        runner = CliRunner()
        
        # Test log-parse JSON output
        result = runner.invoke(cli, ["log-parse", str(sample_log_file), "--json"])
        assert result.exit_code == 0
        try:
            json.loads(result.output)
        except json.JSONDecodeError:
            pytest.fail("log-parse JSON output is not valid JSON")
        
        # Test find-text JSON output
        result = runner.invoke(cli, ["find-text", "test", str(temp_dir), "--json"])
        assert result.exit_code == 0
        try:
            json.loads(result.output)
        except json.JSONDecodeError:
            pytest.fail("find-text JSON output is not valid JSON")
        
        # Test convert-csv JSON output
        result = runner.invoke(cli, [
            "convert-csv", str(sample_csv_file), "-", "--output-format", "json"
        ])
        assert result.exit_code == 0
        try:
            json.loads(result.output)
        except json.JSONDecodeError:
            pytest.fail("convert-csv JSON output is not valid JSON")
    
    def test_verbose_output_commands(self, sample_log_file, sample_csv_file, temp_dir):
        """Test commands with verbose output."""
        runner = CliRunner()
        
        # Test log-parse verbose output
        result = runner.invoke(cli, ["log-parse", str(sample_log_file), "--verbose"])
        assert result.exit_code == 0
        assert "Line" in result.output
        
        # Test find-text verbose output
        result = runner.invoke(cli, ["find-text", "test", str(temp_dir), "--verbose"])
        assert result.exit_code == 0
        assert "File:" in result.output
    
    def test_color_output_commands(self, sample_log_file, temp_dir):
        """Test commands with color output."""
        runner = CliRunner()
        
        # Test log-parse with color
        result = runner.invoke(cli, ["log-parse", str(sample_log_file), "--color"])
        assert result.exit_code == 0
        
        # Test find-text with color
        result = runner.invoke(cli, ["find-text", "test", str(temp_dir), "--color"])
        assert result.exit_code == 0
        
        # Test log-parse without color
        result = runner.invoke(cli, ["log-parse", str(sample_log_file), "--no-color"])
        assert result.exit_code == 0
        
        # Test find-text without color
        result = runner.invoke(cli, ["find-text", "test", str(temp_dir), "--no-color"])
        assert result.exit_code == 0
    
    def test_command_chaining_simulation(self, sample_log_file, sample_csv_file, temp_dir):
        """Test simulating command chaining scenarios."""
        runner = CliRunner()
        
        # Simulate: log-parse -> find-text -> convert-csv workflow
        # This tests that commands work well together
        
        # Step 1: Parse logs and save to file
        log_output = temp_dir / "parsed_logs.txt"
        result = runner.invoke(cli, [
            "log-parse", str(sample_log_file), "--level", "ERROR"
        ])
        assert result.exit_code == 0
        
        # Step 2: Find text in the parsed output
        result = runner.invoke(cli, [
            "find-text", "ERROR", str(temp_dir)
        ])
        assert result.exit_code == 0
        
        # Step 3: Convert CSV data
        result = runner.invoke(cli, [
            "convert-csv", str(sample_csv_file), "-", "--preview"
        ])
        assert result.exit_code == 0
    
    def test_error_handling_consistency(self):
        """Test that error handling is consistent across commands."""
        runner = CliRunner()
        
        # Test that all commands handle missing files consistently
        commands = ["log-parse", "find-text", "convert-csv"]
        
        for command in commands:
            if command == "log-parse":
                result = runner.invoke(cli, [command, "nonexistent.log"])
            elif command == "find-text":
                result = runner.invoke(cli, [command, "pattern", "nonexistent_dir"])
            elif command == "convert-csv":
                result = runner.invoke(cli, [command, "nonexistent.csv", "output.csv"])
            
            assert result.exit_code != 0
            # All should return non-zero exit code for missing files
    
    def test_help_consistency(self):
        """Test that help output is consistent across commands."""
        runner = CliRunner()
        
        commands = ["log-parse", "find-text", "convert-csv", "sys-info", "disk-usage", "build-helper"]
        
        for command in commands:
            result = runner.invoke(cli, [command, "--help"])
            assert result.exit_code == 0
            assert "Usage:" in result.output or "Options:" in result.output
            assert "Examples:" in result.output or "Examples" in result.output

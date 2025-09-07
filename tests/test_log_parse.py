"""
Tests for the log-parse command.
"""

import pytest
from pathlib import Path
from systools.commands.log_parse import LogParser
import tempfile
import json

class TestLogParser:
    """Test cases for LogParser class."""
    
    def test_log_parser_initialization(self):
        """Test LogParser initialization."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("test log content\n")
            temp_file = Path(f.name)
        
        try:
            parser = LogParser(temp_file)
            assert parser.log_file == temp_file
            assert parser.color is True
            assert parser.filters == []
        finally:
            temp_file.unlink()
    
    def test_add_pattern_filter(self):
        """Test adding pattern filters."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("test log content\n")
            temp_file = Path(f.name)
        
        try:
            parser = LogParser(temp_file)
            parser.add_pattern_filter("test")
            
            assert len(parser.filters) == 1
            assert parser.filters[0][0] == 'pattern'
            assert parser.filters[0][1].pattern == "test"
        finally:
            temp_file.unlink()
    
    def test_add_level_filter(self):
        """Test adding level filters."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("test log content\n")
            temp_file = Path(f.name)
        
        try:
            parser = LogParser(temp_file)
            parser.add_level_filter("ERROR")
            
            assert len(parser.filters) == 1
            assert parser.filters[0][0] == 'level'
            assert "ERROR" in parser.filters[0][1].pattern
        finally:
            temp_file.unlink()
    
    def test_add_time_filter_relative(self):
        """Test adding relative time filters."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("test log content\n")
            temp_file = Path(f.name)
        
        try:
            parser = LogParser(temp_file)
            parser.add_time_filter("last-1h")
            
            assert len(parser.filters) == 1
            assert parser.filters[0][0] == 'time_range'
            assert len(parser.filters[0][1]) == 2  # start_time, end_time
        finally:
            temp_file.unlink()
    
    def test_add_time_filter_absolute(self):
        """Test adding absolute time filters."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("test log content\n")
            temp_file = Path(f.name)
        
        try:
            parser = LogParser(temp_file)
            parser.add_time_filter("2023-01-01,2023-01-02")
            
            assert len(parser.filters) == 1
            assert parser.filters[0][0] == 'time_range'
            assert len(parser.filters[0][1]) == 2  # start_time, end_time
        finally:
            temp_file.unlink()
    
    def test_extract_timestamp(self):
        """Test timestamp extraction from log lines."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("test log content\n")
            temp_file = Path(f.name)
        
        try:
            parser = LogParser(temp_file)
            
            # Test different timestamp formats
            test_cases = [
                ("2023-01-01 10:00:00 INFO message", "2023-01-01 10:00:00"),
                ("01/01/2023 10:00:00 INFO message", "01/01/2023 10:00:00"),
                ("Jan 01 10:00:00 INFO message", "Jan 01 10:00:00"),
                ("01-01 10:00:00 INFO message", "01-01 10:00:00"),
                ("No timestamp here", None)
            ]
            
            for line, expected in test_cases:
                result = parser._extract_timestamp(line)
                if expected:
                    assert result is not None
                else:
                    assert result is None
        finally:
            temp_file.unlink()
    
    def test_extract_level(self):
        """Test log level extraction from log lines."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("test log content\n")
            temp_file = Path(f.name)
        
        try:
            parser = LogParser(temp_file)
            
            test_cases = [
                ("2023-01-01 10:00:00 DEBUG message", "DEBUG"),
                ("2023-01-01 10:00:00 INFO message", "INFO"),
                ("2023-01-01 10:00:00 WARNING message", "WARNING"),
                ("2023-01-01 10:00:00 ERROR message", "ERROR"),
                ("2023-01-01 10:00:00 CRITICAL message", "CRITICAL"),
                ("No level here", "UNKNOWN")
            ]
            
            for line, expected in test_cases:
                result = parser._extract_level(line)
                assert result == expected
        finally:
            temp_file.unlink()
    
    def test_parse_basic_log(self, sample_log_file):
        """Test parsing a basic log file."""
        parser = LogParser(sample_log_file)
        results = parser.parse()
        
        assert len(results) == 6  # 6 log entries
        assert all('line_number' in result for result in results)
        assert all('content' in result for result in results)
        assert all('timestamp' in result for result in results)
        assert all('level' in result for result in results)
    
    def test_parse_with_pattern_filter(self, sample_log_file):
        """Test parsing with pattern filter."""
        parser = LogParser(sample_log_file)
        parser.add_pattern_filter("ERROR")
        results = parser.parse()
        
        assert len(results) == 1  # Only ERROR line should match
        assert "ERROR" in results[0]['content']
    
    def test_parse_with_level_filter(self, sample_log_file):
        """Test parsing with level filter."""
        parser = LogParser(sample_log_file)
        parser.add_level_filter("INFO")
        results = parser.parse()
        
        assert len(results) == 2  # INFO lines should match
        assert all("INFO" in result['content'] for result in results)
    
    def test_output_json(self, sample_log_file, capsys):
        """Test JSON output format."""
        parser = LogParser(sample_log_file)
        results = parser.parse()
        parser.output_json(results)
        
        captured = capsys.readouterr()
        json_data = json.loads(captured.out)
        
        assert 'file' in json_data
        assert 'total_entries' in json_data
        assert 'entries' in json_data
        assert json_data['total_entries'] == len(results)
    
    def test_output_text(self, sample_log_file, capsys):
        """Test text output format."""
        parser = LogParser(sample_log_file)
        results = parser.parse()
        parser.output_text(results, verbose=True)
        
        captured = capsys.readouterr()
        assert "Found 6 matching log entries" in captured.out
        assert "Line 1:" in captured.out
    
    def test_invalid_regex_pattern(self):
        """Test handling of invalid regex patterns."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("test log content\n")
            temp_file = Path(f.name)
        
        try:
            parser = LogParser(temp_file)
            
            with pytest.raises(ValueError, match="Invalid regex pattern"):
                parser.add_pattern_filter("[invalid regex")
        finally:
            temp_file.unlink()
    
    def test_invalid_time_range(self):
        """Test handling of invalid time ranges."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("test log content\n")
            temp_file = Path(f.name)
        
        try:
            parser = LogParser(temp_file)
            
            with pytest.raises(ValueError, match="Invalid time range format"):
                parser.add_time_filter("invalid-time-range")
        finally:
            temp_file.unlink()

class TestLogParseIntegration:
    """Integration tests for log-parse command."""
    
    def test_log_parse_command_integration(self, sample_log_file, capsys):
        """Test the complete log-parse command integration."""
        from systools.commands.log_parse import log_parse
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(log_parse, [str(sample_log_file), "--level", "ERROR"])
        
        assert result.exit_code == 0
        assert "ERROR" in result.output
    
    def test_log_parse_with_multiple_filters(self, sample_log_file, capsys):
        """Test log-parse with multiple filters."""
        from systools.commands.log_parse import log_parse
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(log_parse, [
            str(sample_log_file), 
            "--pattern", "Application",
            "--count", "2"
        ])
        
        assert result.exit_code == 0
        assert "Application" in result.output
    
    def test_log_parse_json_output(self, sample_log_file, capsys):
        """Test log-parse JSON output."""
        from systools.commands.log_parse import log_parse
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(log_parse, [str(sample_log_file), "--json"])
        
        assert result.exit_code == 0
        json_data = json.loads(result.output)
        assert 'entries' in json_data

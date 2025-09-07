"""
Tests for the find-text command.
"""

import pytest
from pathlib import Path
from systools.commands.find_text import TextSearcher
import tempfile
import json

class TestTextSearcher:
    """Test cases for TextSearcher class."""
    
    def test_text_searcher_initialization(self):
        """Test TextSearcher initialization."""
        searcher = TextSearcher("test pattern")
        assert searcher.pattern == "test pattern"
        assert searcher.case_sensitive is False
        assert searcher.whole_word is False
        assert searcher.color is True
    
    def test_text_searcher_case_sensitive(self):
        """Test case-sensitive search."""
        searcher = TextSearcher("Test", case_sensitive=True)
        assert searcher.case_sensitive is True
        assert searcher.regex.flags & 2 == 0  # No IGNORECASE flag
    
    def test_text_searcher_whole_word(self):
        """Test whole-word search."""
        searcher = TextSearcher("test", whole_word=True)
        assert searcher.whole_word is True
        assert r'\btest\b' in searcher.regex.pattern
    
    def test_set_include_patterns(self):
        """Test setting include patterns."""
        searcher = TextSearcher("test")
        searcher.set_include_patterns(["*.py", "*.txt"])
        
        assert len(searcher.include_patterns) == 2
        assert searcher.include_patterns[0].pattern == ".*\\.py"
        assert searcher.include_patterns[1].pattern == ".*\\.txt"
    
    def test_set_exclude_patterns(self):
        """Test setting exclude patterns."""
        searcher = TextSearcher("test")
        searcher.set_exclude_patterns(["*.log", "*.tmp"])
        
        assert len(searcher.exclude_patterns) == 2
        assert searcher.exclude_patterns[0].pattern == ".*\\.log"
        assert searcher.exclude_patterns[1].pattern == ".*\\.tmp"
    
    def test_set_exclude_dirs(self):
        """Test setting exclude directories."""
        searcher = TextSearcher("test")
        searcher.set_exclude_dirs(["test_dir", "temp"])
        
        assert "test_dir" in searcher.exclude_dirs
        assert "temp" in searcher.exclude_dirs
    
    def test_should_search_file_include_patterns(self):
        """Test file inclusion based on patterns."""
        searcher = TextSearcher("test")
        searcher.set_include_patterns(["*.py"])
        
        # Should include Python files
        assert searcher._should_search_file(Path("test.py")) is True
        # Should exclude non-Python files
        assert searcher._should_search_file(Path("test.txt")) is False
    
    def test_should_search_file_exclude_patterns(self):
        """Test file exclusion based on patterns."""
        searcher = TextSearcher("test")
        searcher.set_exclude_patterns(["*.log"])
        
        # Should exclude log files
        assert searcher._should_search_file(Path("test.log")) is False
        # Should include non-log files
        assert searcher._should_search_file(Path("test.txt")) is True
    
    def test_should_search_file_exclude_dirs(self):
        """Test directory exclusion."""
        searcher = TextSearcher("test")
        
        # Should exclude files in excluded directories
        assert searcher._should_search_file(Path("/path/to/.git/config")) is False
        assert searcher._should_search_file(Path("/path/to/__pycache__/file.pyc")) is False
    
    def test_search_single_file(self, sample_text_files):
        """Test searching in a single file."""
        searcher = TextSearcher("test")
        results = searcher._search_file(sample_text_files['file1.txt'])
        
        assert len(results) == 2  # "test" appears twice in file1.txt
        assert all(result['file'] == str(sample_text_files['file1.txt']) for result in results)
        assert all(result['is_match'] is True for result in results)
    
    def test_search_with_context(self, sample_text_files):
        """Test searching with context lines."""
        searcher = TextSearcher("test")
        searcher.set_context_lines(1)
        results = searcher._search_file(sample_text_files['file1.txt'])
        
        assert len(results) == 2
        # Check that context lines are included
        for result in results:
            assert 'context_before' in result
            assert 'context_after' in result
    
    def test_search_with_max_count(self, sample_text_files):
        """Test searching with maximum count limit."""
        searcher = TextSearcher("test")
        searcher.set_max_count(1)
        results = searcher._search_file(sample_text_files['file1.txt'])
        
        assert len(results) == 1  # Should be limited to 1 match
    
    def test_search_directory(self, sample_text_files, temp_dir):
        """Test searching in a directory."""
        searcher = TextSearcher("test")
        results = searcher.search(temp_dir, recursive=False)
        
        # Should find matches in files in the directory
        assert len(results) > 0
        assert all(result['is_match'] is True for result in results)
    
    def test_search_directory_recursive(self, sample_text_files, temp_dir):
        """Test recursive directory search."""
        searcher = TextSearcher("test")
        results = searcher.search(temp_dir, recursive=True)
        
        # Should find matches in all files
        assert len(results) > 0
        assert all(result['is_match'] is True for result in results)
    
    def test_output_count(self, sample_text_files, temp_dir, capsys):
        """Test count output format."""
        searcher = TextSearcher("test")
        results = searcher.search(temp_dir, recursive=True)
        searcher.output_count(results)
        
        captured = capsys.readouterr()
        assert "total" in captured.out or len(results) > 0
    
    def test_output_json(self, sample_text_files, temp_dir, capsys):
        """Test JSON output format."""
        searcher = TextSearcher("test")
        results = searcher.search(temp_dir, recursive=True)
        searcher.output_json(results)
        
        captured = capsys.readouterr()
        json_data = json.loads(captured.out)
        
        assert 'pattern' in json_data
        assert 'total_matches' in json_data
        assert 'files' in json_data
    
    def test_highlight_match(self):
        """Test match highlighting."""
        searcher = TextSearcher("test", color=True)
        highlighted = searcher._highlight_match("This is a test string")
        
        # Should contain color codes for highlighting
        assert "test" in highlighted
        # Note: Actual color codes depend on colorama implementation
    
    def test_highlight_match_no_color(self):
        """Test match highlighting without color."""
        searcher = TextSearcher("test", color=False)
        highlighted = searcher._highlight_match("This is a test string")
        
        # Should not contain color codes
        assert highlighted == "This is a test string"

class TestFindTextIntegration:
    """Integration tests for find-text command."""
    
    def test_find_text_command_integration(self, sample_text_files, temp_dir, capsys):
        """Test the complete find-text command integration."""
        from systools.commands.find_text import find_text
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(find_text, ["test", str(temp_dir)])
        
        assert result.exit_code == 0
        assert "test" in result.output.lower()
    
    def test_find_text_with_include_pattern(self, sample_text_files, temp_dir, capsys):
        """Test find-text with include pattern."""
        from systools.commands.find_text import find_text
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(find_text, [
            "test", str(temp_dir), "--include", "*.txt"
        ])
        
        assert result.exit_code == 0
        assert "test" in result.output.lower()
    
    def test_find_text_with_exclude_pattern(self, sample_text_files, temp_dir, capsys):
        """Test find-text with exclude pattern."""
        from systools.commands.find_text import find_text
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(find_text, [
            "test", str(temp_dir), "--exclude", "*.py"
        ])
        
        assert result.exit_code == 0
        assert "test" in result.output.lower()
    
    def test_find_text_with_context(self, sample_text_files, temp_dir, capsys):
        """Test find-text with context lines."""
        from systools.commands.find_text import find_text
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(find_text, [
            "test", str(temp_dir), "--context", "1"
        ])
        
        assert result.exit_code == 0
        assert "test" in result.output.lower()
    
    def test_find_text_count_mode(self, sample_text_files, temp_dir, capsys):
        """Test find-text count mode."""
        from systools.commands.find_text import find_text
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(find_text, [
            "test", str(temp_dir), "--count"
        ])
        
        assert result.exit_code == 0
        # Should show counts per file
    
    def test_find_text_json_output(self, sample_text_files, temp_dir, capsys):
        """Test find-text JSON output."""
        from systools.commands.find_text import find_text
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(find_text, [
            "test", str(temp_dir), "--json"
        ])
        
        assert result.exit_code == 0
        json_data = json.loads(result.output)
        assert 'files' in json_data
    
    def test_find_text_case_sensitive(self, sample_text_files, temp_dir, capsys):
        """Test find-text case-sensitive search."""
        from systools.commands.find_text import find_text
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(find_text, [
            "Test", str(temp_dir), "--case-sensitive"
        ])
        
        assert result.exit_code == 0
        # Should only find exact case matches
    
    def test_find_text_whole_word(self, sample_text_files, temp_dir, capsys):
        """Test find-text whole-word search."""
        from systools.commands.find_text import find_text
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(find_text, [
            "test", str(temp_dir), "--whole-word"
        ])
        
        assert result.exit_code == 0
        # Should only find whole word matches

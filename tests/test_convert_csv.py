"""
Tests for the convert-csv command.
"""

import pytest
from pathlib import Path
from systools.commands.convert_csv import CSVConverter
import tempfile
import json
import csv

class TestCSVConverter:
    """Test cases for CSVConverter class."""
    
    def test_csv_converter_initialization(self):
        """Test CSVConverter initialization."""
        converter = CSVConverter()
        assert converter.input_format == 'auto'
        assert converter.output_format == 'csv'
        assert converter.delimiter == ','
        assert converter.quote_char == '"'
        assert converter.header is True
        assert converter.encoding == 'utf-8'
    
    def test_get_default_delimiter(self):
        """Test getting default delimiter for output format."""
        converter = CSVConverter()
        
        assert converter._get_default_delimiter('csv') == ','
        assert converter._get_default_delimiter('tsv') == '\t'
        assert converter._get_default_delimiter('json') is None
        assert converter._get_default_delimiter('table') is None
    
    def test_detect_format_csv(self, sample_csv_file):
        """Test format detection for CSV files."""
        converter = CSVConverter()
        format_type = converter._detect_format(sample_csv_file)
        assert format_type == 'csv'
    
    def test_detect_format_json(self, sample_json_file):
        """Test format detection for JSON files."""
        converter = CSVConverter()
        format_type = converter._detect_format(sample_json_file)
        assert format_type == 'json'
    
    def test_detect_format_by_extension(self, temp_dir):
        """Test format detection by file extension."""
        converter = CSVConverter()
        
        # Test TSV file
        tsv_file = temp_dir / "test.tsv"
        tsv_file.write_text("col1\tcol2\nval1\tval2\n")
        assert converter._detect_format(tsv_file) == 'tsv'
        
        # Test unknown extension
        unknown_file = temp_dir / "test.unknown"
        unknown_file.write_text("some content\n")
        assert converter._detect_format(unknown_file) == 'csv'  # Default fallback
    
    def test_load_csv_file(self, sample_csv_file):
        """Test loading CSV file."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        data = converter._load_csv(sample_csv_file)
        
        assert len(data) == 4  # 4 data rows
        assert converter.headers == ['name', 'age', 'city', 'country']
        assert data[0]['name'] == 'John'
        assert data[0]['age'] == '25'
    
    def test_load_csv_file_no_header(self, temp_dir):
        """Test loading CSV file without header."""
        csv_file = temp_dir / "no_header.csv"
        csv_file.write_text("John,25,New York\nJane,30,London\n")
        
        converter = CSVConverter()
        converter.input_format = 'csv'
        converter.header = False
        data = converter._load_csv(csv_file)
        
        assert len(data) == 2
        assert converter.headers == ['col_0', 'col_1', 'col_2']
        assert data[0]['col_0'] == 'John'
    
    def test_load_json_file(self, sample_json_file):
        """Test loading JSON file."""
        converter = CSVConverter()
        converter.input_format = 'json'
        data = converter._load_json(sample_json_file)
        
        assert len(data) == 3
        assert converter.headers == ['name', 'age', 'city']
        assert data[0]['name'] == 'John'
        assert data[0]['age'] == 25
    
    def test_load_json_dict(self, temp_dir):
        """Test loading JSON file with dictionary."""
        json_file = temp_dir / "dict.json"
        json_file.write_text('{"key1": "value1", "key2": "value2"}')
        
        converter = CSVConverter()
        converter.input_format = 'json'
        data = converter._load_json(json_file)
        
        assert len(data) == 2
        assert converter.headers == ['key', 'value']
        assert data[0]['key'] == 'key1'
        assert data[0]['value'] == 'value1'
    
    def test_validate_data(self, sample_csv_file):
        """Test data validation."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        data = converter._load_csv(sample_csv_file)
        
        # Should not raise any exceptions
        converter.validate_data(data)
    
    def test_validate_empty_data(self):
        """Test validation of empty data."""
        converter = CSVConverter()
        
        # Should handle empty data gracefully
        converter.validate_data([])
    
    def test_filter_data(self, sample_csv_file):
        """Test data filtering."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        data = converter._load_csv(sample_csv_file)
        
        # Filter by age > 25
        filtered_data = converter.filter_data(data, "age > 25")
        
        assert len(filtered_data) == 2  # Jane (30) and Bob (35)
        assert all(int(row['age']) > 25 for row in filtered_data)
    
    def test_select_columns(self, sample_csv_file):
        """Test column selection."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        data = converter._load_csv(sample_csv_file)
        
        selected_data = converter.select_columns(data, "name,age")
        
        assert len(selected_data) == 4
        assert converter.headers == ['name', 'age']
        assert all('name' in row and 'age' in row for row in selected_data)
        assert all('city' not in row for row in selected_data)
    
    def test_select_nonexistent_columns(self, sample_csv_file):
        """Test selecting non-existent columns."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        data = converter._load_csv(sample_csv_file)
        
        with pytest.raises(ValueError, match="Columns not found"):
            converter.select_columns(data, "nonexistent,column")
    
    def test_sort_data(self, sample_csv_file):
        """Test data sorting."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        data = converter._load_csv(sample_csv_file)
        
        sorted_data = converter.sort_data(data, "age")
        
        assert len(sorted_data) == 4
        ages = [int(row['age']) for row in sorted_data]
        assert ages == sorted(ages)
    
    def test_sort_data_reverse(self, sample_csv_file):
        """Test data sorting in reverse order."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        data = converter._load_csv(sample_csv_file)
        
        sorted_data = converter.sort_data(data, "age", reverse=True)
        
        assert len(sorted_data) == 4
        ages = [int(row['age']) for row in sorted_data]
        assert ages == sorted(ages, reverse=True)
    
    def test_sort_nonexistent_column(self, sample_csv_file):
        """Test sorting by non-existent column."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        data = converter._load_csv(sample_csv_file)
        
        with pytest.raises(ValueError, match="Sort column 'nonexistent' not found"):
            converter.sort_data(data, "nonexistent")
    
    def test_preview_data(self, sample_csv_file, capsys):
        """Test data preview."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        data = converter._load_csv(sample_csv_file)
        
        converter.preview_data(data)
        
        captured = capsys.readouterr()
        assert "Row 1:" in captured.out
        assert "John" in captured.out
    
    def test_preview_data_table_format(self, sample_csv_file, capsys):
        """Test data preview in table format."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        converter.output_format = 'table'
        data = converter._load_csv(sample_csv_file)
        
        converter.preview_data(data)
        
        captured = capsys.readouterr()
        assert "name" in captured.out
        assert "age" in captured.out
    
    def test_output_to_stdout_csv(self, sample_csv_file, capsys):
        """Test CSV output to stdout."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        data = converter._load_csv(sample_csv_file)
        
        converter.output_to_stdout(data)
        
        captured = capsys.readouterr()
        assert "name,age,city,country" in captured.out
        assert "John,25,New York,USA" in captured.out
    
    def test_output_to_stdout_json(self, sample_csv_file, capsys):
        """Test JSON output to stdout."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        converter.output_format = 'json'
        data = converter._load_csv(sample_csv_file)
        
        converter.output_to_stdout(data)
        
        captured = capsys.readouterr()
        json_data = json.loads(captured.out)
        assert len(json_data) == 4
        assert json_data[0]['name'] == 'John'
    
    def test_save_file_csv(self, sample_csv_file, temp_dir):
        """Test saving CSV file."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        data = converter._load_csv(sample_csv_file)
        
        output_file = temp_dir / "output.csv"
        converter.save_file(data, output_file)
        
        assert output_file.exists()
        content = output_file.read_text()
        assert "name,age,city,country" in content
        assert "John,25,New York,USA" in content
    
    def test_save_file_json(self, sample_csv_file, temp_dir):
        """Test saving JSON file."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        converter.output_format = 'json'
        data = converter._load_csv(sample_csv_file)
        
        output_file = temp_dir / "output.json"
        converter.save_file(data, output_file)
        
        assert output_file.exists()
        json_data = json.loads(output_file.read_text())
        assert len(json_data) == 4
        assert json_data[0]['name'] == 'John'
    
    def test_save_file_table(self, sample_csv_file, temp_dir):
        """Test saving table format file."""
        converter = CSVConverter()
        converter.input_format = 'csv'
        converter.output_format = 'table'
        data = converter._load_csv(sample_csv_file)
        
        output_file = temp_dir / "output.txt"
        converter.save_file(data, output_file)
        
        assert output_file.exists()
        content = output_file.read_text()
        assert "name" in content
        assert "age" in content

class TestConvertCSVIntegration:
    """Integration tests for convert-csv command."""
    
    def test_convert_csv_command_integration(self, sample_csv_file, temp_dir, capsys):
        """Test the complete convert-csv command integration."""
        from systools.commands.convert_csv import convert_csv
        from click.testing import CliRunner
        
        output_file = temp_dir / "output.json"
        runner = CliRunner()
        result = runner.invoke(convert_csv, [
            str(sample_csv_file), str(output_file), "--output-format", "json"
        ])
        
        assert result.exit_code == 0
        assert output_file.exists()
    
    def test_convert_csv_preview(self, sample_csv_file, capsys):
        """Test convert-csv preview mode."""
        from systools.commands.convert_csv import convert_csv
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(convert_csv, [
            str(sample_csv_file), "-", "--preview"
        ])
        
        assert result.exit_code == 0
        assert "John" in result.output
    
    def test_convert_csv_with_filter(self, sample_csv_file, temp_dir, capsys):
        """Test convert-csv with filter."""
        from systools.commands.convert_csv import convert_csv
        from click.testing import CliRunner
        
        output_file = temp_dir / "filtered.csv"
        runner = CliRunner()
        result = runner.invoke(convert_csv, [
            str(sample_csv_file), str(output_file), "--filter", "age > 25"
        ])
        
        assert result.exit_code == 0
        assert output_file.exists()
        
        # Check that only rows with age > 25 are included
        with open(output_file, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert len(rows) == 2  # Jane and Bob
            assert all(int(row['age']) > 25 for row in rows)
    
    def test_convert_csv_with_select(self, sample_csv_file, temp_dir, capsys):
        """Test convert-csv with column selection."""
        from systools.commands.convert_csv import convert_csv
        from click.testing import CliRunner
        
        output_file = temp_dir / "selected.csv"
        runner = CliRunner()
        result = runner.invoke(convert_csv, [
            str(sample_csv_file), str(output_file), "--select", "name,age"
        ])
        
        assert result.exit_code == 0
        assert output_file.exists()
        
        # Check that only selected columns are included
        with open(output_file, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert all('name' in row and 'age' in row for row in rows)
            assert all('city' not in row for row in rows)
    
    def test_convert_csv_with_sort(self, sample_csv_file, temp_dir, capsys):
        """Test convert-csv with sorting."""
        from systools.commands.convert_csv import convert_csv
        from click.testing import CliRunner
        
        output_file = temp_dir / "sorted.csv"
        runner = CliRunner()
        result = runner.invoke(convert_csv, [
            str(sample_csv_file), str(output_file), "--sort", "age"
        ])
        
        assert result.exit_code == 0
        assert output_file.exists()
        
        # Check that data is sorted by age
        with open(output_file, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            ages = [int(row['age']) for row in rows]
            assert ages == sorted(ages)
    
    def test_convert_csv_stdout_output(self, sample_csv_file, capsys):
        """Test convert-csv output to stdout."""
        from systools.commands.convert_csv import convert_csv
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(convert_csv, [
            str(sample_csv_file), "-", "--output-format", "json"
        ])
        
        assert result.exit_code == 0
        json_data = json.loads(result.output)
        assert len(json_data) == 4
        assert json_data[0]['name'] == 'John'
    
    def test_convert_csv_validation(self, sample_csv_file, capsys):
        """Test convert-csv with validation."""
        from systools.commands.convert_csv import convert_csv
        from click.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(convert_csv, [
            str(sample_csv_file), "-", "--validate"
        ])
        
        assert result.exit_code == 0
        assert "Validation complete" in result.output

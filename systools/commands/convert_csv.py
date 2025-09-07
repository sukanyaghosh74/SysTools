#!/usr/bin/env python3
"""
CSV Converter Command

This module provides functionality to convert CSV files between different formats
and perform various data transformations and validations.
"""

import csv
import sys
import json
from pathlib import Path
import click
from colorama import Fore, Style
from tabulate import tabulate

@click.command()
@click.argument('input_file', type=click.Path(exists=True, path_type=Path))
@click.argument('output_file', type=click.Path(path_type=Path))
@click.option('--input-format', '-if', type=click.Choice(['csv', 'tsv', 'json', 'auto']), 
              default='auto', help='Input file format (auto-detect if not specified)')
@click.option('--output-format', '-of', type=click.Choice(['csv', 'tsv', 'json', 'table']), 
              default='csv', help='Output file format')
@click.option('--delimiter', '-d', default=',', help='Input delimiter (for CSV/TSV)')
@click.option('--output-delimiter', '-od', help='Output delimiter (defaults to format-specific)')
@click.option('--quote-char', '-q', default='"', help='Quote character for CSV')
@click.option('--escape-char', '-e', default='\\', help='Escape character for CSV')
@click.option('--header/--no-header', default=True, help='Treat first row as header')
@click.option('--encoding', default='utf-8', help='File encoding')
@click.option('--preview', '-p', is_flag=True, help='Preview first 10 rows without saving')
@click.option('--validate', '-v', is_flag=True, help='Validate data integrity')
@click.option('--filter', '-f', help='Filter rows by condition (e.g., "age > 18")')
@click.option('--select', '-s', help='Select specific columns (comma-separated)')
@click.option('--sort', help='Sort by column name')
@click.option('--reverse', is_flag=True, help='Reverse sort order')
@click.option('--limit', '-l', type=int, help='Limit number of rows to process')
def convert_csv(input_file, output_file, input_format, output_format, delimiter, 
                output_delimiter, quote_char, escape_char, header, encoding, 
                preview, validate, filter_expr, select, sort, reverse, limit):
    """
    Convert CSV files between different formats with data transformation options.
    
    INPUT_FILE: Path to the input file
    OUTPUT_FILE: Path to the output file (use '-' for stdout)
    
    Examples:
        systools convert-csv data.csv data.json --output-format json
        systools convert-csv input.tsv output.csv --input-format tsv --preview
        systools convert-csv data.csv - --filter "age > 18" --select "name,age"
    """
    try:
        converter = CSVConverter(
            input_format=input_format,
            output_format=output_format,
            delimiter=delimiter,
            output_delimiter=output_delimiter,
            quote_char=quote_char,
            escape_char=escape_char,
            header=header,
            encoding=encoding
        )
        
        # Load and process data
        data = converter.load_file(input_file)
        
        if validate:
            converter.validate_data(data)
        
        if filter_expr:
            data = converter.filter_data(data, filter_expr)
        
        if select:
            data = converter.select_columns(data, select)
        
        if sort:
            data = converter.sort_data(data, sort, reverse)
        
        if limit:
            data = data[:limit]
        
        if preview:
            converter.preview_data(data)
        else:
            if str(output_file) == '-':
                converter.output_to_stdout(data)
            else:
                converter.save_file(data, output_file)
                click.echo(f"Converted {len(data)} rows to {output_file}")
                
    except Exception as e:
        click.echo(f"{Fore.RED}Error converting file: {e}", err=True)
        sys.exit(1)

class CSVConverter:
    """CSV converter with data transformation capabilities."""
    
    def __init__(self, input_format='auto', output_format='csv', delimiter=',',
                 output_delimiter=None, quote_char='"', escape_char='\\',
                 header=True, encoding='utf-8'):
        self.input_format = input_format
        self.output_format = output_format
        self.delimiter = delimiter
        self.output_delimiter = output_delimiter or self._get_default_delimiter(output_format)
        self.quote_char = quote_char
        self.escape_char = escape_char
        self.header = header
        self.encoding = encoding
        self.headers = []
        self.data = []
    
    def _get_default_delimiter(self, format_type):
        """Get default delimiter for output format."""
        delimiters = {
            'csv': ',',
            'tsv': '\t',
            'json': None,
            'table': None
        }
        return delimiters.get(format_type, ',')
    
    def load_file(self, file_path):
        """Load data from file based on input format."""
        if self.input_format == 'auto':
            self.input_format = self._detect_format(file_path)
        
        if self.input_format == 'json':
            return self._load_json(file_path)
        else:
            return self._load_csv(file_path)
    
    def _detect_format(self, file_path):
        """Auto-detect file format based on extension and content."""
        suffix = file_path.suffix.lower()
        
        if suffix == '.json':
            return 'json'
        elif suffix == '.tsv':
            return 'tsv'
        elif suffix == '.csv':
            return 'csv'
        else:
            # Try to detect by content
            try:
                with open(file_path, 'r', encoding=self.encoding) as f:
                    first_line = f.readline().strip()
                    if first_line.startswith('{') or first_line.startswith('['):
                        return 'json'
                    elif '\t' in first_line:
                        return 'tsv'
                    else:
                        return 'csv'
            except:
                return 'csv'
    
    def _load_json(self, file_path):
        """Load data from JSON file."""
        with open(file_path, 'r', encoding=self.encoding) as f:
            json_data = json.load(f)
        
        if isinstance(json_data, list):
            if json_data and isinstance(json_data[0], dict):
                self.headers = list(json_data[0].keys())
                return json_data
            else:
                raise ValueError("JSON must contain a list of objects")
        elif isinstance(json_data, dict):
            # Convert dict to list of key-value pairs
            self.headers = ['key', 'value']
            return [{'key': k, 'value': v} for k, v in json_data.items()]
        else:
            raise ValueError("Unsupported JSON format")
    
    def _load_csv(self, file_path):
        """Load data from CSV/TSV file."""
        delimiter = '\t' if self.input_format == 'tsv' else self.delimiter
        
        with open(file_path, 'r', encoding=self.encoding, newline='') as f:
            reader = csv.DictReader(f, delimiter=delimiter, quotechar=self.quote_char)
            
            if self.header:
                self.headers = reader.fieldnames or []
            else:
                # Generate generic headers
                first_row = next(reader, None)
                if first_row:
                    self.headers = [f'col_{i}' for i in range(len(first_row))]
                    # Reset file pointer and read again
                    f.seek(0)
                    reader = csv.DictReader(f, delimiter=delimiter, quotechar=self.quote_char,
                                          fieldnames=self.headers)
            
            data = list(reader)
        
        return data
    
    def validate_data(self, data):
        """Validate data integrity."""
        if not data:
            click.echo(f"{Fore.YELLOW}Warning: No data to validate")
            return
        
        # Check for consistent column count
        expected_cols = len(self.headers)
        for i, row in enumerate(data):
            if len(row) != expected_cols:
                click.echo(f"{Fore.YELLOW}Warning: Row {i+1} has {len(row)} columns, expected {expected_cols}")
        
        # Check for empty values
        empty_count = 0
        for row in data:
            for key, value in row.items():
                if not value or value.strip() == '':
                    empty_count += 1
        
        if empty_count > 0:
            click.echo(f"{Fore.YELLOW}Warning: Found {empty_count} empty values")
        
        click.echo(f"{Fore.GREEN}Validation complete: {len(data)} rows, {expected_cols} columns")
    
    def filter_data(self, data, filter_expr):
        """Filter data based on expression."""
        # Simple filter implementation - can be extended
        filtered_data = []
        
        for row in data:
            if self._evaluate_filter(row, filter_expr):
                filtered_data.append(row)
        
        click.echo(f"Filtered {len(data)} rows to {len(filtered_data)} rows")
        return filtered_data
    
    def _evaluate_filter(self, row, filter_expr):
        """Evaluate filter expression for a row."""
        # Simple implementation - supports basic comparisons
        # This could be extended with a proper expression parser
        
        # Replace column names with values
        expr = filter_expr
        for key, value in row.items():
            # Handle string values
            if isinstance(value, str) and not value.isdigit():
                expr = expr.replace(key, f"'{value}'")
            else:
                expr = expr.replace(key, str(value))
        
        try:
            # Simple evaluation - be careful with security in production
            return eval(expr)
        except:
            # If evaluation fails, assume the filter doesn't match
            return False
    
    def select_columns(self, data, columns):
        """Select specific columns from data."""
        column_list = [col.strip() for col in columns.split(',')]
        
        # Validate columns exist
        missing_cols = [col for col in column_list if col not in self.headers]
        if missing_cols:
            raise ValueError(f"Columns not found: {missing_cols}")
        
        selected_data = []
        for row in data:
            selected_row = {col: row[col] for col in column_list}
            selected_data.append(selected_row)
        
        self.headers = column_list
        click.echo(f"Selected {len(column_list)} columns: {', '.join(column_list)}")
        return selected_data
    
    def sort_data(self, data, sort_column, reverse=False):
        """Sort data by specified column."""
        if sort_column not in self.headers:
            raise ValueError(f"Sort column '{sort_column}' not found")
        
        def sort_key(row):
            value = row[sort_column]
            # Try to convert to number for proper sorting
            try:
                return float(value)
            except (ValueError, TypeError):
                return str(value)
        
        sorted_data = sorted(data, key=sort_key, reverse=reverse)
        click.echo(f"Sorted by '{sort_column}' ({'descending' if reverse else 'ascending'})")
        return sorted_data
    
    def preview_data(self, data):
        """Preview first 10 rows of data."""
        preview_rows = data[:10]
        
        if self.output_format == 'table':
            self._print_table(preview_rows)
        else:
            for i, row in enumerate(preview_rows, 1):
                click.echo(f"Row {i}: {row}")
        
        if len(data) > 10:
            click.echo(f"... and {len(data) - 10} more rows")
    
    def _print_table(self, data):
        """Print data in table format."""
        if not data:
            click.echo("No data to display")
            return
        
        # Convert to list of lists for tabulate
        table_data = []
        for row in data:
            table_data.append([row.get(header, '') for header in self.headers])
        
        table = tabulate(table_data, headers=self.headers, tablefmt='grid')
        click.echo(table)
    
    def output_to_stdout(self, data):
        """Output data to stdout."""
        if self.output_format == 'json':
            json.dump(data, sys.stdout, indent=2, default=str)
        elif self.output_format == 'table':
            self._print_table(data)
        else:
            # CSV/TSV output
            writer = csv.DictWriter(
                sys.stdout,
                fieldnames=self.headers,
                delimiter=self.output_delimiter,
                quotechar=self.quote_char
            )
            writer.writeheader()
            writer.writerows(data)
    
    def save_file(self, data, output_file):
        """Save data to file."""
        if self.output_format == 'json':
            with open(output_file, 'w', encoding=self.encoding) as f:
                json.dump(data, f, indent=2, default=str)
        elif self.output_format == 'table':
            with open(output_file, 'w', encoding=self.encoding) as f:
                table = tabulate(
                    [[row.get(header, '') for header in self.headers] for row in data],
                    headers=self.headers,
                    tablefmt='grid'
                )
                f.write(table)
        else:
            # CSV/TSV output
            with open(output_file, 'w', encoding=self.encoding, newline='') as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=self.headers,
                    delimiter=self.output_delimiter,
                    quotechar=self.quote_char
                )
                writer.writeheader()
                writer.writerows(data)

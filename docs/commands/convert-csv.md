# convert-csv Command

The `convert-csv` command provides powerful CSV file conversion capabilities with support for multiple formats, data transformation, filtering, and validation.

## Usage

```bash
systools convert-csv <input_file> <output_file> [OPTIONS]
```

## Arguments

- `<input_file>` - Path to the input file
- `<output_file>` - Path to the output file (use '-' for stdout)

## Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--input-format` | `-if` | Input file format (csv, tsv, json, auto) | auto |
| `--output-format` | `-of` | Output file format (csv, tsv, json, table) | csv |
| `--delimiter` | `-d` | Input delimiter (for CSV/TSV) | , |
| `--output-delimiter` | `-od` | Output delimiter | format-specific |
| `--quote-char` | `-q` | Quote character for CSV | " |
| `--escape-char` | `-e` | Escape character for CSV | \ |
| `--header` | | Treat first row as header | True |
| `--no-header` | | Don't treat first row as header | False |
| `--encoding` | | File encoding | utf-8 |
| `--preview` | `-p` | Preview first 10 rows without saving | False |
| `--validate` | `-v` | Validate data integrity | False |
| `--filter` | `-f` | Filter rows by condition | None |
| `--select` | `-s` | Select specific columns | None |
| `--sort` | | Sort by column name | None |
| `--reverse` | | Reverse sort order | False |
| `--limit` | `-l` | Limit number of rows to process | None |

## Examples

### Basic Conversion

```bash
# Convert CSV to JSON
systools convert-csv data.csv data.json --output-format json

# Convert TSV to CSV
systools convert-csv data.tsv data.csv --input-format tsv

# Convert JSON to CSV
systools convert-csv data.json data.csv --input-format json

# Auto-detect input format
systools convert-csv data.csv data.json --output-format json
```

### Format Options

```bash
# Specify input format
systools convert-csv data.tsv output.csv --input-format tsv

# Specify output format
systools convert-csv data.csv output.json --output-format json

# Convert to table format
systools convert-csv data.csv output.txt --output-format table
```

### Delimiter Options

```bash
# Custom input delimiter
systools convert-csv data.txt output.csv --delimiter "|"

# Custom output delimiter
systools convert-csv data.csv output.txt --output-delimiter "\t"

# Semicolon-delimited input
systools convert-csv data.csv output.json --delimiter ";" --output-format json
```

### Data Transformation

```bash
# Filter rows
systools convert-csv data.csv filtered.csv --filter "age > 18"

# Select specific columns
systools convert-csv data.csv selected.csv --select "name,age,email"

# Sort data
systools convert-csv data.csv sorted.csv --sort "age"

# Sort in reverse order
systools convert-csv data.csv sorted.csv --sort "age" --reverse

# Limit rows
systools convert-csv data.csv limited.csv --limit 100
```

### Preview and Validation

```bash
# Preview data without saving
systools convert-csv data.csv - --preview

# Validate data integrity
systools convert-csv data.csv output.csv --validate

# Preview with validation
systools convert-csv data.csv - --preview --validate
```

### Complex Transformations

```bash
# Multiple transformations
systools convert-csv data.csv output.csv --filter "age > 18" --select "name,age" --sort "age" --limit 50

# Filter and convert to JSON
systools convert-csv data.csv output.json --filter "status = 'active'" --output-format json

# Select, sort, and limit
systools convert-csv data.csv output.csv --select "name,email,phone" --sort "name" --limit 100
```

### Output to stdout

```bash
# Output to stdout
systools convert-csv data.csv - --output-format json

# Pipe to other commands
systools convert-csv data.csv - --output-format json | jq '.[] | select(.age > 18)'

# Preview with formatting
systools convert-csv data.csv - --preview --output-format table
```

## Supported Formats

### Input Formats

#### CSV (Comma-Separated Values)
- Default format
- Comma-separated values
- Optional header row
- Quote character support

#### TSV (Tab-Separated Values)
- Tab-separated values
- Similar to CSV but with tabs
- Common in data exchange

#### JSON (JavaScript Object Notation)
- Array of objects
- Object with key-value pairs
- Nested structures supported

### Output Formats

#### CSV
- Standard comma-separated format
- Configurable delimiter
- Quote character support

#### TSV
- Tab-separated format
- Good for spreadsheet import
- Preserves formatting

#### JSON
- Structured data format
- Array of objects
- Easy to parse programmatically

#### Table
- Human-readable table format
- Grid layout
- Good for terminal display

## Data Transformation

### Filtering

Filter rows based on conditions:

```bash
# Numeric comparisons
systools convert-csv data.csv output.csv --filter "age > 18"
systools convert-csv data.csv output.csv --filter "salary >= 50000"
systools convert-csv data.csv output.csv --filter "score < 80"

# String comparisons
systools convert-csv data.csv output.csv --filter "status = 'active'"
systools convert-csv data.csv output.csv --filter "name != 'John'"

# Multiple conditions
systools convert-csv data.csv output.csv --filter "age > 18 AND status = 'active'"
```

### Column Selection

Select specific columns:

```bash
# Single column
systools convert-csv data.csv output.csv --select "name"

# Multiple columns
systools convert-csv data.csv output.csv --select "name,age,email"

# All columns (default)
systools convert-csv data.csv output.csv
```

### Sorting

Sort data by column:

```bash
# Sort by single column
systools convert-csv data.csv output.csv --sort "age"

# Sort in reverse order
systools convert-csv data.csv output.csv --sort "age" --reverse

# Sort by name (alphabetical)
systools convert-csv data.csv output.csv --sort "name"
```

### Limiting

Limit number of rows:

```bash
# Limit to first 100 rows
systools convert-csv data.csv output.csv --limit 100

# Combine with sorting
systools convert-csv data.csv output.csv --sort "age" --limit 50
```

## File Handling

### Encoding

Specify file encoding:

```bash
# UTF-8 (default)
systools convert-csv data.csv output.csv --encoding utf-8

# Latin-1
systools convert-csv data.csv output.csv --encoding latin-1

# UTF-16
systools convert-csv data.csv output.csv --encoding utf-16
```

### Headers

Handle header rows:

```bash
# With headers (default)
systools convert-csv data.csv output.csv --header

# Without headers
systools convert-csv data.csv output.csv --no-header

# Auto-detect headers
systools convert-csv data.csv output.csv
```

## Validation

### Data Integrity

Validate data before processing:

```bash
# Basic validation
systools convert-csv data.csv output.csv --validate

# Validation with preview
systools convert-csv data.csv - --preview --validate
```

Validation checks:
- Consistent column count
- Empty value detection
- Data type consistency
- Format compliance

## Use Cases

### Data Analysis

```bash
# Convert for analysis
systools convert-csv raw_data.csv analysis.json --output-format json

# Filter active users
systools convert-csv users.csv active_users.csv --filter "status = 'active'"

# Get top performers
systools convert-csv performance.csv top_performers.csv --sort "score" --reverse --limit 10
```

### Data Migration

```bash
# Convert between formats
systools convert-csv legacy_data.csv new_format.json --output-format json

# Standardize format
systools convert-csv data.tsv standard.csv --input-format tsv

# Clean and convert
systools convert-csv messy_data.csv clean_data.csv --validate --filter "name != ''"
```

### Reporting

```bash
# Generate reports
systools convert-csv data.csv report.txt --output-format table --preview

# Filter for specific period
systools convert-csv data.csv monthly_report.csv --filter "date >= '2023-01-01'"

# Summary data
systools convert-csv data.csv summary.csv --select "category,amount" --sort "amount" --reverse
```

### Integration

```bash
# Prepare data for APIs
systools convert-csv data.csv api_data.json --output-format json --select "id,name,email"

# Database import
systools convert-csv data.csv db_import.csv --filter "status = 'active'" --select "id,name,email"

# Spreadsheet export
systools convert-csv data.csv spreadsheet.csv --output-format csv --sort "name"
```

## Performance Considerations

### Large Files
- Uses streaming processing for memory efficiency
- Processes files row by row
- Supports files of any size

### Memory Usage
- Minimal memory footprint
- No loading entire file into memory
- Efficient data structures

### Processing Speed
- Optimized for common operations
- Fast filtering and sorting
- Efficient format conversion

## Error Handling

### Common Errors

1. **File not found**
   - Check file path
   - Verify file exists
   - Check permissions

2. **Invalid format**
   - Verify input format
   - Check delimiter settings
   - Use auto-detection

3. **Data validation errors**
   - Check data consistency
   - Verify column names
   - Use validation mode

4. **Permission errors**
   - Check file permissions
   - Verify output directory
   - Run with appropriate privileges

### Debug Mode

```bash
# Enable validation for debugging
systools convert-csv data.csv output.csv --validate --preview

# Check format detection
systools convert-csv data.csv - --preview --input-format auto
```

## Integration

### With Other Commands

```bash
# Pipe to other tools
systools convert-csv data.csv - --output-format json | jq '.[] | select(.age > 18)'

# Use with find-text for file discovery
systools find-text "\.csv$" . --include "*.csv" | xargs -I {} systools convert-csv {} {}.json --output-format json
```

### In Scripts

```bash
#!/bin/bash
# Process multiple CSV files
for file in *.csv; do
    systools convert-csv "$file" "${file%.csv}.json" --output-format json --validate
done
```

### With CI/CD

```bash
# Validate data in pipeline
systools convert-csv data.csv - --validate --preview

# Convert for deployment
systools convert-csv config.csv config.json --output-format json
```

## Troubleshooting

### Common Issues

1. **Format detection fails**
   - Use explicit format specification
   - Check file content
   - Verify delimiter settings

2. **Filter not working**
   - Check column names
   - Verify data types
   - Use simple conditions first

3. **Performance issues**
   - Use more specific filters
   - Limit results
   - Check file size

4. **Encoding problems**
   - Specify correct encoding
   - Check file encoding
   - Use UTF-8 when possible

### Best Practices

1. **Always validate data**
   ```bash
   systools convert-csv data.csv output.csv --validate
   ```

2. **Use preview for large files**
   ```bash
   systools convert-csv data.csv - --preview --limit 10
   ```

3. **Specify formats explicitly**
   ```bash
   systools convert-csv data.csv output.json --input-format csv --output-format json
   ```

4. **Test with small samples**
   ```bash
   systools convert-csv data.csv - --preview --limit 5
   ```

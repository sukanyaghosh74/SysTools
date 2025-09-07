# log-parse Command

The `log-parse` command provides powerful log file parsing and filtering capabilities with support for various log formats, filtering options, and output formats.

## Usage

```bash
systools log-parse <log_file> [OPTIONS]
```

## Arguments

- `<log_file>` - Path to the log file to parse

## Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--pattern` | `-p` | Regex pattern to filter log entries | None |
| `--level` | `-l` | Filter by log level (DEBUG, INFO, WARNING, ERROR, CRITICAL) | None |
| `--time-range` | `-t` | Time range filter | None |
| `--count` | `-c` | Limit number of results | None |
| `--tail` | | Show only the last N entries (use with --count) | False |
| `--json` | | Output in JSON format | False |
| `--color` | | Enable colored output | True |
| `--no-color` | | Disable colored output | False |
| `--verbose` | `-v` | Verbose output with line numbers | False |

## Examples

### Basic Usage

```bash
# Parse a log file
systools log-parse /var/log/syslog

# Parse with verbose output
systools log-parse /var/log/syslog --verbose
```

### Filtering by Log Level

```bash
# Show only ERROR messages
systools log-parse /var/log/syslog --level ERROR

# Show only WARNING and ERROR messages
systools log-parse /var/log/syslog --level WARNING
systools log-parse /var/log/syslog --level ERROR
```

### Pattern Matching

```bash
# Find entries containing "connection"
systools log-parse /var/log/syslog --pattern "connection"

# Find entries matching regex pattern
systools log-parse /var/log/syslog --pattern "connection.*failed"

# Case-insensitive pattern matching
systools log-parse /var/log/syslog --pattern "(?i)error"
```

### Time Range Filtering

```bash
# Filter by absolute time range
systools log-parse /var/log/syslog --time-range "2023-01-01,2023-01-02"

# Filter by relative time (last hour)
systools log-parse /var/log/syslog --time-range "last-1h"

# Filter by relative time (last 30 minutes)
systools log-parse /var/log/syslog --time-range "last-30m"

# Filter by relative time (last 2 days)
systools log-parse /var/log/syslog --time-range "last-2d"
```

### Limiting Results

```bash
# Show only first 10 results
systools log-parse /var/log/syslog --count 10

# Show only last 10 results
systools log-parse /var/log/syslog --count 10 --tail

# Show last 50 ERROR messages
systools log-parse /var/log/syslog --level ERROR --count 50 --tail
```

### Output Formats

```bash
# JSON output
systools log-parse /var/log/syslog --json

# JSON output with filtering
systools log-parse /var/log/syslog --level ERROR --json

# Disable colored output
systools log-parse /var/log/syslog --no-color

# Verbose output with line numbers
systools log-parse /var/log/syslog --verbose
```

### Complex Filtering

```bash
# Multiple filters combined
systools log-parse /var/log/syslog --level ERROR --pattern "database" --count 20

# Time range with pattern matching
systools log-parse /var/log/syslog --time-range "last-1h" --pattern "timeout"

# Tail with pattern matching
systools log-parse /var/log/syslog --pattern "failed" --count 10 --tail
```

## Supported Log Formats

The log parser automatically detects and supports various timestamp formats:

- `2023-01-01 10:00:00` (ISO format)
- `01/01/2023 10:00:00` (US format)
- `Jan 01 10:00:00` (Syslog format)
- `01-01 10:00:00` (Short format)

## Log Levels

Supported log levels (case-insensitive):

- `DEBUG` - Debug information
- `INFO` - General information
- `WARNING` - Warning messages
- `ERROR` - Error messages
- `CRITICAL` - Critical errors

## Time Range Formats

### Absolute Time Range
```
YYYY-MM-DD,YYYY-MM-DD
```
Example: `2023-01-01,2023-01-02`

### Relative Time Range
```
last-Nh    # Last N hours
last-Nm    # Last N minutes
last-Nd    # Last N days
```
Examples: `last-1h`, `last-30m`, `last-2d`

## Output Formats

### Text Output
Default human-readable format with optional coloring:

```
Found 5 matching log entries:
--------------------------------------------------
Line 1: 2023-01-01 10:00:00 INFO Application started
Line 2: 2023-01-01 10:00:01 ERROR Database connection failed
Line 3: 2023-01-01 10:00:02 WARNING Retrying connection...
```

### JSON Output
Structured JSON format for programmatic use:

```json
{
  "file": "/var/log/syslog",
  "total_entries": 5,
  "entries": [
    {
      "line_number": 1,
      "content": "2023-01-01 10:00:00 INFO Application started",
      "timestamp": "2023-01-01T10:00:00",
      "level": "INFO"
    }
  ]
}
```

## Error Handling

The command handles various error conditions:

- **File not found**: Clear error message with file path
- **Permission denied**: Appropriate error message
- **Invalid regex**: Validation error with pattern details
- **Invalid time range**: Format validation with examples
- **Empty files**: Graceful handling with informative message

## Performance Considerations

- **Large files**: Uses streaming processing for memory efficiency
- **Complex patterns**: Regex compilation is cached for performance
- **Time filtering**: Optimized timestamp parsing
- **Memory usage**: Processes files line by line to minimize memory footprint

## Use Cases

### System Administration
```bash
# Monitor system errors
systools log-parse /var/log/syslog --level ERROR --tail --count 20

# Check for specific issues
systools log-parse /var/log/syslog --pattern "disk.*full" --time-range "last-1h"
```

### Application Debugging
```bash
# Find application errors
systools log-parse /var/log/app.log --level ERROR --json

# Monitor specific functionality
systools log-parse /var/log/app.log --pattern "database.*connection" --verbose
```

### Security Analysis
```bash
# Check for failed login attempts
systools log-parse /var/log/auth.log --pattern "Failed password" --count 50

# Monitor suspicious activity
systools log-parse /var/log/syslog --pattern "(?i)(hack|attack|intrusion)" --time-range "last-24h"
```

### Log Analysis
```bash
# Export errors for analysis
systools log-parse /var/log/app.log --level ERROR --json > errors.json

# Find patterns in logs
systools log-parse /var/log/app.log --pattern "timeout" --count 100 --tail
```

## Integration

### With Other Commands
```bash
# Pipe to other tools
systools log-parse /var/log/syslog --level ERROR | grep "database"

# Use with find-text for complex analysis
systools find-text "error" /var/log --include "*.log" | xargs -I {} systools log-parse {} --level ERROR
```

### In Scripts
```bash
#!/bin/bash
# Monitor log for errors
ERRORS=$(systools log-parse /var/log/app.log --level ERROR --count 1 --json)
if [ "$ERRORS" != "null" ]; then
    echo "Errors detected in application log"
    # Send alert
fi
```

## Troubleshooting

### Common Issues

1. **No matches found**
   - Check if the log file exists and is readable
   - Verify the pattern or level filter
   - Try without filters to see all entries

2. **Invalid regex pattern**
   - Use proper regex syntax
   - Escape special characters
   - Test patterns with simple examples first

3. **Time range not working**
   - Check timestamp format in your log file
   - Use proper time range format
   - Verify the time zone

4. **Performance issues**
   - Use more specific filters
   - Limit results with --count
   - Consider using --tail for recent entries

### Debug Mode
```bash
# Enable verbose output for debugging
systools log-parse /var/log/syslog --verbose --pattern "test"
```

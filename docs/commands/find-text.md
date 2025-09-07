# find-text Command

The `find-text` command provides advanced text search capabilities with support for pattern matching, file filtering, context display, and multiple output formats.

## Usage

```bash
systools find-text <pattern> <path> [OPTIONS]
```

## Arguments

- `<pattern>` - The text pattern to search for (supports regex)
- `<path>` - File or directory to search in

## Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--recursive` | `-r` | Search recursively in subdirectories | True |
| `--case-sensitive` | `-s` | Case-sensitive search | False |
| `--whole-word` | `-w` | Match whole words only | False |
| `--include` | `-i` | Include only files matching pattern | None |
| `--exclude` | `-e` | Exclude files matching pattern | None |
| `--exclude-dir` | | Exclude directories | None |
| `--count` | `-c` | Show count of matches per file | False |
| `--line-number` | `-n` | Show line numbers | False |
| `--context` | `-C` | Show N lines of context around matches | 0 |
| `--max-count` | `-m` | Stop after N matches per file | None |
| `--color` | | Enable colored output | True |
| `--no-color` | | Disable colored output | False |
| `--json` | | Output in JSON format | False |
| `--verbose` | `-v` | Verbose output | False |

## Examples

### Basic Usage

```bash
# Search for text in current directory
systools find-text "error" .

# Search in specific directory
systools find-text "TODO" /path/to/project

# Search in specific file
systools find-text "function" script.py
```

### Pattern Matching

```bash
# Simple text search
systools find-text "error" /var/log

# Regex pattern matching
systools find-text "error|warning|critical" /var/log

# Case-sensitive search
systools find-text "Error" /var/log --case-sensitive

# Whole word matching
systools find-text "error" /var/log --whole-word
```

### File Filtering

```bash
# Include only Python files
systools find-text "import" . --include "*.py"

# Include multiple file types
systools find-text "TODO" . --include "*.py" --include "*.js"

# Exclude log files
systools find-text "error" . --exclude "*.log"

# Exclude multiple file types
systools find-text "debug" . --exclude "*.log" --exclude "*.tmp"
```

### Directory Filtering

```bash
# Exclude common directories
systools find-text "config" . --exclude-dir ".git" --exclude-dir "node_modules"

# Exclude build directories
systools find-text "function" . --exclude-dir "build" --exclude-dir "dist"
```

### Context and Line Numbers

```bash
# Show line numbers
systools find-text "error" /var/log --line-number

# Show context around matches
systools find-text "error" /var/log --context 2

# Show context with line numbers
systools find-text "error" /var/log --context 2 --line-number
```

### Limiting Results

```bash
# Limit matches per file
systools find-text "error" /var/log --max-count 5

# Show only count of matches
systools find-text "error" /var/log --count

# Limit total results
systools find-text "TODO" . --max-count 10
```

### Output Formats

```bash
# JSON output
systools find-text "error" /var/log --json

# JSON with context
systools find-text "error" /var/log --json --context 2

# Disable colored output
systools find-text "error" /var/log --no-color

# Verbose output
systools find-text "error" /var/log --verbose
```

### Complex Searches

```bash
# Multiple filters combined
systools find-text "function" . --include "*.py" --exclude "test_*" --context 1

# Case-sensitive whole word search
systools find-text "Error" . --case-sensitive --whole-word --line-number

# Search with exclusions
systools find-text "TODO" . --include "*.py" --exclude-dir ".git" --exclude-dir "venv"
```

## Pattern Syntax

### Basic Patterns
- `error` - Literal text "error"
- `error|warning` - "error" OR "warning"
- `error.*failed` - "error" followed by "failed"
- `^error` - "error" at start of line
- `error$` - "error" at end of line

### Regex Patterns
- `\d+` - One or more digits
- `\w+` - One or more word characters
- `\s+` - One or more whitespace characters
- `[0-9]+` - One or more digits (character class)
- `(error|warning)` - Grouping with alternation

### Escaping Special Characters
- `\.` - Literal dot
- `\*` - Literal asterisk
- `\+` - Literal plus
- `\?` - Literal question mark
- `\(` - Literal parenthesis

## File Pattern Matching

### Include Patterns
- `*.py` - All Python files
- `*.{py,js,ts}` - Python, JavaScript, and TypeScript files
- `test_*.py` - Python files starting with "test_"
- `*_test.py` - Python files ending with "_test"
- `config.*` - Files starting with "config"

### Exclude Patterns
- `*.log` - Exclude log files
- `*.tmp` - Exclude temporary files
- `*.bak` - Exclude backup files
- `*~` - Exclude editor backup files

## Output Formats

### Text Output
Default human-readable format with optional coloring:

```
File: /var/log/app.log
Line 10: 2023-01-01 10:00:00 ERROR Database connection failed
Line 15: 2023-01-01 10:00:05 ERROR Retry attempt failed

File: /var/log/syslog
Line 25: 2023-01-01 10:00:10 ERROR System error detected
```

### Count Output
Shows match counts per file:

```
   2 /var/log/app.log
   1 /var/log/syslog
   3 total
```

### JSON Output
Structured JSON format for programmatic use:

```json
{
  "pattern": "error",
  "total_matches": 3,
  "files": {
    "/var/log/app.log": [
      {
        "line_number": 10,
        "content": "2023-01-01 10:00:00 ERROR Database connection failed",
        "context_before": [],
        "context_after": []
      }
    ]
  }
}
```

## Performance Considerations

### Large Files
- Uses streaming processing for memory efficiency
- Processes files line by line
- Supports files of any size

### Large Directories
- Recursive search is optimized
- Directory exclusion reduces search scope
- File pattern filtering improves performance

### Complex Patterns
- Regex compilation is cached
- Simple patterns are faster than complex ones
- Consider using more specific patterns

## Use Cases

### Code Analysis
```bash
# Find TODO comments
systools find-text "TODO|FIXME" . --include "*.py" --line-number

# Find function definitions
systools find-text "^def " . --include "*.py" --line-number

# Find imports
systools find-text "^import " . --include "*.py" --line-number
```

### Log Analysis
```bash
# Find errors in logs
systools find-text "error" /var/log --include "*.log" --line-number

# Find specific patterns
systools find-text "connection.*failed" /var/log --include "*.log"

# Count occurrences
systools find-text "warning" /var/log --include "*.log" --count
```

### Configuration Management
```bash
# Find configuration values
systools find-text "password" /etc --include "*.conf" --line-number

# Find commented lines
systools find-text "^#" /etc --include "*.conf" --line-number

# Find specific settings
systools find-text "timeout" /etc --include "*.conf" --context 2
```

### Documentation
```bash
# Find documentation references
systools find-text "see.*README" . --include "*.md" --line-number

# Find code examples
systools find-text "```" . --include "*.md" --context 1

# Find broken links
systools find-text "http://" . --include "*.md" --line-number
```

## Integration

### With Other Commands
```bash
# Pipe to other tools
systools find-text "error" /var/log | grep "database"

# Use with log-parse for complex analysis
systools find-text "ERROR" /var/log --include "*.log" | xargs -I {} systools log-parse {} --level ERROR
```

### In Scripts
```bash
#!/bin/bash
# Check for errors in code
ERRORS=$(systools find-text "error" . --include "*.py" --count)
if [ "$ERRORS" -gt 0 ]; then
    echo "Found $ERRORS errors in Python code"
    # Send notification
fi
```

### With CI/CD
```bash
# Check for hardcoded secrets
systools find-text "password.*=" . --include "*.py" --exclude-dir "tests"

# Check for debug statements
systools find-text "print.*debug" . --include "*.py" --exclude-dir "tests"
```

## Troubleshooting

### Common Issues

1. **No matches found**
   - Check if the path exists and is readable
   - Verify the pattern syntax
   - Try a simpler pattern first
   - Check file permissions

2. **Pattern not working**
   - Verify regex syntax
   - Escape special characters
   - Test with simple patterns first
   - Use --verbose for debugging

3. **Performance issues**
   - Use more specific file patterns
   - Exclude unnecessary directories
   - Limit results with --max-count
   - Use --count for overview

4. **Permission errors**
   - Check file and directory permissions
   - Run with appropriate privileges
   - Exclude inaccessible directories

### Debug Mode
```bash
# Enable verbose output for debugging
systools find-text "test" . --verbose --include "*.py"

# Test pattern with simple example
systools find-text "test" /tmp/test.txt --verbose
```

### Performance Tips

1. **Use specific file patterns**
   ```bash
   # Good: Specific file types
   systools find-text "error" . --include "*.py"
   
   # Avoid: Searching all files
   systools find-text "error" .
   ```

2. **Exclude unnecessary directories**
   ```bash
   # Good: Exclude build directories
   systools find-text "function" . --exclude-dir "build" --exclude-dir "dist"
   ```

3. **Use appropriate context**
   ```bash
   # Good: Minimal context when not needed
   systools find-text "error" . --context 0
   
   # Use context only when needed
   systools find-text "error" . --context 2
   ```

4. **Limit results when possible**
   ```bash
   # Good: Limit matches per file
   systools find-text "error" . --max-count 10
   ```

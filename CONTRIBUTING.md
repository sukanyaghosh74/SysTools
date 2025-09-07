# Contributing to SysTools

Thank you for your interest in contributing to SysTools! This document provides guidelines and information for contributors.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contributing Guidelines](#contributing-guidelines)
- [Code Style](#code-style)
- [Testing](#testing)
- [Documentation](#documentation)
- [Submitting Changes](#submitting-changes)
- [Release Process](#release-process)

## Code of Conduct

This project adheres to a code of conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to systools@example.com.

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Git
- Docker (optional, for containerized development)
- Make (for build-helper functionality)

### Fork and Clone

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/sukanyaghosh74/systools.git
   cd systools
   ```

3. Add the upstream repository:
   ```bash
   git remote add upstream https://github.com/sukanyaghosh74/systools.git
   ```

## Development Setup

### Python Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e .

# Install development dependencies
pip install -r requirements.txt
pip install pytest pytest-cov black flake8 mypy isort
```

### Docker Environment

```bash
# Build development image
docker build -f docker/Dockerfile.dev -t systools:dev .

# Run development container
docker run -it --rm -v $(pwd):/app systools:dev bash
```

### Verify Setup

```bash
# Test installation
systools --help

# Run tests
pytest tests/ -v

# Run shell tests
./tests/test_shell.sh
```

## Contributing Guidelines

### Types of Contributions

We welcome several types of contributions:

- **Bug fixes**: Fix existing issues
- **New features**: Add new functionality
- **Documentation**: Improve documentation
- **Tests**: Add or improve tests
- **Performance**: Optimize existing code
- **Security**: Improve security

### Before You Start

1. Check existing issues and pull requests
2. Create an issue for significant changes
3. Discuss major changes with maintainers
4. Ensure your changes align with project goals

### Branch Naming

Use descriptive branch names:

- `feature/log-parser-improvements`
- `bugfix/csv-conversion-error`
- `docs/update-readme`
- `test/add-integration-tests`

## Code Style

### Python Code

Follow PEP 8 with these additional guidelines:

```python
# Use type hints
def process_file(file_path: Path, options: Dict[str, Any]) -> List[str]:
    """Process a file with given options.
    
    Args:
        file_path: Path to the file to process
        options: Dictionary of processing options
        
    Returns:
        List of processed lines
        
    Raises:
        FileNotFoundError: If file doesn't exist
    """
    pass

# Use meaningful variable names
user_input = input("Enter filename: ")
processed_data = []

# Use constants for magic numbers
MAX_FILE_SIZE = 1024 * 1024  # 1MB
DEFAULT_TIMEOUT = 30
```

### Bash Code

Follow shell scripting best practices:

```bash
#!/bin/bash
set -euo pipefail

# Use descriptive variable names
LOG_FILE="/var/log/application.log"
MAX_LINES=1000

# Use functions for complex logic
process_log_file() {
    local file_path="$1"
    local max_lines="$2"
    
    if [[ ! -f "$file_path" ]]; then
        echo "Error: File not found: $file_path" >&2
        return 1
    fi
    
    tail -n "$max_lines" "$file_path"
}
```

### Code Formatting

```bash
# Format Python code
black .

# Sort imports
isort .

# Format bash scripts (if using shfmt)
shfmt -w systools/bash_tools/*.sh
```

## Testing

### Test Structure

```
tests/
├── conftest.py              # Pytest configuration and fixtures
├── test_log_parse.py        # Tests for log-parse command
├── test_find_text.py        # Tests for find-text command
├── test_convert_csv.py      # Tests for convert-csv command
├── test_bash_tools.py       # Tests for bash tools
├── test_cli_integration.py  # Integration tests
└── test_shell.sh           # Shell-based test harness
```

### Writing Tests

#### Python Tests

```python
def test_log_parser_basic_functionality(sample_log_file):
    """Test basic log parser functionality."""
    parser = LogParser(sample_log_file)
    results = parser.parse()
    
    assert len(results) > 0
    assert all('line_number' in result for result in results)
    assert all('content' in result for result in results)

def test_log_parser_with_filters(sample_log_file):
    """Test log parser with filters."""
    parser = LogParser(sample_log_file)
    parser.add_level_filter("ERROR")
    results = parser.parse()
    
    assert len(results) == 1
    assert "ERROR" in results[0]['content']
```

#### Shell Tests

```bash
test_sys_info_basic_execution() {
    local script_path="$BASH_TOOLS_DIR/sys_info.sh"
    
    run_test "sys-info basic execution" "'$script_path' >/dev/null 2>&1"
    run_test "sys-info JSON output" "'$script_path' --json >/dev/null 2>&1"
}
```

### Running Tests

```bash
# Run all Python tests
pytest tests/ -v

# Run specific test file
pytest tests/test_log_parse.py -v

# Run with coverage
pytest tests/ --cov=systools --cov-report=html

# Run shell tests
./tests/test_shell.sh

# Run integration tests
pytest tests/test_cli_integration.py -v
```

### Test Requirements

- All new code must have tests
- Tests should be fast and reliable
- Use fixtures for common test data
- Mock external dependencies
- Test both success and failure cases

## Documentation

### Code Documentation

- Add docstrings to all public functions
- Include type hints
- Document command-line options
- Provide usage examples

### User Documentation

- Update README.md for new features
- Add command examples
- Document configuration options
- Update installation instructions

### API Documentation

```python
def parse_log_file(file_path: Path, filters: List[Filter]) -> List[LogEntry]:
    """Parse a log file with specified filters.
    
    This function reads a log file and applies the given filters to extract
    relevant log entries. It supports various filter types including pattern
    matching, time ranges, and log levels.
    
    Args:
        file_path: Path to the log file to parse
        filters: List of filter objects to apply
        
    Returns:
        List of LogEntry objects matching the filters
        
    Raises:
        FileNotFoundError: If the log file doesn't exist
        PermissionError: If the file cannot be read
        ValueError: If the file format is invalid
        
    Example:
        >>> filters = [LevelFilter("ERROR"), PatternFilter("connection.*failed")]
        >>> entries = parse_log_file(Path("/var/log/app.log"), filters)
        >>> for entry in entries:
        ...     print(f"{entry.timestamp}: {entry.message}")
    """
    pass
```

## Submitting Changes

### Pull Request Process

1. **Create a branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**:
   - Write code following style guidelines
   - Add tests for new functionality
   - Update documentation
   - Ensure all tests pass

3. **Commit your changes**:
   ```bash
   git add .
   git commit -m "Add feature: brief description"
   ```

4. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

5. **Create a pull request**:
   - Use the PR template
   - Provide a clear description
   - Link related issues
   - Request reviews from maintainers

### Commit Message Format

Use conventional commit format:

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test changes
- `chore`: Maintenance tasks

Examples:
```
feat(log-parse): add time range filtering
fix(convert-csv): handle empty CSV files
docs(readme): update installation instructions
test(find-text): add integration tests
```

### Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] New tests added
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No breaking changes (or documented)

## Related Issues
Closes #123
```

## Release Process

### Version Numbering

We use semantic versioning (MAJOR.MINOR.PATCH):

- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Steps

1. **Update version** in `setup.py` and `systools/__init__.py`
2. **Update changelog** with new features and fixes
3. **Create release tag**:
   ```bash
   git tag -a v1.0.0 -m "Release version 1.0.0"
   git push origin v1.0.0
   ```
4. **GitHub Actions** will automatically:
   - Build and test the package
   - Publish to PyPI
   - Build and push Docker images
   - Create GitHub release

### Pre-release Testing

Before releasing:

```bash
# Run full test suite
pytest tests/ -v
./tests/test_shell.sh

# Test installation
pip install -e .
systools --help

# Test Docker build
docker build -t systools:test .
docker run --rm systools:test --help
```

## Getting Help

### Communication Channels

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and discussions
- **Email**: systools@example.com for private matters

### Resources

- [Python Style Guide](https://pep8.org/)
- [Click Documentation](https://click.palletsprojects.com/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)

## Recognition

Contributors will be recognized in:

- CONTRIBUTORS.md file
- Release notes
- Project documentation
- GitHub contributors list

Thank you for contributing to SysTools! 🎉

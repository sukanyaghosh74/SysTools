# SysTools

[![CI/CD Pipeline](https://github.com/sukanyaghosh74/systools/workflows/CI/CD%20Pipeline/badge.svg)](https://github.com/sukanyaghosh74/systools/actions)
[![Security Scan](https://github.com/sukanyaghosh74/systools/workflows/Security%20Scan/badge.svg)](https://github.com/sukanyaghosh74/systools/actions)
[![Docker Build](https://github.com/sukanyaghosh74/systools/workflows/Docker%20Build%20and%20Push/badge.svg)](https://github.com/sukanyaghosh74/systools/actions)
[![PyPI version](https://badge.fury.io/py/systools.svg)](https://badge.fury.io/py/systools)
[![Docker Hub](https://img.shields.io/docker/v/systools/systools?label=docker)](https://hub.docker.com/r/systools/systools)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

A collection of Linux/Bash CLI utilities for debugging, data wrangling, log parsing, and build automation. SysTools provides a modular, extensible toolkit where each utility is its own command, packaged into a single CLI application.

## 🚀 Features

### Python-based Utilities
- **`log-parse`** - Parse and filter log files with regex patterns, time ranges, and log levels
- **`find-text`** - Advanced text search with context, filtering, and multiple output formats
- **`convert-csv`** - Convert CSV files between formats with data transformation options

### Bash-based Utilities
- **`sys-info`** - Comprehensive system information including OS, CPU, memory, and network details
- **`disk-usage`** - Human-readable disk usage analysis with largest files and directories
- **`build-helper`** - Build automation wrapper for Makefiles with dependency checking

### Key Features
- 🐍 **Python 3.8+** with Click framework for command grouping
- 🐚 **Bash scripts** for system-level operations
- 🐳 **Docker support** for containerized execution
- 🧪 **Comprehensive testing** with Pytest and shell tests
- 🔄 **CI/CD pipeline** with GitHub Actions
- 📦 **pip-installable** Python package
- 🎨 **Colored output** with cross-platform support
- 📊 **JSON output** for programmatic use
- 🔍 **Advanced filtering** and search capabilities

## 📦 Installation

### From PyPI (Recommended)

```bash
pip install systools
```

### From Source

```bash
git clone https://github.com/sukanyaghosh74/systools.git
cd systools
pip install -e .
```

### Using Docker

```bash
# Pull the latest image
docker pull systools/systools:latest

# Run a command
docker run --rm systools/systools --help
```

## 🚀 Quick Start

```bash
# Show all available commands
systools --help

# Get system information
systools sys-info

# Parse log files
systools log-parse /var/log/syslog --level ERROR

# Search for text patterns
systools find-text "error" /var/log --include "*.log"

# Convert CSV files
systools convert-csv data.csv output.json --output-format json

# Check disk usage
systools disk-usage --verbose

# Build automation
systools build-helper --check-deps
```

## 📚 Command Reference

### log-parse

Parse and filter log files with various options.

```bash
systools log-parse <log_file> [OPTIONS]

Options:
  --pattern, -p TEXT     Regex pattern to filter log entries
  --level, -l [DEBUG|INFO|WARNING|ERROR|CRITICAL]
                         Filter by log level
  --time-range, -t TEXT  Time range filter (e.g., "2023-01-01,2023-01-02" or "last-1h")
  --count, -c INTEGER    Limit number of results
  --tail                Show only the last N entries
  --json                Output in JSON format
  --color/--no-color    Enable/disable colored output
  --verbose, -v         Verbose output with line numbers

Examples:
  systools log-parse /var/log/syslog --level ERROR
  systools log-parse app.log --pattern "connection.*failed" --count 10
  systools log-parse access.log --time-range "last-1h" --tail
```

### find-text

Search for text patterns in files and directories.

```bash
systools find-text <pattern> <path> [OPTIONS]

Options:
  --recursive, -r        Search recursively in subdirectories
  --case-sensitive, -s   Case-sensitive search
  --whole-word, -w       Match whole words only
  --include, -i TEXT     Include only files matching pattern (e.g., "*.py")
  --exclude, -e TEXT     Exclude files matching pattern (e.g., "*.log")
  --exclude-dir TEXT     Exclude directories (e.g., ".git", "node_modules")
  --count, -c            Show count of matches per file
  --line-number, -n      Show line numbers
  --context, -C INTEGER  Show N lines of context around matches
  --max-count, -m INTEGER
                         Stop after N matches per file
  --color/--no-color     Enable/disable colored output
  --json                 Output in JSON format
  --verbose, -v          Verbose output

Examples:
  systools find-text "error" /var/log --include "*.log"
  systools find-text "TODO|FIXME" . --include "*.py" --line-number
  systools find-text "function.*\(" . --include "*.js" --context 2
```

### convert-csv

Convert CSV files between different formats with data transformation options.

```bash
systools convert-csv <input_file> <output_file> [OPTIONS]

Options:
  --input-format, -if [csv|tsv|json|auto]
                         Input file format (auto-detect if not specified)
  --output-format, -of [csv|tsv|json|table]
                         Output file format
  --delimiter, -d TEXT   Input delimiter (for CSV/TSV)
  --output-delimiter, -od TEXT
                         Output delimiter (defaults to format-specific)
  --quote-char, -q TEXT  Quote character for CSV
  --escape-char, -e TEXT
                         Escape character for CSV
  --header/--no-header   Treat first row as header
  --encoding TEXT        File encoding
  --preview, -p          Preview first 10 rows without saving
  --validate, -v         Validate data integrity
  --filter, -f TEXT      Filter rows by condition (e.g., "age > 18")
  --select, -s TEXT      Select specific columns (comma-separated)
  --sort TEXT            Sort by column name
  --reverse              Reverse sort order
  --limit, -l INTEGER    Limit number of rows to process

Examples:
  systools convert-csv data.csv data.json --output-format json
  systools convert-csv input.tsv output.csv --input-format tsv --preview
  systools convert-csv data.csv - --filter "age > 18" --select "name,age"
```

### sys-info

Display comprehensive system information.

```bash
systools sys-info [OPTIONS]

Options:
  --verbose, -v          Show detailed information
  --json, -j             Output in JSON format
  --quick, -q            Quick mode (basic info only)
  --help, -h             Show help message

Examples:
  systools sys-info                # Basic system information
  systools sys-info --verbose      # Detailed system information
  systools sys-info --json         # Output in JSON format
  systools sys-info --quick        # Quick overview only
```

### disk-usage

Display human-readable disk usage summary.

```bash
systools disk-usage [PATH] [OPTIONS]

Options:
  --verbose, -v          Show detailed information
  --json, -j             Output in JSON format
  --largest, -l          Show largest directories and files
  --inodes, -i           Show inode usage information
  --sort, -s             Sort filesystems by size
  --threshold, -t INTEGER
                         Set usage threshold for warnings (default: 80)
  --help, -h             Show help message

Examples:
  systools disk-usage                           # Basic disk usage
  systools disk-usage --verbose                 # Detailed disk usage
  systools disk-usage --largest /home           # Show largest files in /home
  systools disk-usage --json                    # Output in JSON format
  systools disk-usage --threshold 90            # Warn at 90% usage
```

### build-helper

Automation wrapper for Makefiles and build processes.

```bash
systools build-helper [TARGET] [OPTIONS]

Options:
  --verbose, -v          Enable verbose output
  --clean, -c            Clean build artifacts before building
  --parallel, -p         Enable parallel builds
  --jobs, -j INTEGER     Number of parallel jobs (default: 4)
  --makefile, -f TEXT    Use specified Makefile (default: Makefile)
  --dir, -d TEXT         Build directory (default: .)
  --output, -o TEXT      Output directory for build artifacts
  --dry-run, -n          Show what would be built without building
  --check-deps, -k       Check build dependencies
  --install-deps, -i     Install build dependencies
  --targets, -t          Show available Makefile targets
  --help, -h             Show help message

Examples:
  systools build-helper                           # Build default target
  systools build-helper --clean --parallel        # Clean and build with parallel jobs
  systools build-helper --check-deps              # Check build dependencies
  systools build-helper --targets                 # Show available targets
  systools build-helper --dry-run test            # Show what test target would do
  systools build-helper --jobs 8 release          # Build release target with 8 jobs
```

## 🐳 Docker Usage

### Basic Usage

```bash
# Run with system access (for sys-info, disk-usage)
docker run --rm -v /proc:/proc:ro -v /sys:/sys:ro systools/systools sys-info

# Run with log access
docker run --rm -v /var/log:/var/log:ro systools/systools log-parse /var/log/syslog --level ERROR

# Run with file system access
docker run --rm -v /home:/home:ro systools/systools find-text "error" /home --include "*.log"
```

### Docker Compose

```bash
# Run basic container
docker-compose up systools

# Run development environment
docker-compose --profile dev up systools-dev

# Run tests
docker-compose --profile test up systools-test
```

## 🧪 Testing

### Run Python Tests

```bash
# Install test dependencies
pip install -r requirements.txt
pip install pytest pytest-cov

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=systools --cov-report=html
```

### Run Shell Tests

```bash
# Make scripts executable
chmod +x tests/test_shell.sh
chmod +x systools/bash_tools/*.sh

# Run shell tests
./tests/test_shell.sh
```

### Run All Tests

```bash
# Using Docker Compose
docker-compose --profile test up systools-test

# Using pytest
pytest tests/ -v --tb=short
```

## 🔧 Development

### Setup Development Environment

```bash
# Clone repository
git clone https://github.com/sukanyaghosh74/systools.git
cd systools

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e .

# Install development dependencies
pip install -r requirements.txt
pip install pytest pytest-cov black flake8 mypy
```

### Code Quality

```bash
# Format code
black .

# Sort imports
isort .

# Lint code
flake8 .

# Type checking
mypy systools/
```

### Adding New Commands

1. **Python Commands**: Add to `systools/commands/`
2. **Bash Commands**: Add to `systools/bash_tools/`
3. **Tests**: Add corresponding tests in `tests/`
4. **Documentation**: Update README.md and command help

## 📊 Performance

SysTools is optimized for performance:

- **Fast startup**: Minimal dependencies and efficient imports
- **Memory efficient**: Streaming processing for large files
- **Parallel processing**: Multi-threaded operations where applicable
- **Caching**: Intelligent caching for repeated operations

## 🔒 Security

Security features include:

- **Input validation**: All inputs are validated and sanitized
- **Safe file operations**: Read-only access by default
- **No code execution**: No arbitrary code execution capabilities
- **Dependency scanning**: Regular security updates
- **Container security**: Non-root execution in Docker

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Workflow

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run the test suite
6. Submit a pull request

### Code Style

- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add docstrings for all public functions
- Include type hints where appropriate

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Click](https://click.palletsprojects.com/) - Python CLI framework
- [Colorama](https://github.com/tartley/colorama) - Cross-platform colored terminal text
- [Tabulate](https://github.com/astanin/python-tabulate) - Pretty-print tabular data
- [Pytest](https://pytest.org/) - Testing framework

## 📞 Support

- **Documentation**: [GitHub Wiki](https://github.com/sukanyaghosh74/systools/wiki)
- **Issues**: [GitHub Issues](https://github.com/sukanyaghosh74/systools/issues)
- **Discussions**: [GitHub Discussions](https://github.com/sukanyaghosh74/systools/discussions)
- **Email**: systools@example.com

## 🗺️ Roadmap

- [ ] Additional log formats support
- [ ] Real-time log monitoring
- [ ] Advanced data visualization
- [ ] Plugin system for custom commands
- [ ] Windows PowerShell support
- [ ] Web interface for remote monitoring
- [ ] Integration with popular CI/CD tools

---

**Made with ❤️ by the SysTools Contributors**

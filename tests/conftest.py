"""
Pytest configuration and fixtures for SysTools tests.
"""

import pytest
import tempfile
import os
from pathlib import Path
import sys

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)

@pytest.fixture
def sample_log_file(temp_dir):
    """Create a sample log file for testing."""
    log_content = """2023-01-01 10:00:00 INFO Application started
2023-01-01 10:00:01 DEBUG Loading configuration
2023-01-01 10:00:02 WARNING Configuration file not found, using defaults
2023-01-01 10:00:03 ERROR Failed to connect to database
2023-01-01 10:00:04 CRITICAL System shutdown required
2023-01-01 10:00:05 INFO Application stopped
"""
    log_file = temp_dir / "sample.log"
    log_file.write_text(log_content)
    return log_file

@pytest.fixture
def sample_csv_file(temp_dir):
    """Create a sample CSV file for testing."""
    csv_content = """name,age,city,country
John,25,New York,USA
Jane,30,London,UK
Bob,35,Paris,France
Alice,28,Berlin,Germany
"""
    csv_file = temp_dir / "sample.csv"
    csv_file.write_text(csv_content)
    return csv_file

@pytest.fixture
def sample_text_files(temp_dir):
    """Create sample text files for testing find-text functionality."""
    files = {}
    
    # Create multiple files with different content
    files['file1.txt'] = temp_dir / "file1.txt"
    files['file1.txt'].write_text("This is a test file with some content.\nIt contains multiple lines.\n")
    
    files['file2.txt'] = temp_dir / "file2.txt"
    files['file2.txt'].write_text("Another test file with different content.\nIt has some keywords like error and warning.\n")
    
    files['file3.py'] = temp_dir / "file3.py"
    files['file3.py'].write_text("#!/usr/bin/env python3\n# This is a Python file\ndef hello():\n    print('Hello, World!')\n")
    
    return files

@pytest.fixture
def mock_system_info():
    """Mock system information for testing."""
    return {
        'hostname': 'test-host',
        'os': 'Linux',
        'kernel': '5.4.0-test',
        'architecture': 'x86_64',
        'cpu_cores': 4,
        'memory_total': '8GB',
        'memory_used': '4GB',
        'disk_usage': '50%'
    }

@pytest.fixture
def sample_json_file(temp_dir):
    """Create a sample JSON file for testing."""
    json_content = """[
    {"name": "John", "age": 25, "city": "New York"},
    {"name": "Jane", "age": 30, "city": "London"},
    {"name": "Bob", "age": 35, "city": "Paris"}
]"""
    json_file = temp_dir / "sample.json"
    json_file.write_text(json_content)
    return json_file

@pytest.fixture
def sample_makefile(temp_dir):
    """Create a sample Makefile for testing build-helper."""
    makefile_content = """CC = gcc
CFLAGS = -Wall -Wextra -std=c99
TARGET = test_program
SOURCES = main.c utils.c
OBJECTS = $(SOURCES:.c=.o)

all: $(TARGET)

$(TARGET): $(OBJECTS)
\t$(CC) $(OBJECTS) -o $(TARGET)

%.o: %.c
\t$(CC) $(CFLAGS) -c $< -o $@

clean:
\trm -f $(OBJECTS) $(TARGET)

test: $(TARGET)
\t./$(TARGET)

install: $(TARGET)
\tcp $(TARGET) /usr/local/bin/

.PHONY: all clean test install
"""
    makefile = temp_dir / "Makefile"
    makefile.write_text(makefile_content)
    return makefile

@pytest.fixture
def sample_c_source(temp_dir):
    """Create sample C source files for testing build-helper."""
    # main.c
    main_c = temp_dir / "main.c"
    main_c.write_text("""#include <stdio.h>
#include "utils.h"

int main() {
    printf("Hello, World!\\n");
    print_info();
    return 0;
}
""")
    
    # utils.c
    utils_c = temp_dir / "utils.c"
    utils_c.write_text("""#include <stdio.h>
#include "utils.h"

void print_info() {
    printf("This is a utility function.\\n");
}
""")
    
    # utils.h
    utils_h = temp_dir / "utils.h"
    utils_h.write_text("""#ifndef UTILS_H
#define UTILS_H

void print_info();

#endif
""")
    
    return {
        'main.c': main_c,
        'utils.c': utils_c,
        'utils.h': utils_h
    }

# Test configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "bash: marks tests that require bash tools"
    )

def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers based on test names."""
    for item in items:
        # Add slow marker to tests that might take time
        if "integration" in item.nodeid or "bash" in item.nodeid:
            item.add_marker(pytest.mark.slow)
        
        # Add integration marker to integration tests
        if "integration" in item.nodeid:
            item.add_marker(pytest.mark.integration)
        
        # Add bash marker to bash tool tests
        if "bash" in item.nodeid:
            item.add_marker(pytest.mark.bash)

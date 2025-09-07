#!/bin/bash
#
# Shell-based test harness for SysTools Bash utilities
# 
# This script provides comprehensive testing for the Bash tools
# using shell scripting and common Unix utilities.
#

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Test configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BASH_TOOLS_DIR="$PROJECT_ROOT/systools/bash_tools"
TEST_TEMP_DIR=""
TESTS_PASSED=0
TESTS_FAILED=0
TESTS_TOTAL=0

# Function to print colored output
print_header() {
    echo -e "${BLUE}=== $1 ===${NC}"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_info() {
    echo -e "${BLUE}→${NC} $1"
}

# Function to run a test
run_test() {
    local test_name="$1"
    local test_command="$2"
    
    TESTS_TOTAL=$((TESTS_TOTAL + 1))
    print_info "Running: $test_name"
    
    if eval "$test_command"; then
        print_success "$test_name"
        TESTS_PASSED=$((TESTS_PASSED + 1))
        return 0
    else
        print_error "$test_name"
        TESTS_FAILED=$((TESTS_FAILED + 1))
        return 1
    fi
}

# Function to setup test environment
setup_test_env() {
    print_header "Setting up test environment"
    
    # Create temporary directory for tests
    TEST_TEMP_DIR=$(mktemp -d)
    print_info "Test directory: $TEST_TEMP_DIR"
    
    # Create test files
    cat > "$TEST_TEMP_DIR/test.log" << 'EOF'
2023-01-01 10:00:00 INFO Application started
2023-01-01 10:00:01 DEBUG Loading configuration
2023-01-01 10:00:02 WARNING Configuration file not found
2023-01-01 10:00:03 ERROR Failed to connect to database
2023-01-01 10:00:04 CRITICAL System shutdown required
EOF
    
    cat > "$TEST_TEMP_DIR/test.csv" << 'EOF'
name,age,city,country
John,25,New York,USA
Jane,30,London,UK
Bob,35,Paris,France
EOF
    
    cat > "$TEST_TEMP_DIR/Makefile" << 'EOF'
CC = gcc
CFLAGS = -Wall -Wextra -std=c99
TARGET = test_program
SOURCES = main.c
OBJECTS = $(SOURCES:.c=.o)

all: $(TARGET)

$(TARGET): $(OBJECTS)
	$(CC) $(OBJECTS) -o $(TARGET)

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -f $(OBJECTS) $(TARGET)

test: $(TARGET)
	./$(TARGET)

.PHONY: all clean test
EOF
    
    cat > "$TEST_TEMP_DIR/main.c" << 'EOF'
#include <stdio.h>

int main() {
    printf("Hello, World!\n");
    return 0;
}
EOF
    
    print_success "Test environment setup complete"
}

# Function to cleanup test environment
cleanup_test_env() {
    print_header "Cleaning up test environment"
    
    if [[ -n "$TEST_TEMP_DIR" && -d "$TEST_TEMP_DIR" ]]; then
        rm -rf "$TEST_TEMP_DIR"
        print_success "Test directory cleaned up"
    fi
}

# Function to test script existence and permissions
test_script_existence() {
    print_header "Testing script existence and permissions"
    
    local scripts=("sys_info.sh" "disk_usage.sh" "build_helper.sh")
    
    for script in "${scripts[@]}"; do
        local script_path="$BASH_TOOLS_DIR/$script"
        
        run_test "Script $script exists" "[[ -f '$script_path' ]]"
        run_test "Script $script is executable" "[[ -x '$script_path' ]]"
        run_test "Script $script has correct shebang" "head -1 '$script_path' | grep -q '^#!/bin/bash'"
    done
}

# Function to test script syntax
test_script_syntax() {
    print_header "Testing script syntax"
    
    local scripts=("sys_info.sh" "disk_usage.sh" "build_helper.sh")
    
    for script in "${scripts[@]}"; do
        local script_path="$BASH_TOOLS_DIR/$script"
        
        run_test "Script $script has valid syntax" "bash -n '$script_path'"
    done
}

# Function to test help functionality
test_help_functionality() {
    print_header "Testing help functionality"
    
    local scripts=("sys_info.sh" "disk_usage.sh" "build_helper.sh")
    
    for script in "${scripts[@]}"; do
        local script_path="$BASH_TOOLS_DIR/$script"
        
        run_test "Script $script shows help" "'$script_path' --help >/dev/null 2>&1"
        run_test "Script $script help contains title" "'$script_path' --help 2>&1 | grep -q 'SysTools'"
    done
}

# Function to test sys-info functionality
test_sys_info() {
    print_header "Testing sys-info functionality"
    
    local script_path="$BASH_TOOLS_DIR/sys_info.sh"
    
    run_test "sys-info basic execution" "'$script_path' >/dev/null 2>&1"
    run_test "sys-info verbose mode" "'$script_path' --verbose >/dev/null 2>&1"
    run_test "sys-info quick mode" "'$script_path' --quick >/dev/null 2>&1"
    run_test "sys-info JSON output" "'$script_path' --json >/dev/null 2>&1"
    run_test "sys-info JSON is valid" "'$script_path' --json 2>/dev/null | python3 -m json.tool >/dev/null 2>&1"
    run_test "sys-info contains system info" "'$script_path' 2>/dev/null | grep -q 'System Information'"
}

# Function to test disk-usage functionality
test_disk_usage() {
    print_header "Testing disk-usage functionality"
    
    local script_path="$BASH_TOOLS_DIR/disk_usage.sh"
    
    run_test "disk-usage basic execution" "'$script_path' >/dev/null 2>&1"
    run_test "disk-usage verbose mode" "'$script_path' --verbose >/dev/null 2>&1"
    run_test "disk-usage JSON output" "'$script_path' --json >/dev/null 2>&1"
    run_test "disk-usage JSON is valid" "'$script_path' --json 2>/dev/null | python3 -m json.tool >/dev/null 2>&1"
    run_test "disk-usage contains filesystem info" "'$script_path' 2>/dev/null | grep -q 'Filesystem'"
    run_test "disk-usage with inodes" "'$script_path' --inodes >/dev/null 2>&1"
    run_test "disk-usage largest files" "'$script_path' --largest '$TEST_TEMP_DIR' >/dev/null 2>&1"
}

# Function to test build-helper functionality
test_build_helper() {
    print_header "Testing build-helper functionality"
    
    local script_path="$BASH_TOOLS_DIR/build_helper.sh"
    
    run_test "build-helper check dependencies" "'$script_path' --check-deps >/dev/null 2>&1"
    run_test "build-helper show targets" "'$script_path' --targets --dir '$TEST_TEMP_DIR' >/dev/null 2>&1"
    run_test "build-helper dry run" "'$script_path' --dry-run --dir '$TEST_TEMP_DIR' >/dev/null 2>&1"
    run_test "build-helper clean" "'$script_path' --clean --dir '$TEST_TEMP_DIR' >/dev/null 2>&1"
    
    # Test actual build if make is available
    if command -v make >/dev/null 2>&1; then
        run_test "build-helper actual build" "'$script_path' --dir '$TEST_TEMP_DIR' >/dev/null 2>&1"
        run_test "build-helper test target" "'$script_path' test --dir '$TEST_TEMP_DIR' >/dev/null 2>&1"
    else
        print_warning "make not available, skipping build tests"
    fi
}

# Function to test error handling
test_error_handling() {
    print_header "Testing error handling"
    
    local scripts=("sys_info.sh" "disk_usage.sh" "build_helper.sh")
    
    for script in "${scripts[@]}"; do
        local script_path="$BASH_TOOLS_DIR/$script"
        
        run_test "Script $script handles invalid options" "! '$script_path' --invalid-option >/dev/null 2>&1"
    done
    
    # Test specific error cases
    run_test "disk-usage handles nonexistent path" "! '$BASH_TOOLS_DIR/disk_usage.sh' --largest '/nonexistent/path' >/dev/null 2>&1"
    run_test "build-helper handles nonexistent directory" "! '$BASH_TOOLS_DIR/build_helper.sh' --dir '/nonexistent/dir' >/dev/null 2>&1"
}

# Function to test performance
test_performance() {
    print_header "Testing performance"
    
    local scripts=("sys_info.sh" "disk_usage.sh")
    
    for script in "${scripts[@]}"; do
        local script_path="$BASH_TOOLS_DIR/$script"
        
        # Test that scripts complete within reasonable time
        run_test "Script $script completes quickly" "timeout 30 '$script_path' >/dev/null 2>&1"
    done
}

# Function to test output formats
test_output_formats() {
    print_header "Testing output formats"
    
    # Test JSON output validity
    run_test "sys-info JSON output is valid" "'$BASH_TOOLS_DIR/sys_info.sh' --json 2>/dev/null | python3 -m json.tool >/dev/null 2>&1"
    run_test "disk-usage JSON output is valid" "'$BASH_TOOLS_DIR/disk_usage.sh' --json 2>/dev/null | python3 -m json.tool >/dev/null 2>&1"
    
    # Test that JSON output contains expected fields
    run_test "sys-info JSON contains required fields" "'$BASH_TOOLS_DIR/sys_info.sh' --json 2>/dev/null | python3 -c 'import json, sys; data=json.load(sys.stdin); assert \"hostname\" in data and \"os\" in data'"
    run_test "disk-usage JSON contains required fields" "'$BASH_TOOLS_DIR/disk_usage.sh' --json 2>/dev/null | python3 -c 'import json, sys; data=json.load(sys.stdin); assert \"filesystems\" in data'"
}

# Function to run all tests
run_all_tests() {
    print_header "SysTools Shell Test Suite"
    echo "Testing Bash utilities for SysTools"
    echo ""
    
    setup_test_env
    
    test_script_existence
    test_script_syntax
    test_help_functionality
    test_sys_info
    test_disk_usage
    test_build_helper
    test_error_handling
    test_performance
    test_output_formats
    
    cleanup_test_env
}

# Function to show test results
show_results() {
    print_header "Test Results"
    
    echo "Total tests: $TESTS_TOTAL"
    echo -e "Passed: ${GREEN}$TESTS_PASSED${NC}"
    echo -e "Failed: ${RED}$TESTS_FAILED${NC}"
    
    if [[ $TESTS_FAILED -eq 0 ]]; then
        echo -e "\n${GREEN}All tests passed!${NC}"
        return 0
    else
        echo -e "\n${RED}Some tests failed!${NC}"
        return 1
    fi
}

# Function to show help
show_help() {
    echo "SysTools Shell Test Suite"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -h, --help     Show this help message"
    echo "  -v, --verbose  Enable verbose output"
    echo ""
    echo "This script tests the Bash utilities in the SysTools project."
    echo "It verifies script existence, syntax, functionality, and error handling."
}

# Main function
main() {
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_help
                exit 0
                ;;
            -v|--verbose)
                set -x
                shift
                ;;
            *)
                print_error "Unknown option: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    # Check if we're in the right directory
    if [[ ! -d "$BASH_TOOLS_DIR" ]]; then
        print_error "Bash tools directory not found: $BASH_TOOLS_DIR"
        print_error "Please run this script from the project root directory"
        exit 1
    fi
    
    # Run tests
    run_all_tests
    
    # Show results
    show_results
}

# Trap to ensure cleanup on exit
trap cleanup_test_env EXIT

# Run main function
main "$@"

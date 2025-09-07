#!/bin/bash
#
# Docker entrypoint script for SysTools
# Provides initialization and environment setup
#

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1" >&2
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to setup environment
setup_environment() {
    print_info "Setting up SysTools environment..."
    
    # Create necessary directories
    mkdir -p /data /logs /tmp/systools
    
    # Set permissions
    chmod 755 /data /logs /tmp/systools
    
    # Check if we're running as root and switch to systools user if needed
    if [[ "$(id -u)" == "0" ]]; then
        print_warning "Running as root, switching to systools user"
        if id "systools" >/dev/null 2>&1; then
            exec su-exec systools "$@"
        else
            print_error "systools user not found"
            exit 1
        fi
    fi
    
    print_success "Environment setup complete"
}

# Function to validate system requirements
validate_requirements() {
    print_info "Validating system requirements..."
    
    local missing_tools=()
    
    # Check for required tools
    local required_tools=("bash" "python3" "make" "gcc")
    for tool in "${required_tools[@]}"; do
        if ! command_exists "$tool"; then
            missing_tools+=("$tool")
        fi
    done
    
    if [[ ${#missing_tools[@]} -gt 0 ]]; then
        print_error "Missing required tools: ${missing_tools[*]}"
        return 1
    fi
    
    # Check Python version
    local python_version=$(python3 --version 2>&1 | cut -d' ' -f2)
    local required_version="3.8"
    
    if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)" 2>/dev/null; then
        print_error "Python version $python_version is too old. Required: $required_version or higher"
        return 1
    fi
    
    print_success "System requirements validated"
    return 0
}

# Function to show system information
show_system_info() {
    print_info "System Information:"
    echo "  OS: $(uname -s)"
    echo "  Architecture: $(uname -m)"
    echo "  Kernel: $(uname -r)"
    echo "  Python: $(python3 --version)"
    echo "  User: $(whoami)"
    echo "  Working Directory: $(pwd)"
    echo "  Available Memory: $(free -h | awk '/^Mem:/ {print $2}' 2>/dev/null || echo 'Unknown')"
    echo "  Disk Space: $(df -h / | awk 'NR==2 {print $4}' 2>/dev/null || echo 'Unknown')"
}

# Function to run health check
run_health_check() {
    print_info "Running health check..."
    
    # Check if systools command is available
    if ! command_exists systools; then
        print_error "systools command not found"
        return 1
    fi
    
    # Test basic functionality
    if ! systools --version >/dev/null 2>&1; then
        print_error "systools version check failed"
        return 1
    fi
    
    # Test help command
    if ! systools --help >/dev/null 2>&1; then
        print_error "systools help command failed"
        return 1
    fi
    
    print_success "Health check passed"
    return 0
}

# Function to show usage information
show_usage() {
    echo "SysTools Docker Container"
    echo ""
    echo "Usage:"
    echo "  docker run systools [COMMAND] [OPTIONS]"
    echo ""
    echo "Examples:"
    echo "  docker run systools --help"
    echo "  docker run systools sys-info"
    echo "  docker run systools log-parse /var/log/syslog --level ERROR"
    echo "  docker run systools find-text 'error' /var/log"
    echo "  docker run systools disk-usage --verbose"
    echo "  docker run systools build-helper --check-deps"
    echo ""
    echo "Available commands:"
    echo "  log-parse     Parse and filter log files"
    echo "  find-text     Search for text patterns in files"
    echo "  convert-csv   Convert CSV files between formats"
    echo "  sys-info      Display system information"
    echo "  disk-usage    Display disk usage information"
    echo "  build-helper  Build automation utilities"
    echo ""
    echo "For more information, run: docker run systools --help"
}

# Main function
main() {
    # Handle special commands
    case "${1:-}" in
        "health-check")
            setup_environment
            validate_requirements
            run_health_check
            exit $?
            ;;
        "system-info")
            setup_environment
            show_system_info
            exit 0
            ;;
        "usage"|"help")
            show_usage
            exit 0
            ;;
        "setup")
            setup_environment
            validate_requirements
            show_system_info
            exit 0
            ;;
    esac
    
    # Setup environment
    setup_environment
    
    # Validate requirements
    if ! validate_requirements; then
        print_error "System requirements validation failed"
        exit 1
    fi
    
    # Show system info if verbose mode
    if [[ "${VERBOSE:-false}" == "true" ]]; then
        show_system_info
    fi
    
    # Run health check if requested
    if [[ "${HEALTH_CHECK:-false}" == "true" ]]; then
        if ! run_health_check; then
            print_error "Health check failed"
            exit 1
        fi
    fi
    
    # Execute the main command
    print_info "Executing: $*"
    exec "$@"
}

# Run main function
main "$@"

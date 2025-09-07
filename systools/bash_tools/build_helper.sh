#!/bin/bash
#
# SysTools - Build Helper Utility
# 
# This script provides build automation utilities including:
# - Makefile execution with error handling
# - Build environment setup and cleanup
# - Dependency checking and installation
# - Build artifact management
# - Parallel build execution
#

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
WHITE='\033[1;37m'
NC='\033[0m' # No Color

# Default options
VERBOSE=false
CLEAN=false
PARALLEL=false
JOBS=4
TARGET=""
MAKEFILE="Makefile"
BUILD_DIR="."
OUTPUT_DIR=""
DRY_RUN=false
CHECK_DEPS=false
INSTALL_DEPS=false
SHOW_TARGETS=false

# Function to print colored output
print_header() {
    echo -e "${WHITE}=== $1 ===${NC}"
}

print_info() {
    echo -e "${CYAN}$1:${NC} $2"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1" >&2
}

print_step() {
    echo -e "${BLUE}→${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check build dependencies
check_dependencies() {
    print_header "Checking Build Dependencies"
    
    local missing_deps=()
    local required_tools=("make" "gcc" "g++")
    
    for tool in "${required_tools[@]}"; do
        if command_exists "$tool"; then
            local version=$($tool --version 2>/dev/null | head -1 || echo "unknown")
            print_success "$tool is available ($version)"
        else
            print_error "$tool is not installed"
            missing_deps+=("$tool")
        fi
    done
    
    # Check for optional tools
    local optional_tools=("cmake" "ninja" "ccache" "distcc")
    for tool in "${optional_tools[@]}"; do
        if command_exists "$tool"; then
            local version=$($tool --version 2>/dev/null | head -1 || echo "unknown")
            print_info "Optional: $tool is available ($version)"
        fi
    done
    
    if [[ ${#missing_deps[@]} -gt 0 ]]; then
        print_warning "Missing dependencies: ${missing_deps[*]}"
        return 1
    fi
    
    return 0
}

# Function to install dependencies
install_dependencies() {
    print_header "Installing Build Dependencies"
    
    if command_exists apt-get; then
        print_step "Installing dependencies via apt-get"
        sudo apt-get update
        sudo apt-get install -y build-essential make cmake ninja-build ccache
    elif command_exists yum; then
        print_step "Installing dependencies via yum"
        sudo yum groupinstall -y "Development Tools"
        sudo yum install -y cmake ninja-build ccache
    elif command_exists dnf; then
        print_step "Installing dependencies via dnf"
        sudo dnf groupinstall -y "Development Tools"
        sudo dnf install -y cmake ninja-build ccache
    elif command_exists pacman; then
        print_step "Installing dependencies via pacman"
        sudo pacman -S --needed base-devel cmake ninja ccache
    elif command_exists brew; then
        print_step "Installing dependencies via brew"
        brew install cmake ninja ccache
    else
        print_error "Package manager not found. Please install dependencies manually."
        return 1
    fi
    
    print_success "Dependencies installed successfully"
}

# Function to show available targets
show_targets() {
    print_header "Available Makefile Targets"
    
    if [[ ! -f "$MAKEFILE" ]]; then
        print_error "Makefile not found: $MAKEFILE"
        return 1
    fi
    
    print_step "Extracting targets from $MAKEFILE"
    
    # Extract targets from Makefile
    local targets=$(grep -E '^[a-zA-Z0-9_-]+:' "$MAKEFILE" | cut -d: -f1 | sort -u)
    
    if [[ -z "$targets" ]]; then
        print_warning "No targets found in $MAKEFILE"
        return 0
    fi
    
    echo -e "${CYAN}Available targets:${NC}"
    echo "$targets" | while read -r target; do
        echo "  $target"
    done
    
    # Show default target
    local default_target=$(make -n -f "$MAKEFILE" 2>/dev/null | head -1 | awk '{print $2}' || echo "all")
    print_info "Default target" "$default_target"
}

# Function to clean build artifacts
clean_build() {
    print_header "Cleaning Build Artifacts"
    
    if [[ ! -f "$MAKEFILE" ]]; then
        print_error "Makefile not found: $MAKEFILE"
        return 1
    fi
    
    print_step "Running clean target"
    
    if make -f "$MAKEFILE" clean 2>/dev/null; then
        print_success "Clean completed successfully"
    else
        print_warning "Clean target failed or not available"
        
        # Try to clean common build artifacts
        print_step "Cleaning common build artifacts"
        local artifacts=("*.o" "*.a" "*.so" "*.exe" "*.out" "core" "a.out")
        local cleaned=false
        
        for pattern in "${artifacts[@]}"; do
            if find "$BUILD_DIR" -name "$pattern" -type f 2>/dev/null | head -1 | grep -q .; then
                find "$BUILD_DIR" -name "$pattern" -type f -delete 2>/dev/null
                cleaned=true
            fi
        done
        
        if [[ "$cleaned" == "true" ]]; then
            print_success "Common build artifacts cleaned"
        else
            print_info "No build artifacts found to clean"
        fi
    fi
}

# Function to setup build environment
setup_build_env() {
    print_header "Setting Up Build Environment"
    
    # Set build directory
    if [[ ! -d "$BUILD_DIR" ]]; then
        print_error "Build directory does not exist: $BUILD_DIR"
        return 1
    fi
    
    cd "$BUILD_DIR"
    print_info "Build directory" "$(pwd)"
    
    # Check for Makefile
    if [[ ! -f "$MAKEFILE" ]]; then
        print_error "Makefile not found: $MAKEFILE"
        return 1
    fi
    
    print_info "Using Makefile" "$MAKEFILE"
    
    # Set up environment variables
    export MAKEFLAGS="-j$JOBS"
    if [[ "$VERBOSE" == "true" ]]; then
        export MAKEFLAGS="$MAKEFLAGS VERBOSE=1"
    fi
    
    print_info "Make flags" "$MAKEFLAGS"
    
    # Check for ccache
    if command_exists ccache; then
        export CC="ccache gcc"
        export CXX="ccache g++"
        print_info "Using ccache for compilation"
    fi
    
    # Set up output directory
    if [[ -n "$OUTPUT_DIR" ]]; then
        mkdir -p "$OUTPUT_DIR"
        print_info "Output directory" "$OUTPUT_DIR"
    fi
}

# Function to run build
run_build() {
    print_header "Running Build"
    
    local build_target="${TARGET:-all}"
    print_info "Target" "$build_target"
    
    if [[ "$DRY_RUN" == "true" ]]; then
        print_step "Dry run - showing what would be built"
        make -n -f "$MAKEFILE" "$build_target"
        return 0
    fi
    
    local start_time=$(date +%s)
    print_step "Starting build process"
    
    # Run the build
    if make -f "$MAKEFILE" "$build_target"; then
        local end_time=$(date +%s)
        local duration=$((end_time - start_time))
        print_success "Build completed successfully in ${duration}s"
        
        # Show build artifacts
        if [[ "$VERBOSE" == "true" ]]; then
            show_build_artifacts
        fi
        
        return 0
    else
        print_error "Build failed"
        return 1
    fi
}

# Function to show build artifacts
show_build_artifacts() {
    print_header "Build Artifacts"
    
    local artifacts=()
    
    # Find common build artifacts
    while IFS= read -r -d '' file; do
        artifacts+=("$file")
    done < <(find "$BUILD_DIR" -type f \( -name "*.o" -o -name "*.a" -o -name "*.so" -o -name "*.exe" -o -name "*.out" \) -print0 2>/dev/null)
    
    if [[ ${#artifacts[@]} -gt 0 ]]; then
        echo -e "${CYAN}Generated artifacts:${NC}"
        for artifact in "${artifacts[@]}"; do
            local size=$(du -h "$artifact" 2>/dev/null | cut -f1)
            echo "  $artifact ($size)"
        done
    else
        print_info "No build artifacts found"
    fi
}

# Function to run tests
run_tests() {
    print_header "Running Tests"
    
    # Check for test targets
    local test_targets=("test" "check" "unit-test" "integration-test")
    local found_test=false
    
    for test_target in "${test_targets[@]}"; do
        if make -n -f "$MAKEFILE" "$test_target" 2>/dev/null; then
            print_step "Running $test_target"
            if make -f "$MAKEFILE" "$test_target"; then
                print_success "$test_target passed"
                found_test=true
            else
                print_error "$test_target failed"
                return 1
            fi
        fi
    done
    
    if [[ "$found_test" == "false" ]]; then
        print_warning "No test targets found"
    fi
}

# Function to install build results
install_build() {
    print_header "Installing Build Results"
    
    # Check for install target
    if make -n -f "$MAKEFILE" install 2>/dev/null; then
        print_step "Running install target"
        if make -f "$MAKEFILE" install; then
            print_success "Installation completed successfully"
        else
            print_error "Installation failed"
            return 1
        fi
    else
        print_warning "No install target found"
    fi
}

# Function to show build statistics
show_build_stats() {
    print_header "Build Statistics"
    
    # Count source files
    local source_files=$(find "$BUILD_DIR" -type f \( -name "*.c" -o -name "*.cpp" -o -name "*.cc" -o -name "*.cxx" \) 2>/dev/null | wc -l)
    print_info "Source files" "$source_files"
    
    # Count header files
    local header_files=$(find "$BUILD_DIR" -type f \( -name "*.h" -o -name "*.hpp" -o -name "*.hh" -o -name "*.hxx" \) 2>/dev/null | wc -l)
    print_info "Header files" "$header_files"
    
    # Count object files
    local object_files=$(find "$BUILD_DIR" -type f -name "*.o" 2>/dev/null | wc -l)
    print_info "Object files" "$object_files"
    
    # Show build directory size
    local build_size=$(du -sh "$BUILD_DIR" 2>/dev/null | cut -f1)
    print_info "Build directory size" "$build_size"
}

# Function to show help
show_help() {
    echo "SysTools - Build Helper Utility"
    echo ""
    echo "Usage: $0 [OPTIONS] [TARGET]"
    echo ""
    echo "Options:"
    echo "  -v, --verbose     Enable verbose output"
    echo "  -c, --clean       Clean build artifacts before building"
    echo "  -p, --parallel    Enable parallel builds"
    echo "  -j, --jobs N      Number of parallel jobs (default: 4)"
    echo "  -f, --makefile F  Use specified Makefile (default: Makefile)"
    echo "  -d, --dir DIR     Build directory (default: .)"
    echo "  -o, --output DIR  Output directory for build artifacts"
    echo "  -n, --dry-run     Show what would be built without building"
    echo "  -k, --check-deps  Check build dependencies"
    echo "  -i, --install-deps Install build dependencies"
    echo "  -t, --targets     Show available Makefile targets"
    echo "  -h, --help        Show this help message"
    echo ""
    echo "Arguments:"
    echo "  TARGET            Makefile target to build (default: all)"
    echo ""
    echo "Examples:"
    echo "  $0                           # Build default target"
    echo "  $0 --clean --parallel        # Clean and build with parallel jobs"
    echo "  $0 --check-deps              # Check build dependencies"
    echo "  $0 --targets                 # Show available targets"
    echo "  $0 --dry-run test            # Show what test target would do"
    echo "  $0 --jobs 8 release          # Build release target with 8 jobs"
}

# Main function
main() {
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -v|--verbose)
                VERBOSE=true
                shift
                ;;
            -c|--clean)
                CLEAN=true
                shift
                ;;
            -p|--parallel)
                PARALLEL=true
                shift
                ;;
            -j|--jobs)
                JOBS="$2"
                shift 2
                ;;
            -f|--makefile)
                MAKEFILE="$2"
                shift 2
                ;;
            -d|--dir)
                BUILD_DIR="$2"
                shift 2
                ;;
            -o|--output)
                OUTPUT_DIR="$2"
                shift 2
                ;;
            -n|--dry-run)
                DRY_RUN=true
                shift
                ;;
            -k|--check-deps)
                CHECK_DEPS=true
                shift
                ;;
            -i|--install-deps)
                INSTALL_DEPS=true
                shift
                ;;
            -t|--targets)
                SHOW_TARGETS=true
                shift
                ;;
            -h|--help)
                show_help
                exit 0
                ;;
            -*)
                print_error "Unknown option: $1"
                show_help
                exit 1
                ;;
            *)
                TARGET="$1"
                shift
                ;;
        esac
    done
    
    # Validate jobs parameter
    if ! [[ "$JOBS" =~ ^[0-9]+$ ]] || [[ $JOBS -lt 1 ]]; then
        print_error "Jobs must be a positive integer"
        exit 1
    fi
    
    # Handle special operations
    if [[ "$CHECK_DEPS" == "true" ]]; then
        check_dependencies
        exit $?
    fi
    
    if [[ "$INSTALL_DEPS" == "true" ]]; then
        install_dependencies
        exit $?
    fi
    
    if [[ "$SHOW_TARGETS" == "true" ]]; then
        show_targets
        exit $?
    fi
    
    # Main build process
    echo -e "${WHITE}SysTools - Build Helper${NC}"
    echo -e "${WHITE}Generated: $(date)${NC}"
    echo ""
    
    # Check dependencies
    if ! check_dependencies; then
        print_error "Missing build dependencies. Use --install-deps to install them."
        exit 1
    fi
    
    # Setup build environment
    if ! setup_build_env; then
        exit 1
    fi
    
    # Clean if requested
    if [[ "$CLEAN" == "true" ]]; then
        clean_build
        echo ""
    fi
    
    # Run build
    if ! run_build; then
        exit 1
    fi
    
    # Show build statistics
    if [[ "$VERBOSE" == "true" ]]; then
        echo ""
        show_build_stats
    fi
    
    echo ""
    print_success "Build process completed successfully"
}

# Run main function
main "$@"

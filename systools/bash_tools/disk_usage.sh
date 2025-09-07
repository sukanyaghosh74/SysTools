#!/bin/bash
#
# SysTools - Disk Usage Utility
# 
# This script provides human-readable disk usage information including:
# - Total, used, and available space for all mounted filesystems
# - Usage percentages and mount points
# - Largest directories and files
# - Inode usage information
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
JSON_OUTPUT=false
SHOW_LARGEST=false
SHOW_INODES=false
SORT_BY_SIZE=false
THRESHOLD=80
PATH_TO_ANALYZE=""

# Function to print colored output
print_header() {
    echo -e "${WHITE}=== $1 ===${NC}"
}

print_info() {
    echo -e "${CYAN}$1:${NC} $2"
}

print_warning() {
    echo -e "${YELLOW}Warning:${NC} $1"
}

print_error() {
    echo -e "${RED}Error:${NC} $1" >&2
}

# Function to format bytes to human readable
format_bytes() {
    local bytes=$1
    local units=("B" "KB" "MB" "GB" "TB" "PB")
    local unit_index=0
    
    while [[ $bytes -ge 1024 && $unit_index -lt $((${#units[@]} - 1)) ]]; do
        bytes=$((bytes / 1024))
        unit_index=$((unit_index + 1))
    done
    
    echo "${bytes}${units[$unit_index]}"
}

# Function to get filesystem usage
get_filesystem_usage() {
    print_header "Filesystem Usage"
    
    if ! command -v df >/dev/null 2>&1; then
        print_error "df command not available"
        return 1
    fi
    
    # Get filesystem information
    local fs_info=$(df -h | grep -E '^/dev/' | awk '{
        device = $1
        size = $2
        used = $3
        available = $4
        use_percent = $5
        mount = $6
        
        # Remove % from use_percent for comparison
        gsub(/%/, "", use_percent)
        
        # Color code based on usage
        if (use_percent >= 90) color = "'$RED'"
        else if (use_percent >= 80) color = "'$YELLOW'"
        else color = "'$GREEN'"
        
        printf "%s%-20s %8s %8s %8s %6s%% %s%s\n", color, device, size, used, available, use_percent, mount, "'$NC'"
    }')
    
    echo -e "${CYAN}Device                Size     Used    Avail   Use%   Mounted on${NC}"
    echo -e "${CYAN}────────────────────────────────────────────────────────────────${NC}"
    echo "$fs_info"
    
    # Check for high usage filesystems
    local high_usage=$(df | grep -E '^/dev/' | awk -v threshold="$THRESHOLD" '{
        gsub(/%/, "", $5)
        if ($5 >= threshold) {
            print $1 " (" $5 "%)"
        }
    }')
    
    if [[ -n "$high_usage" ]]; then
        echo ""
        print_warning "High disk usage detected:"
        echo "$high_usage" | while read -r line; do
            echo "  $line"
        done
    fi
}

# Function to get inode usage
get_inode_usage() {
    if [[ "$SHOW_INODES" == "true" ]]; then
        print_header "Inode Usage"
        
        if ! command -v df >/dev/null 2>&1; then
            print_error "df command not available"
            return 1
        fi
        
        local inode_info=$(df -i | grep -E '^/dev/' | awk '{
            device = $1
            inodes = $2
            iused = $3
            ifree = $4
            iuse_percent = $5
            mount = $6
            
            # Remove % from iuse_percent for comparison
            gsub(/%/, "", iuse_percent)
            
            # Color code based on usage
            if (iuse_percent >= 90) color = "'$RED'"
            else if (iuse_percent >= 80) color = "'$YELLOW'"
            else color = "'$GREEN'"
            
            printf "%s%-20s %8s %8s %8s %6s%% %s%s\n", color, device, inodes, iused, ifree, iuse_percent, mount, "'$NC'"
        }')
        
        echo -e "${CYAN}Device                Inodes   IUsed   IFree   IUse%   Mounted on${NC}"
        echo -e "${CYAN}────────────────────────────────────────────────────────────────${NC}"
        echo "$inode_info"
    fi
}

# Function to find largest directories
find_largest_directories() {
    if [[ "$SHOW_LARGEST" == "true" ]]; then
        print_header "Largest Directories"
        
        local search_path="${PATH_TO_ANALYZE:-/}"
        
        if [[ ! -d "$search_path" ]]; then
            print_error "Path does not exist: $search_path"
            return 1
        fi
        
        echo -e "${CYAN}Analyzing: $search_path${NC}"
        echo ""
        
        # Find largest directories (top 10)
        if command -v du >/dev/null 2>&1; then
            echo -e "${CYAN}Top 10 Largest Directories:${NC}"
            du -h --max-depth=1 "$search_path" 2>/dev/null | sort -hr | head -11 | tail -10 | while read -r size path; do
                echo -e "  ${GREEN}$size${NC} $path"
            done
        else
            print_warning "du command not available"
        fi
    fi
}

# Function to find largest files
find_largest_files() {
    if [[ "$SHOW_LARGEST" == "true" ]]; then
        print_header "Largest Files"
        
        local search_path="${PATH_TO_ANALYZE:-/}"
        
        if [[ ! -d "$search_path" ]]; then
            print_error "Path does not exist: $search_path"
            return 1
        fi
        
        echo -e "${CYAN}Analyzing: $search_path${NC}"
        echo ""
        
        # Find largest files (top 10)
        if command -v find >/dev/null 2>&1 && command -v sort >/dev/null 2>&1; then
            echo -e "${CYAN}Top 10 Largest Files:${NC}"
            find "$search_path" -type f -exec ls -lh {} + 2>/dev/null | \
                awk '{print $5, $9}' | \
                sort -hr | \
                head -10 | \
                while read -r size file; do
                    echo -e "  ${GREEN}$size${NC} $file"
                done
        else
            print_warning "find or sort command not available"
        fi
    fi
}

# Function to analyze specific directory
analyze_directory() {
    if [[ -n "$PATH_TO_ANALYZE" ]]; then
        print_header "Directory Analysis: $PATH_TO_ANALYZE"
        
        if [[ ! -d "$PATH_TO_ANALYZE" ]]; then
            print_error "Directory does not exist: $PATH_TO_ANALYZE"
            return 1
        fi
        
        # Get directory size
        if command -v du >/dev/null 2>&1; then
            local dir_size=$(du -sh "$PATH_TO_ANALYZE" 2>/dev/null | cut -f1)
            print_info "Total Size" "$dir_size"
        fi
        
        # Count files and directories
        if command -v find >/dev/null 2>&1; then
            local file_count=$(find "$PATH_TO_ANALYZE" -type f 2>/dev/null | wc -l)
            local dir_count=$(find "$PATH_TO_ANALYZE" -type d 2>/dev/null | wc -l)
            print_info "Files" "$file_count"
            print_info "Directories" "$dir_count"
        fi
        
        # Show directory structure (if verbose)
        if [[ "$VERBOSE" == "true" ]]; then
            echo ""
            echo -e "${CYAN}Directory Structure (max depth 3):${NC}"
            find "$PATH_TO_ANALYZE" -maxdepth 3 -type d 2>/dev/null | head -20 | while read -r dir; do
                echo "  $dir"
            done
            if [[ $(find "$PATH_TO_ANALYZE" -maxdepth 3 -type d 2>/dev/null | wc -l) -gt 20 ]]; then
                echo "  ... and more directories"
            fi
        fi
    fi
}

# Function to get disk I/O statistics
get_disk_io_stats() {
    if [[ "$VERBOSE" == "true" ]]; then
        print_header "Disk I/O Statistics"
        
        if [[ -f /proc/diskstats ]]; then
            echo -e "${CYAN}Device Statistics:${NC}"
            cat /proc/diskstats | while read -r line; do
                local fields=($line)
                if [[ ${#fields[@]} -ge 14 ]]; then
                    local device="${fields[2]}"
                    local reads="${fields[3]}"
                    local read_sectors="${fields[5]}"
                    local writes="${fields[7]}"
                    local write_sectors="${fields[9]}"
                    
                    # Skip loop devices and partitions
                    if [[ ! "$device" =~ ^loop ]] && [[ ! "$device" =~ [0-9]$ ]]; then
                        echo -e "  ${GREEN}$device${NC}: ${reads} reads, ${writes} writes"
                    fi
                fi
            done
        else
            print_warning "Cannot read disk statistics"
        fi
    fi
}

# Function to output JSON format
output_json() {
    local json_data="{
  \"timestamp\": \"$(date -Iseconds)\",
  \"filesystems\": [
    $(df -h | grep -E '^/dev/' | awk '{
        gsub(/%/, "", $5)
        printf "{\"device\":\"%s\",\"size\":\"%s\",\"used\":\"%s\",\"available\":\"%s\",\"use_percent\":%d,\"mount\":\"%s\"}", $1, $2, $3, $4, $5, $6
        if (NR < NF) printf ","
    }' | tr '\n' ',' | sed 's/,$//')
  ],
  \"inodes\": [
    $(df -i | grep -E '^/dev/' | awk '{
        gsub(/%/, "", $5)
        printf "{\"device\":\"%s\",\"inodes\":%d,\"iused\":%d,\"ifree\":%d,\"iuse_percent\":%d,\"mount\":\"%s\"}", $1, $2, $3, $4, $5, $6
        if (NR < NF) printf ","
    }' | tr '\n' ',' | sed 's/,$//')
  ]
}"
    
    echo "$json_data"
}

# Function to show help
show_help() {
    echo "SysTools - Disk Usage Utility"
    echo ""
    echo "Usage: $0 [OPTIONS] [PATH]"
    echo ""
    echo "Options:"
    echo "  -v, --verbose     Show detailed information"
    echo "  -j, --json        Output in JSON format"
    echo "  -l, --largest     Show largest directories and files"
    echo "  -i, --inodes      Show inode usage information"
    echo "  -s, --sort        Sort filesystems by size"
    echo "  -t, --threshold N Set usage threshold for warnings (default: 80)"
    echo "  -h, --help        Show this help message"
    echo ""
    echo "Arguments:"
    echo "  PATH              Optional path to analyze (default: /)"
    echo ""
    echo "Examples:"
    echo "  $0                           # Basic disk usage"
    echo "  $0 --verbose                 # Detailed disk usage"
    echo "  $0 --largest /home           # Show largest files in /home"
    echo "  $0 --json                    # Output in JSON format"
    echo "  $0 --threshold 90            # Warn at 90% usage"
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
            -j|--json)
                JSON_OUTPUT=true
                shift
                ;;
            -l|--largest)
                SHOW_LARGEST=true
                shift
                ;;
            -i|--inodes)
                SHOW_INODES=true
                shift
                ;;
            -s|--sort)
                SORT_BY_SIZE=true
                shift
                ;;
            -t|--threshold)
                THRESHOLD="$2"
                shift 2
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
                PATH_TO_ANALYZE="$1"
                shift
                ;;
        esac
    done
    
    # Validate threshold
    if ! [[ "$THRESHOLD" =~ ^[0-9]+$ ]] || [[ $THRESHOLD -lt 0 ]] || [[ $THRESHOLD -gt 100 ]]; then
        print_error "Threshold must be a number between 0 and 100"
        exit 1
    fi
    
    # Output JSON format if requested
    if [[ "$JSON_OUTPUT" == "true" ]]; then
        output_json
        exit 0
    fi
    
    # Show disk usage information
    echo -e "${WHITE}SysTools - Disk Usage Analysis${NC}"
    echo -e "${WHITE}Generated: $(date)${NC}"
    echo ""
    
    get_filesystem_usage
    echo ""
    
    get_inode_usage
    echo ""
    
    analyze_directory
    echo ""
    
    if [[ "$SHOW_LARGEST" == "true" ]]; then
        find_largest_directories
        echo ""
        
        find_largest_files
        echo ""
    fi
    
    get_disk_io_stats
    
    echo -e "${GREEN}Disk usage analysis complete.${NC}"
}

# Run main function
main "$@"

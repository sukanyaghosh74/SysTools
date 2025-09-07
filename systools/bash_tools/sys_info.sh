#!/bin/bash
#
# SysTools - System Information Utility
# 
# This script provides comprehensive system information including:
# - OS details and kernel version
# - CPU information and load averages
# - Memory usage and swap information
# - Disk usage and filesystem information
# - Network interfaces and active connections
# - Running processes and system services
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
QUICK_MODE=false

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

# Function to get OS information
get_os_info() {
    print_header "Operating System Information"
    
    if [[ -f /etc/os-release ]]; then
        . /etc/os-release
        print_info "Distribution" "$PRETTY_NAME"
        print_info "Version" "$VERSION"
        print_info "ID" "$ID"
        print_info "Codename" "$VERSION_CODENAME"
    elif [[ -f /etc/redhat-release ]]; then
        print_info "Distribution" "$(cat /etc/redhat-release)"
    elif [[ -f /etc/debian_version ]]; then
        print_info "Distribution" "Debian $(cat /etc/debian_version)"
    else
        print_info "Distribution" "Unknown"
    fi
    
    print_info "Kernel" "$(uname -r)"
    print_info "Architecture" "$(uname -m)"
    print_info "Hostname" "$(hostname)"
    print_info "Uptime" "$(uptime -p 2>/dev/null || uptime | awk '{print $3,$4}' | sed 's/,//')"
}

# Function to get CPU information
get_cpu_info() {
    print_header "CPU Information"
    
    if [[ -f /proc/cpuinfo ]]; then
        local cpu_model=$(grep "model name" /proc/cpuinfo | head -1 | cut -d: -f2 | xargs)
        local cpu_cores=$(grep -c "^processor" /proc/cpuinfo)
        local cpu_threads=$(grep "siblings" /proc/cpuinfo | head -1 | cut -d: -f2 | xargs)
        
        print_info "Model" "$cpu_model"
        print_info "Cores" "$cpu_cores"
        print_info "Threads" "$cpu_threads"
        
        # CPU frequency
        if [[ -f /proc/cpuinfo ]]; then
            local cpu_freq=$(grep "cpu MHz" /proc/cpuinfo | head -1 | cut -d: -f2 | xargs)
            if [[ -n "$cpu_freq" ]]; then
                print_info "Frequency" "${cpu_freq} MHz"
            fi
        fi
        
        # Load averages
        local load_avg=$(uptime | awk -F'load average:' '{print $2}' | xargs)
        print_info "Load Average" "$load_avg"
    else
        print_warning "Cannot read CPU information"
    fi
}

# Function to get memory information
get_memory_info() {
    print_header "Memory Information"
    
    if [[ -f /proc/meminfo ]]; then
        local total_mem=$(grep "MemTotal" /proc/meminfo | awk '{print $2}')
        local free_mem=$(grep "MemFree" /proc/meminfo | awk '{print $2}')
        local available_mem=$(grep "MemAvailable" /proc/meminfo | awk '{print $2}')
        local cached_mem=$(grep "Cached" /proc/meminfo | awk '{print $2}')
        local buffers_mem=$(grep "Buffers" /proc/meminfo | awk '{print $2}')
        
        # Convert to human readable format
        local total_gb=$((total_mem / 1024 / 1024))
        local free_gb=$((free_mem / 1024 / 1024))
        local available_gb=$((available_mem / 1024 / 1024))
        local used_gb=$((total_gb - free_gb))
        local usage_percent=$((used_gb * 100 / total_gb))
        
        print_info "Total Memory" "${total_gb} GB"
        print_info "Used Memory" "${used_gb} GB (${usage_percent}%)"
        print_info "Free Memory" "${free_gb} GB"
        print_info "Available Memory" "${available_gb} GB"
        print_info "Cached" "$((cached_mem / 1024 / 1024)) GB"
        print_info "Buffers" "$((buffers_mem / 1024 / 1024)) GB"
        
        # Swap information
        local swap_total=$(grep "SwapTotal" /proc/meminfo | awk '{print $2}')
        local swap_free=$(grep "SwapFree" /proc/meminfo | awk '{print $2}')
        
        if [[ $swap_total -gt 0 ]]; then
            local swap_used=$((swap_total - swap_free))
            local swap_usage_percent=$((swap_used * 100 / swap_total))
            print_info "Swap Total" "$((swap_total / 1024 / 1024)) GB"
            print_info "Swap Used" "$((swap_used / 1024 / 1024)) GB (${swap_usage_percent}%)"
            print_info "Swap Free" "$((swap_free / 1024 / 1024)) GB"
        else
            print_info "Swap" "Not configured"
        fi
    else
        print_warning "Cannot read memory information"
    fi
}

# Function to get disk information
get_disk_info() {
    print_header "Disk Information"
    
    if command -v df >/dev/null 2>&1; then
        echo -e "${CYAN}Filesystem Usage:${NC}"
        df -h | grep -E '^/dev/' | while read -r line; do
            echo "  $line"
        done
        
        # Show inode usage if verbose
        if [[ "$VERBOSE" == "true" ]]; then
            echo -e "\n${CYAN}Inode Usage:${NC}"
            df -i | grep -E '^/dev/' | while read -r line; do
                echo "  $line"
            done
        fi
    else
        print_warning "df command not available"
    fi
    
    # Show mounted filesystems
    if [[ "$VERBOSE" == "true" ]]; then
        echo -e "\n${CYAN}Mounted Filesystems:${NC}"
        mount | grep -E '^/dev/' | while read -r line; do
            echo "  $line"
        done
    fi
}

# Function to get network information
get_network_info() {
    print_header "Network Information"
    
    # Network interfaces
    if command -v ip >/dev/null 2>&1; then
        echo -e "${CYAN}Network Interfaces:${NC}"
        ip addr show | grep -E '^[0-9]+:|inet ' | while read -r line; do
            if [[ $line =~ ^[0-9]+: ]]; then
                echo "  $line"
            else
                echo "    $line"
            fi
        done
    elif command -v ifconfig >/dev/null 2>&1; then
        echo -e "${CYAN}Network Interfaces:${NC}"
        ifconfig | grep -E '^[a-zA-Z]|inet ' | while read -r line; do
            echo "  $line"
        done
    else
        print_warning "Network tools not available"
    fi
    
    # Active connections
    if [[ "$VERBOSE" == "true" ]] && command -v ss >/dev/null 2>&1; then
        echo -e "\n${CYAN}Active Connections:${NC}"
        ss -tuln | head -20 | while read -r line; do
            echo "  $line"
        done
        if [[ $(ss -tuln | wc -l) -gt 20 ]]; then
            echo "  ... and $(( $(ss -tuln | wc -l) - 20 )) more connections"
        fi
    fi
}

# Function to get process information
get_process_info() {
    print_header "Process Information"
    
    if command -v ps >/dev/null 2>&1; then
        local total_procs=$(ps aux | wc -l)
        print_info "Total Processes" "$((total_procs - 1))"
        
        # Top processes by CPU
        echo -e "\n${CYAN}Top 5 Processes by CPU Usage:${NC}"
        ps aux --sort=-%cpu | head -6 | tail -5 | while read -r line; do
            echo "  $line"
        done
        
        # Top processes by Memory
        echo -e "\n${CYAN}Top 5 Processes by Memory Usage:${NC}"
        ps aux --sort=-%mem | head -6 | tail -5 | while read -r line; do
            echo "  $line"
        done
    else
        print_warning "ps command not available"
    fi
}

# Function to get system services information
get_services_info() {
    if [[ "$VERBOSE" == "true" ]]; then
        print_header "System Services"
        
        # Check for systemd
        if command -v systemctl >/dev/null 2>&1; then
            local running_services=$(systemctl list-units --type=service --state=running | wc -l)
            local failed_services=$(systemctl list-units --type=service --state=failed | wc -l)
            
            print_info "Running Services" "$((running_services - 1))"
            print_info "Failed Services" "$((failed_services - 1))"
            
            if [[ $((failed_services - 1)) -gt 0 ]]; then
                echo -e "\n${YELLOW}Failed Services:${NC}"
                systemctl list-units --type=service --state=failed | tail -n +2 | while read -r line; do
                    echo "  $line"
                done
            fi
        else
            print_warning "systemctl not available"
        fi
    fi
}

# Function to get hardware information
get_hardware_info() {
    if [[ "$VERBOSE" == "true" ]]; then
        print_header "Hardware Information"
        
        # PCI devices
        if command -v lspci >/dev/null 2>&1; then
            echo -e "${CYAN}PCI Devices:${NC}"
            lspci | head -10 | while read -r line; do
                echo "  $line"
            done
        fi
        
        # USB devices
        if command -v lsusb >/dev/null 2>&1; then
            echo -e "\n${CYAN}USB Devices:${NC}"
            lsusb | head -10 | while read -r line; do
                echo "  $line"
            done
        fi
        
        # Block devices
        if command -v lsblk >/dev/null 2>&1; then
            echo -e "\n${CYAN}Block Devices:${NC}"
            lsblk | while read -r line; do
                echo "  $line"
            done
        fi
    fi
}

# Function to output JSON format
output_json() {
    local json_data="{
  \"timestamp\": \"$(date -Iseconds)\",
  \"hostname\": \"$(hostname)\",
  \"os\": {
    \"distribution\": \"$(cat /etc/os-release 2>/dev/null | grep PRETTY_NAME | cut -d= -f2 | tr -d '\"') || 'Unknown'\",
    \"kernel\": \"$(uname -r)\",
    \"architecture\": \"$(uname -m)\"
  },
  \"cpu\": {
    \"model\": \"$(grep 'model name' /proc/cpuinfo 2>/dev/null | head -1 | cut -d: -f2 | xargs) || 'Unknown'\",
    \"cores\": $(grep -c '^processor' /proc/cpuinfo 2>/dev/null || echo 0),
    \"load_average\": \"$(uptime | awk -F'load average:' '{print $2}' | xargs)\"
  },
  \"memory\": {
    \"total_gb\": $(( $(grep MemTotal /proc/meminfo 2>/dev/null | awk '{print $2}') / 1024 / 1024 || echo 0 )),
    \"free_gb\": $(( $(grep MemFree /proc/meminfo 2>/dev/null | awk '{print $2}') / 1024 / 1024 || echo 0 )),
    \"available_gb\": $(( $(grep MemAvailable /proc/meminfo 2>/dev/null | awk '{print $2}') / 1024 / 1024 || echo 0 ))
  },
  \"disk\": {
    \"filesystems\": [
      $(df -h 2>/dev/null | grep -E '^/dev/' | awk '{print "{\"device\":\""$1"\",\"size\":\""$2"\",\"used\":\""$3"\",\"available\":\""$4"\",\"use_percent\":\""$5"\",\"mount\":\""$6"\"}"}' | tr '\n' ',' | sed 's/,$//')
    ]
  }
}"
    
    echo "$json_data"
}

# Function to show help
show_help() {
    echo "SysTools - System Information Utility"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -v, --verbose     Show detailed information"
    echo "  -j, --json        Output in JSON format"
    echo "  -q, --quick       Quick mode (basic info only)"
    echo "  -h, --help        Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                # Basic system information"
    echo "  $0 --verbose      # Detailed system information"
    echo "  $0 --json         # Output in JSON format"
    echo "  $0 --quick        # Quick overview only"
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
            -q|--quick)
                QUICK_MODE=true
                shift
                ;;
            -h|--help)
                show_help
                exit 0
                ;;
            *)
                print_error "Unknown option: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    # Output JSON format if requested
    if [[ "$JSON_OUTPUT" == "true" ]]; then
        output_json
        exit 0
    fi
    
    # Show system information
    echo -e "${WHITE}SysTools - System Information${NC}"
    echo -e "${WHITE}Generated: $(date)${NC}"
    echo ""
    
    get_os_info
    echo ""
    
    get_cpu_info
    echo ""
    
    get_memory_info
    echo ""
    
    get_disk_info
    echo ""
    
    if [[ "$QUICK_MODE" != "true" ]]; then
        get_network_info
        echo ""
        
        get_process_info
        echo ""
        
        get_services_info
        echo ""
        
        get_hardware_info
    fi
    
    echo -e "${GREEN}System information collection complete.${NC}"
}

# Run main function
main "$@"

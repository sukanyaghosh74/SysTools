#!/usr/bin/env python3
"""
SysTools CLI Entry Point

This module provides the main entry point for the SysTools CLI application.
It uses Click to create a command-line interface with subcommands for various utilities.
"""

import sys
import os
import subprocess
from pathlib import Path
import click
from colorama import init, Fore, Style

# Initialize colorama for cross-platform colored output
init(autoreset=True)

# Get the package directory
PACKAGE_DIR = Path(__file__).parent
BASH_TOOLS_DIR = PACKAGE_DIR / "bash_tools"

def run_bash_tool(script_name, *args):
    """
    Execute a bash script from the bash_tools directory.
    
    Args:
        script_name (str): Name of the bash script (without .sh extension)
        *args: Arguments to pass to the script
    
    Returns:
        int: Exit code of the script
    """
    script_path = BASH_TOOLS_DIR / f"{script_name}.sh"
    
    if not script_path.exists():
        click.echo(f"{Fore.RED}Error: Bash tool '{script_name}' not found at {script_path}", err=True)
        return 1
    
    if not os.access(script_path, os.X_OK):
        click.echo(f"{Fore.YELLOW}Warning: Making script executable: {script_path}")
        os.chmod(script_path, 0o755)
    
    try:
        cmd = [str(script_path)] + list(args)
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except Exception as e:
        click.echo(f"{Fore.RED}Error executing bash tool: {e}", err=True)
        return 1

@click.group()
@click.version_option(version="1.0.0", prog_name="SysTools")
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
@click.pass_context
def cli(ctx, verbose):
    """
    SysTools - A collection of Linux/Bash CLI utilities for debugging, 
    data wrangling, log parsing, and build automation.
    
    This toolkit provides modular, extensible utilities where each tool
    is its own command, packaged into a single CLI application.
    """
    ctx.ensure_object(dict)
    ctx.obj['verbose'] = verbose
    
    if verbose:
        click.echo(f"{Fore.CYAN}SysTools v1.0.0 - Verbose mode enabled")

# Import and register Python-based commands
from systools.commands.log_parse import log_parse
from systools.commands.find_text import find_text
from systools.commands.convert_csv import convert_csv

# Register Python commands
cli.add_command(log_parse)
cli.add_command(find_text)
cli.add_command(convert_csv)

# Bash-based commands
@cli.command()
@click.argument('args', nargs=-1)
def sys_info(args):
    """
    Display comprehensive system information.
    
    This command provides detailed system information including:
    - OS details and kernel version
    - CPU information and load averages
    - Memory usage and swap information
    - Disk usage and filesystem information
    - Network interfaces and active connections
    - Running processes and system services
    """
    return run_bash_tool('sys_info', *args)

@cli.command()
@click.argument('args', nargs=-1)
def disk_usage(args):
    """
    Display human-readable disk usage summary.
    
    Shows disk usage information in a human-readable format including:
    - Total, used, and available space for all mounted filesystems
    - Usage percentages and mount points
    - Largest directories and files
    - Inode usage information
    """
    return run_bash_tool('disk_usage', *args)

@cli.command()
@click.argument('args', nargs=-1)
def build_helper(args):
    """
    Automation wrapper for Makefiles and build processes.
    
    Provides build automation utilities including:
    - Makefile execution with error handling
    - Build environment setup and cleanup
    - Dependency checking and installation
    - Build artifact management
    - Parallel build execution
    """
    return run_bash_tool('build_helper', *args)

def main():
    """Main entry point for the SysTools CLI."""
    try:
        cli()
    except KeyboardInterrupt:
        click.echo(f"\n{Fore.YELLOW}Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        click.echo(f"{Fore.RED}Unexpected error: {e}", err=True)
        sys.exit(1)

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Log Parser Command

This module provides functionality to parse and filter log files with various options
for extracting specific information, filtering by patterns, and formatting output.
"""

import re
import sys
from pathlib import Path
from datetime import datetime, timedelta
import click
from colorama import Fore, Style

@click.command()
@click.argument('log_file', type=click.Path(exists=True, path_type=Path))
@click.option('--pattern', '-p', help='Regex pattern to filter log entries')
@click.option('--level', '-l', type=click.Choice(['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']), 
              help='Filter by log level')
@click.option('--time-range', '-t', help='Time range filter (e.g., "2023-01-01,2023-01-02" or "last-1h")')
@click.option('--count', '-c', type=int, help='Limit number of results')
@click.option('--tail', is_flag=True, help='Show only the last N entries (use with --count)')
@click.option('--json', is_flag=True, help='Output in JSON format')
@click.option('--color/--no-color', default=True, help='Enable/disable colored output')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output with line numbers')
def log_parse(log_file, pattern, level, time_range, count, tail, json, color, verbose):
    """
    Parse and filter log files with various options.
    
    LOG_FILE: Path to the log file to parse
    
    Examples:
        systools log-parse /var/log/syslog --level ERROR
        systools log-parse app.log --pattern "connection.*failed" --count 10
        systools log-parse access.log --time-range "last-1h" --tail
    """
    try:
        parser = LogParser(log_file, color=color)
        
        # Apply filters
        if pattern:
            parser.add_pattern_filter(pattern)
        
        if level:
            parser.add_level_filter(level)
        
        if time_range:
            parser.add_time_filter(time_range)
        
        # Parse and display results
        results = parser.parse()
        
        if tail and count:
            results = results[-count:]
        elif count:
            results = results[:count]
        
        if json:
            parser.output_json(results)
        else:
            parser.output_text(results, verbose=verbose)
            
    except Exception as e:
        click.echo(f"{Fore.RED}Error parsing log file: {e}", err=True)
        sys.exit(1)

class LogParser:
    """Log parser with filtering capabilities."""
    
    def __init__(self, log_file, color=True):
        self.log_file = log_file
        self.color = color
        self.filters = []
        self.level_colors = {
            'DEBUG': Fore.BLUE,
            'INFO': Fore.GREEN,
            'WARNING': Fore.YELLOW,
            'ERROR': Fore.RED,
            'CRITICAL': Fore.MAGENTA + Style.BRIGHT
        }
    
    def add_pattern_filter(self, pattern):
        """Add a regex pattern filter."""
        try:
            regex = re.compile(pattern, re.IGNORECASE)
            self.filters.append(('pattern', regex))
        except re.error as e:
            raise ValueError(f"Invalid regex pattern: {e}")
    
    def add_level_filter(self, level):
        """Add a log level filter."""
        level_pattern = rf'\b{level}\b'
        regex = re.compile(level_pattern, re.IGNORECASE)
        self.filters.append(('level', regex))
    
    def add_time_filter(self, time_range):
        """Add a time range filter."""
        if time_range.startswith('last-'):
            # Parse relative time (e.g., "last-1h", "last-30m")
            duration = time_range[5:]  # Remove "last-" prefix
            end_time = datetime.now()
            
            if duration.endswith('h'):
                hours = int(duration[:-1])
                start_time = end_time - timedelta(hours=hours)
            elif duration.endswith('m'):
                minutes = int(duration[:-1])
                start_time = end_time - timedelta(minutes=minutes)
            elif duration.endswith('d'):
                days = int(duration[:-1])
                start_time = end_time - timedelta(days=days)
            else:
                raise ValueError(f"Invalid time duration format: {duration}")
            
            self.filters.append(('time_range', (start_time, end_time)))
        else:
            # Parse absolute time range (e.g., "2023-01-01,2023-01-02")
            try:
                start_str, end_str = time_range.split(',')
                start_time = datetime.fromisoformat(start_str.strip())
                end_time = datetime.fromisoformat(end_str.strip())
                self.filters.append(('time_range', (start_time, end_time)))
            except ValueError:
                raise ValueError(f"Invalid time range format: {time_range}")
    
    def parse(self):
        """Parse the log file and apply filters."""
        results = []
        
        try:
            with open(self.log_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    
                    if self._matches_filters(line, line_num):
                        results.append({
                            'line_number': line_num,
                            'content': line,
                            'timestamp': self._extract_timestamp(line),
                            'level': self._extract_level(line)
                        })
        except Exception as e:
            raise Exception(f"Error reading log file: {e}")
        
        return results
    
    def _matches_filters(self, line, line_num):
        """Check if a line matches all active filters."""
        for filter_type, filter_value in self.filters:
            if filter_type == 'pattern':
                if not filter_value.search(line):
                    return False
            elif filter_type == 'level':
                if not filter_value.search(line):
                    return False
            elif filter_type == 'time_range':
                timestamp = self._extract_timestamp(line)
                if timestamp:
                    start_time, end_time = filter_value
                    if not (start_time <= timestamp <= end_time):
                        return False
        return True
    
    def _extract_timestamp(self, line):
        """Extract timestamp from log line."""
        # Common timestamp patterns
        patterns = [
            r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})',
            r'(\d{2}/\d{2}/\d{4} \d{2}:\d{2}:\d{2})',
            r'(\w{3} \d{2} \d{2}:\d{2}:\d{2})',
            r'(\d{2}-\d{2} \d{2}:\d{2}:\d{2})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, line)
            if match:
                try:
                    timestamp_str = match.group(1)
                    # Try different datetime formats
                    for fmt in ['%Y-%m-%d %H:%M:%S', '%m/%d/%Y %H:%M:%S', 
                               '%b %d %H:%M:%S', '%m-%d %H:%M:%S']:
                        try:
                            return datetime.strptime(timestamp_str, fmt)
                        except ValueError:
                            continue
                except:
                    continue
        return None
    
    def _extract_level(self, line):
        """Extract log level from line."""
        levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        for level in levels:
            if re.search(rf'\b{level}\b', line, re.IGNORECASE):
                return level
        return 'UNKNOWN'
    
    def output_text(self, results, verbose=False):
        """Output results in text format."""
        if not results:
            click.echo("No matching log entries found.")
            return
        
        click.echo(f"Found {len(results)} matching log entries:")
        click.echo("-" * 50)
        
        for result in results:
            line = result['content']
            level = result['level']
            
            if verbose:
                click.echo(f"Line {result['line_number']}: ", nl=False)
            
            if self.color and level in self.level_colors:
                colored_level = f"{self.level_colors[level]}{level}{Style.RESET_ALL}"
                # Highlight the level in the line
                line = re.sub(rf'\b{level}\b', colored_level, line, flags=re.IGNORECASE)
            
            click.echo(line)
    
    def output_json(self, results):
        """Output results in JSON format."""
        import json
        json_output = {
            'file': str(self.log_file),
            'total_entries': len(results),
            'entries': results
        }
        click.echo(json.dumps(json_output, indent=2, default=str))

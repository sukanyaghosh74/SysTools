#!/usr/bin/env python3
"""
Find Text Command

This module provides functionality to search for text patterns in files and directories
with various filtering and output options, similar to grep but with enhanced features.
"""

import re
import sys
from pathlib import Path
import click
from colorama import Fore, Style

@click.command()
@click.argument('pattern')
@click.argument('path', type=click.Path(exists=True, path_type=Path))
@click.option('--recursive', '-r', is_flag=True, default=True, help='Search recursively in subdirectories')
@click.option('--case-sensitive', '-s', is_flag=True, help='Case-sensitive search')
@click.option('--whole-word', '-w', is_flag=True, help='Match whole words only')
@click.option('--include', '-i', multiple=True, help='Include only files matching pattern (e.g., "*.py")')
@click.option('--exclude', '-e', multiple=True, help='Exclude files matching pattern (e.g., "*.log")')
@click.option('--exclude-dir', multiple=True, help='Exclude directories (e.g., ".git", "node_modules")')
@click.option('--count', '-c', is_flag=True, help='Show count of matches per file')
@click.option('--line-number', '-n', is_flag=True, help='Show line numbers')
@click.option('--context', '-C', type=int, default=0, help='Show N lines of context around matches')
@click.option('--max-count', '-m', type=int, help='Stop after N matches per file')
@click.option('--color/--no-color', default=True, help='Enable/disable colored output')
@click.option('--json', is_flag=True, help='Output in JSON format')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def find_text(pattern, path, recursive, case_sensitive, whole_word, include, exclude, 
              exclude_dir, count, line_number, context, max_count, color, json, verbose):
    """
    Search for text patterns in files and directories.
    
    PATTERN: The text pattern to search for (supports regex)
    PATH: File or directory to search in
    
    Examples:
        systools find-text "error" /var/log --include "*.log"
        systools find-text "TODO|FIXME" . --include "*.py" --line-number
        systools find-text "function.*\(" . --include "*.js" --context 2
    """
    try:
        searcher = TextSearcher(
            pattern=pattern,
            case_sensitive=case_sensitive,
            whole_word=whole_word,
            color=color
        )
        
        # Configure search options
        searcher.set_include_patterns(include)
        searcher.set_exclude_patterns(exclude)
        searcher.set_exclude_dirs(exclude_dir)
        searcher.set_context_lines(context)
        searcher.set_max_count(max_count)
        
        # Perform search
        results = searcher.search(path, recursive=recursive)
        
        if json:
            searcher.output_json(results)
        elif count:
            searcher.output_count(results)
        else:
            searcher.output_matches(results, line_number=line_number, verbose=verbose)
            
    except Exception as e:
        click.echo(f"{Fore.RED}Error during search: {e}", err=True)
        sys.exit(1)

class TextSearcher:
    """Text searcher with advanced filtering and output options."""
    
    def __init__(self, pattern, case_sensitive=False, whole_word=False, color=True):
        self.pattern = pattern
        self.case_sensitive = case_sensitive
        self.whole_word = whole_word
        self.color = color
        self.include_patterns = []
        self.exclude_patterns = []
        self.exclude_dirs = {'.git', '__pycache__', 'node_modules', '.venv', 'venv'}
        self.context_lines = 0
        self.max_count = None
        
        # Compile regex pattern
        flags = 0 if case_sensitive else re.IGNORECASE
        if whole_word:
            pattern = r'\b' + re.escape(pattern) + r'\b'
        else:
            # Allow regex patterns
            try:
                re.compile(pattern)
            except re.error:
                # Escape special characters if not valid regex
                pattern = re.escape(pattern)
        
        self.regex = re.compile(pattern, flags)
    
    def set_include_patterns(self, patterns):
        """Set file inclusion patterns."""
        self.include_patterns = [re.compile(p.replace('*', '.*')) for p in patterns]
    
    def set_exclude_patterns(self, patterns):
        """Set file exclusion patterns."""
        self.exclude_patterns = [re.compile(p.replace('*', '.*')) for p in patterns]
    
    def set_exclude_dirs(self, dirs):
        """Set directory exclusion patterns."""
        self.exclude_dirs.update(dirs)
    
    def set_context_lines(self, context):
        """Set number of context lines to show."""
        self.context_lines = context
    
    def set_max_count(self, max_count):
        """Set maximum number of matches per file."""
        self.max_count = max_count
    
    def search(self, path, recursive=True):
        """Search for pattern in the given path."""
        results = []
        
        if path.is_file():
            results.extend(self._search_file(path))
        elif path.is_dir():
            if recursive:
                results.extend(self._search_directory_recursive(path))
            else:
                # Search only files in the directory (not subdirectories)
                for file_path in path.iterdir():
                    if file_path.is_file() and self._should_search_file(file_path):
                        results.extend(self._search_file(file_path))
        
        return results
    
    def _search_directory_recursive(self, directory):
        """Search directory recursively."""
        results = []
        
        try:
            for item in directory.rglob('*'):
                if item.is_file() and self._should_search_file(item):
                    results.extend(self._search_file(item))
        except PermissionError:
            click.echo(f"{Fore.YELLOW}Warning: Permission denied accessing {directory}", err=True)
        
        return results
    
    def _should_search_file(self, file_path):
        """Check if file should be searched based on include/exclude patterns."""
        file_name = file_path.name
        
        # Check exclude patterns first
        for exclude_pattern in self.exclude_patterns:
            if exclude_pattern.search(file_name):
                return False
        
        # Check include patterns
        if self.include_patterns:
            for include_pattern in self.include_patterns:
                if include_pattern.search(file_name):
                    return True
            return False
        
        # Check exclude directories
        for part in file_path.parts:
            if part in self.exclude_dirs:
                return False
        
        return True
    
    def _search_file(self, file_path):
        """Search for pattern in a single file."""
        results = []
        match_count = 0
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                
                for line_num, line in enumerate(lines, 1):
                    if self.max_count and match_count >= self.max_count:
                        break
                    
                    if self.regex.search(line):
                        match_count += 1
                        
                        # Collect context lines if requested
                        context_before = []
                        context_after = []
                        
                        if self.context_lines > 0:
                            start_line = max(1, line_num - self.context_lines)
                            end_line = min(len(lines), line_num + self.context_lines)
                            
                            for i in range(start_line, line_num):
                                context_before.append({
                                    'line_number': i,
                                    'content': lines[i-1].rstrip(),
                                    'is_match': False
                                })
                            
                            for i in range(line_num + 1, end_line + 1):
                                context_after.append({
                                    'line_number': i,
                                    'content': lines[i-1].rstrip(),
                                    'is_match': False
                                })
                        
                        results.append({
                            'file': str(file_path),
                            'line_number': line_num,
                            'content': line.rstrip(),
                            'is_match': True,
                            'context_before': context_before,
                            'context_after': context_after
                        })
        
        except Exception as e:
            click.echo(f"{Fore.YELLOW}Warning: Error reading {file_path}: {e}", err=True)
        
        return results
    
    def output_matches(self, results, line_number=False, verbose=False):
        """Output search results in text format."""
        if not results:
            click.echo("No matches found.")
            return
        
        current_file = None
        total_matches = 0
        
        for result in results:
            file_path = result['file']
            
            # Print file header if it's a new file
            if file_path != current_file:
                if current_file is not None:
                    click.echo()  # Empty line between files
                current_file = file_path
                if verbose:
                    click.echo(f"{Fore.CYAN}File: {file_path}{Style.RESET_ALL}")
                else:
                    click.echo(f"{Fore.CYAN}{file_path}{Style.RESET_ALL}")
            
            # Print context before match
            for context_line in result['context_before']:
                self._print_line(context_line, line_number, prefix='-')
            
            # Print match line
            self._print_line(result, line_number, prefix=':')
            total_matches += 1
            
            # Print context after match
            for context_line in result['context_after']:
                self._print_line(context_line, line_number, prefix='-')
        
        if verbose:
            click.echo(f"\nTotal matches: {total_matches}")
    
    def _print_line(self, line_data, show_line_number, prefix=':'):
        """Print a single line with optional line number and highlighting."""
        line_num = line_data['line_number']
        content = line_data['content']
        is_match = line_data.get('is_match', False)
        
        # Build line prefix
        line_prefix = ""
        if show_line_number:
            line_prefix = f"{line_num:4d}{prefix}"
        
        # Highlight matches if color is enabled
        if self.color and is_match:
            highlighted_content = self._highlight_match(content)
        else:
            highlighted_content = content
        
        click.echo(f"{line_prefix}{highlighted_content}")
    
    def _highlight_match(self, content):
        """Highlight matching text in the content."""
        if not self.color:
            return content
        
        def highlight(match):
            return f"{Fore.RED}{Style.BRIGHT}{match.group()}{Style.RESET_ALL}"
        
        return self.regex.sub(highlight, content)
    
    def output_count(self, results):
        """Output match counts per file."""
        if not results:
            click.echo("No matches found.")
            return
        
        file_counts = {}
        for result in results:
            file_path = result['file']
            file_counts[file_path] = file_counts.get(file_path, 0) + 1
        
        total_matches = 0
        for file_path, count in sorted(file_counts.items()):
            click.echo(f"{count:4d} {file_path}")
            total_matches += count
        
        if len(file_counts) > 1:
            click.echo(f"{total_matches:4d} total")
    
    def output_json(self, results):
        """Output results in JSON format."""
        import json
        
        # Group results by file
        file_results = {}
        for result in results:
            file_path = result['file']
            if file_path not in file_results:
                file_results[file_path] = []
            
            # Clean up result for JSON serialization
            clean_result = {
                'line_number': result['line_number'],
                'content': result['content'],
                'context_before': result.get('context_before', []),
                'context_after': result.get('context_after', [])
            }
            file_results[file_path].append(clean_result)
        
        json_output = {
            'pattern': self.pattern,
            'total_matches': len(results),
            'files': file_results
        }
        
        click.echo(json.dumps(json_output, indent=2))

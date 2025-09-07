"""
Tests for Bash tools integration.
"""

import pytest
import subprocess
import tempfile
from pathlib import Path
import os
import json

class TestBashToolsIntegration:
    """Integration tests for Bash tools."""
    
    def test_sys_info_script_exists(self):
        """Test that sys-info script exists and is executable."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "sys_info.sh"
        assert script_path.exists()
        assert os.access(script_path, os.X_OK)
    
    def test_disk_usage_script_exists(self):
        """Test that disk-usage script exists and is executable."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "disk_usage.sh"
        assert script_path.exists()
        assert os.access(script_path, os.X_OK)
    
    def test_build_helper_script_exists(self):
        """Test that build-helper script exists and is executable."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "build_helper.sh"
        assert script_path.exists()
        assert os.access(script_path, os.X_OK)
    
    def test_sys_info_basic_execution(self):
        """Test basic execution of sys-info script."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "sys_info.sh"
        
        result = subprocess.run(
            [str(script_path), "--help"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        assert result.returncode == 0
        assert "SysTools - System Information Utility" in result.stdout
    
    def test_disk_usage_basic_execution(self):
        """Test basic execution of disk-usage script."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "disk_usage.sh"
        
        result = subprocess.run(
            [str(script_path), "--help"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        assert result.returncode == 0
        assert "SysTools - Disk Usage Utility" in result.stdout
    
    def test_build_helper_basic_execution(self):
        """Test basic execution of build-helper script."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "build_helper.sh"
        
        result = subprocess.run(
            [str(script_path), "--help"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        assert result.returncode == 0
        assert "SysTools - Build Helper Utility" in result.stdout
    
    def test_sys_info_json_output(self):
        """Test sys-info JSON output."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "sys_info.sh"
        
        result = subprocess.run(
            [str(script_path), "--json"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        assert result.returncode == 0
        
        # Try to parse JSON output
        try:
            json_data = json.loads(result.stdout)
            assert 'timestamp' in json_data
            assert 'hostname' in json_data
            assert 'os' in json_data
            assert 'cpu' in json_data
            assert 'memory' in json_data
        except json.JSONDecodeError:
            pytest.fail("sys-info JSON output is not valid JSON")
    
    def test_disk_usage_json_output(self):
        """Test disk-usage JSON output."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "disk_usage.sh"
        
        result = subprocess.run(
            [str(script_path), "--json"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        assert result.returncode == 0
        
        # Try to parse JSON output
        try:
            json_data = json.loads(result.stdout)
            assert 'timestamp' in json_data
            assert 'filesystems' in json_data
            assert 'inodes' in json_data
        except json.JSONDecodeError:
            pytest.fail("disk-usage JSON output is not valid JSON")
    
    def test_build_helper_check_deps(self):
        """Test build-helper dependency checking."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "build_helper.sh"
        
        result = subprocess.run(
            [str(script_path), "--check-deps"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        assert result.returncode == 0
        assert "Checking Build Dependencies" in result.stdout
    
    def test_build_helper_show_targets(self, sample_makefile):
        """Test build-helper target listing."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "build_helper.sh"
        
        result = subprocess.run(
            [str(script_path), "--targets", "--dir", str(sample_makefile.parent)],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        assert result.returncode == 0
        assert "Available Makefile Targets" in result.stdout
        assert "all" in result.stdout or "clean" in result.stdout
    
    def test_build_helper_dry_run(self, sample_makefile):
        """Test build-helper dry run."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "build_helper.sh"
        
        result = subprocess.run(
            [str(script_path), "--dry-run", "--dir", str(sample_makefile.parent)],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        assert result.returncode == 0
        assert "Dry run" in result.stdout
    
    def test_sys_info_verbose_mode(self):
        """Test sys-info verbose mode."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "sys_info.sh"
        
        result = subprocess.run(
            [str(script_path), "--verbose"],
            capture_output=True,
            text=True,
            timeout=15
        )
        
        assert result.returncode == 0
        assert "Operating System Information" in result.stdout
        assert "CPU Information" in result.stdout
        assert "Memory Information" in result.stdout
    
    def test_disk_usage_verbose_mode(self):
        """Test disk-usage verbose mode."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "disk_usage.sh"
        
        result = subprocess.run(
            [str(script_path), "--verbose"],
            capture_output=True,
            text=True,
            timeout=15
        )
        
        assert result.returncode == 0
        assert "Filesystem Usage" in result.stdout
        assert "Disk I/O Statistics" in result.stdout
    
    def test_disk_usage_largest_files(self, temp_dir):
        """Test disk-usage largest files functionality."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "disk_usage.sh"
        
        # Create some test files
        (temp_dir / "test1.txt").write_text("This is a test file")
        (temp_dir / "test2.txt").write_text("This is another test file with more content")
        
        result = subprocess.run(
            [str(script_path), "--largest", str(temp_dir)],
            capture_output=True,
            text=True,
            timeout=15
        )
        
        assert result.returncode == 0
        assert "Largest Directories" in result.stdout
        assert "Largest Files" in result.stdout
    
    def test_build_helper_clean(self, sample_makefile):
        """Test build-helper clean functionality."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "build_helper.sh"
        
        result = subprocess.run(
            [str(script_path), "--clean", "--dir", str(sample_makefile.parent)],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        assert result.returncode == 0
        assert "Cleaning Build Artifacts" in result.stdout
    
    def test_script_error_handling(self):
        """Test error handling in bash scripts."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "sys_info.sh"
        
        # Test with invalid option
        result = subprocess.run(
            [str(script_path), "--invalid-option"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        assert result.returncode != 0
        assert "Unknown option" in result.stderr or "Unknown option" in result.stdout
    
    def test_script_timeout_handling(self):
        """Test that scripts don't hang indefinitely."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "sys_info.sh"
        
        # Test with a reasonable timeout
        result = subprocess.run(
            [str(script_path)],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        assert result.returncode == 0
        assert len(result.stdout) > 0
    
    def test_script_permissions(self):
        """Test that scripts have correct permissions."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "sys_info.sh"
        
        # Check that script is executable
        stat_info = os.stat(script_path)
        assert stat_info.st_mode & 0o111  # Check executable bit
    
    def test_script_shebang(self):
        """Test that scripts have correct shebang."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "sys_info.sh"
        
        with open(script_path, 'r') as f:
            first_line = f.readline().strip()
            assert first_line.startswith('#!/bin/bash')
    
    def test_script_syntax(self):
        """Test that scripts have valid bash syntax."""
        script_path = Path(__file__).parent.parent / "systools" / "bash_tools" / "sys_info.sh"
        
        # Use bash -n to check syntax without executing
        result = subprocess.run(
            ["bash", "-n", str(script_path)],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        assert result.returncode == 0, f"Syntax error in {script_path}: {result.stderr}"
    
    def test_all_scripts_syntax(self):
        """Test that all bash scripts have valid syntax."""
        bash_tools_dir = Path(__file__).parent.parent / "systools" / "bash_tools"
        
        for script_file in bash_tools_dir.glob("*.sh"):
            result = subprocess.run(
                ["bash", "-n", str(script_file)],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            assert result.returncode == 0, f"Syntax error in {script_file}: {result.stderr}"

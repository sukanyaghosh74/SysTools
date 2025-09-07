#!/usr/bin/env python3
"""
SysTools - A collection of Linux/Bash CLI utilities for debugging, data wrangling, log parsing, and build automation.
"""

from setuptools import setup, find_packages
import os

# Read the README file for long description
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="systools",
    version="1.0.0",
    author="SysTools Contributors",
    author_email="systools@example.com",
    description="A collection of Linux/Bash CLI utilities for debugging, data wrangling, log parsing, and build automation",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/sukanyaghosh74/systools",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: POSIX :: Linux",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Unix Shell",
        "Topic :: System :: Systems Administration",
        "Topic :: Utilities",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    entry_points={
        "console_scripts": [
            "systools=systools.__main__:main",
        ],
    },
    include_package_data=True,
    package_data={
        "systools": ["bash_tools/*.sh"],
    },
    zip_safe=False,
)

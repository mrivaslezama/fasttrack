#!/usr/bin/env python3
"""FastTrack v4.0 - Hacking Koans
Interactive pentesting trainer inspired by Ruby Koans.
"""

from setuptools import setup, find_packages
import os

here = os.path.abspath(os.path.dirname(__file__))

with open(os.path.join(here, "README.md"), encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="fasttrack",
    version="4.0.0",
    description="Interactive pentesting trainer inspired by Ruby Koans",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="FastTrack",
    license="MIT",
    python_requires=">=3.8",
    py_modules=["fasttrack"],
    entry_points={
        "console_scripts": [
            "fasttrack=fasttrack:main",
        ],
    },
    package_data={
        "": ["*.md", "*.txt"],
    },
    data_files=[
        ("share/fasttrack/core", [
            "core/__init__.py",
            "core/checkpoint.py",
            "core/machine.py",
            "core/feedback.py",
            "core/artifacts.py",
            "core/virtual_fs.py",
            "core/virtual_shell.py",
        ]),
        ("share/fasttrack/tools", [
            "tools/__init__.py",
            "tools/nmap_sim.py",
            "tools/gobuster_sim.py",
            "tools/curl_sim.py",
            "tools/ssh_sim.py",
            "tools/sqlmap_sim.py",
        ]),
        ("share/fasttrack/machines", [
            "machines/__init__.py",
            "machines/box_01_pitstop.py",
            "machines/box_02_cryptolab.py",
            "machines/box_03_webshrine.py",
            "machines/box_04_shadowrealm.py",
        ]),
    ],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Security",
    ],
)

#!/usr/bin/env python3
"""
Setup configuration for Turbo Sync Go
Multi-chain DeFi Analytics and Historical Data Aggregator
"""

from setuptools import setup, find_packages
from pathlib import Path

here = Path(__file__).parent.resolve()
long_description = (here / "README.md").read_text(encoding="utf-8")

setup(
    name="turbo-sync-go",
    version="1.0.0",
    description="Multi-chain DeFi Analytics and Historical Data Aggregator for Base, Mantle, and Solana",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="turbo-Sync-go contributors",
    author_email="contact@turbosyncgo.dev",
    url="https://github.com/turbo-sync-go/turbo-sync-go",
    license="MIT",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Financial and Insurance Industry",
        "License :: OSI Approved :: MIT License",
        "Natural Language :: English",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Office/Business :: Financial",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.9",
    packages=find_packages(exclude=["tests", "docs"]),
    install_requires=[
        "requests>=2.31.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.5.0",
        "aiohttp>=3.9.0",
        "web3>=6.11.0",
        "pandas>=2.1.0",
        "PyYAML>=6.0",
        "tenacity>=8.2.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "pytest-asyncio>=0.23.0",
            "black>=23.12.0",
            "flake8>=6.1.0",
            "mypy>=1.8.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "turbo-sync-go=main:main",
        ],
    },
    project_urls={
        "Bug Reports": "https://github.com/turbo-sync-go/turbo-sync-go/issues",
        "Documentation": "https://github.com/turbo-sync-go/turbo-sync-go/wiki",
        "Source Code": "https://github.com/turbo-sync-go/turbo-sync-go",
    },
)
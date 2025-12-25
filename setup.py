"""
Legal Advisory Expert System
============================

A comprehensive legal advisory system built with Python and Streamlit.
Provides rule-based legal reasoning, case analysis, and document processing.

Author: Legal AI Team
License: MIT
"""

from setuptools import setup, find_packages

setup(
    name="legal-advisory-expert-system",
    version="1.0.0",
    description="Legal Advisory Expert System with AI-powered reasoning",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Legal AI Team",
    author_email="legal-ai@example.com",
    url="https://github.com/legal-ai/expert-system",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    install_requires=[
        "streamlit>=1.28.0",
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "nltk>=3.8",
        "scikit-learn>=1.3.0",
        "python-docx>=0.8.11",
        "PyPDF2>=3.0.1",
        "plotly>=5.15.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ]
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Legal",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    keywords="legal, expert-system, ai, streamlit, nlp",
    entry_points={
        "console_scripts": [
            "legal-advisor=main:main",
        ],
    },
)
"""
Delta Project - Production Setup Configuration

Setuptools configuration for installing the Delta Project package.
Supports Python 3.10+ with PyTorch for AI models.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read long description from README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8") if (this_directory / "README.md").exists() else ""

setup(
    name="delta-project",
    version="1.0.0",
    description="Delta Project: AI-Driven Self-Healing Network Framework with Structured Randomness Algorithm (SRA)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Delta Team",
    author_email="contact@delta-project.org",
    url="https://github.com/delta-project/delta",
    license="MIT",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    include_package_data=True,
    install_requires=[
        # Core
        "numpy>=1.26.0",
        "pandas>=2.1.0",
        
        # Deep Learning
        "torch>=2.0.0",
        
        # Machine Learning
        "scikit-learn>=1.3.0",
        "joblib>=1.3.0",
        
        # Web Framework
        "flask>=3.0.0",
        "flask-cors>=4.0.0",
        "gunicorn>=21.0.0",
        
        # HTTP
        "requests>=2.31.0",
        
        # Utilities
        "psutil>=5.9.0",
        "colorama>=0.4.6",
        "python-dateutil>=2.8.2",
    ],
    extras_require={
        "gns3": ["gns3fy>=0.9.0"],
        "sdn": ["os-ken>=2.5.0", "eventlet>=0.33.0"],
        "dev": ["pytest>=7.4.0", "pytest-cov>=4.1.0"],
        "all": ["gns3fy>=0.9.0", "os-ken>=2.5.0", "eventlet>=0.33.0", "pytest>=7.4.0"],
    },
    entry_points={
        "console_scripts": [
            "delta-server=main_server:main",
            "delta-train=train_models:main",
            "delta-preflight=preflight_check:main",
        ],
    },
    python_requires=">=3.10",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "Intended Audience :: Science/Research",
        "Topic :: System :: Networking",
        "Topic :: System :: Monitoring",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    keywords="network, ai, self-healing, anomaly-detection, pytorch, sra",
    project_urls={
        "Documentation": "https://github.com/delta-project/delta/wiki",
        "Source": "https://github.com/delta-project/delta",
        "Issues": "https://github.com/delta-project/delta/issues",
    },
)

from setuptools import setup, find_packages

setup(
    name="crop-intelligence",
    version="1.0.0",
    packages=find_packages(),
    include_package_data=True,
    package_data={
        "crop_intelligence": ["data/*.json", "data/*.csv"],
    },
    install_requires=[
        "fastapi>=0.100.0",
        "pydantic>=2.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "httpx>=0.24.0",
            "uvicorn>=0.23.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "crop-intelligence=crop_intelligence.cli:main",
        ],
    },
)

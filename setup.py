from setuptools import setup, find_packages

setup(
    name="skillhub-cli",
    version="1.0.0",
    description="Search, install, and share AI agent skills",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="gardvori",
    url="https://github.com/gardvori/skillhub-cli",
    py_modules=["skillhub"],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "skillhub=skillhub:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Software Development :: Libraries",
    ],
)

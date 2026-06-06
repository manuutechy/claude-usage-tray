from setuptools import setup, find_packages

setup(
    name="claude-usage-tray",
    version="1.0.0",
    description="Linux system tray app for monitoring Anthropic Claude API usage",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="claude-usage-tray contributors",
    url="https://github.com/manuutechy/claude-usage-tray",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        # GTK bindings are system packages, not pip — see README
    ],
    extras_require={
        "icon": ["cairosvg", "Pillow"],
    },
    entry_points={
        "console_scripts": [
            "claude-tray = claude_tray.__main__:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: POSIX :: Linux",
        "Environment :: X11 Applications :: GTK",
        "Topic :: Utilities",
    ],
    keywords=["claude", "anthropic", "tray", "linux", "gtk", "system-tray"],
)

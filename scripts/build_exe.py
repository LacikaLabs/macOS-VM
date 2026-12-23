#!/usr/bin/env python3
"""
Build script to create .exe desktop application using PyInstaller.
"""

import os
import sys
import subprocess


def main():
    """Build the executable with PyInstaller."""
    print("Building macOS-VM .exe application...")
    print("=" * 60)

    # Determine the project root
    project_root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_root)

    # Check if PyInstaller is installed
    try:
        import PyInstaller
        print("✓ PyInstaller is available")
    except ImportError:
        print("✗ PyInstaller not found. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"],
                      check=True)
        print("✓ PyInstaller installed successfully")

    # PyInstaller specification
    spec_file = """
    {
        "onefile": true,
        "noconsole": true,
        "icon": null,
        "add-data": [
            "README.md;."
        ],
        "includes": [
            "tkinter",
            "tkinter.ttk",
            "subprocess",
            "os",
            "sys"
        ],
        "exclude-modules": [
            "unittest",
            "email",
            "xml",
            "http",
            "zip",
            "sqlite",
            "cmd"
        ]
    }
    """

    # Build command
    build_cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--noconsole",
        "--name", "macOS-VM",
        "--workpath", "build",
        "--distpath", "dist",
        "src/main.py"
    ]

    print(f"Running: {' '.join(build_cmd)}")
    print()

    try:
        subprocess.run(build_cmd, check=True, capture_output=True, text=True)
        print("=" * 60)
        print("✓ Build completed successfully!")
        print("=" * 60)
        print("\nThe executable has been created at: dist/macOS-VM.exe")
        print("\nYou can now distribute this .exe file for users to boot macOS VMs.")

        # Copy README to dist
        if os.path.exists("README.md"):
            import shutil
            shutil.copy("README.md", "dist/")
            print("✓ README.md copied to dist directory")

    except subprocess.CalledProcessError as e:
        print("=" * 60)
        print("✗ Build failed!")
        print("=" * 60)
        print(f"Error: {e}")
        if e.stdout:
            print(f"stdout: {e.stdout}")
        if e.stderr:
            print(f"stderr: {e.stderr}")
        sys.exit(1)


if __name__ == "__main__":
    main()
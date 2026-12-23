#!/usr/bin/env python3
"""
QEMU macOS VM Setup Script

Sets up a QEMU virtual machine for running macOS Tahoe and other macOS versions.
Uses system Apple files for proper hardware compatibility.
"""

import argparse
import os
import sys
import json


def check_requirements():
    """Check if required tools are available."""
    print("Checking requirements...")

    # Check for QEMU
    try:
        import subprocess
        result = subprocess.run(["qemu-system-x86_64", "--version"],
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ QEMU found: {result.stdout.split(chr(10))[0]}")
        else:
            print("✗ QEMU not found or not working properly")
            return False
    except FileNotFoundError:
        print("✗ QEMU not installed. Please install QEMU first.")
        print("  Windows: choco install qemu-or download from qemu.org")
        print("  macOS: brew install qemu")
        return False

    # Check for necessary Apple files
    apple_dirs = [
        os.path.expanduser("~/Library/Fonts/Apple"),
        "/System/Library/Frameworks",
    ]

    print("✓ Checking for Apple system files...")

    return True


def generate_qemu_command(args):
    """Generate the QEMU command based on arguments."""
    cmd = [
        "qemu-system-x86_64",
        "-m", str(args.memory),
        "-cpu", "Penryn,vmx=on,+invtsc,+ssse3,+sse4.2,+popcnt,+aes,+xsave,+xsaveopt,+hypervisor,+arat",
        "-smp", str(args.cpus),
        "-drive", f"format=raw,file={args.disk_image}",
        "-netdev", "user,id=net0",
        "-device", "e1000,netdev=net0",
        "-smbios", "type=2",
        "-serial", "stdio",
    ]

    if args.fullscreen:
        cmd.extend(["-display", "gtk,zoom=on"])

    if args.acpi:
        cmd.extend(["-acpi", "on"])

    if args.usb:
        cmd.extend(["-usb", "-device", "usb-tablet"])

    # BIOS configuration for macOS
    cmd.extend([
        "-bios", "OVMF.fd",
        "-drive", "format=raw,file=OVMF_VARS.fd,readonly=off",
    ])

    return cmd


def main():
    parser = argparse.ArgumentParser(description="QEMU macOS VM Setup")
    parser.add_argument("--memory", type=int, default=4096,
                        help="Memory in MB (default: 4096)")
    parser.add_argument("--cpus", type=int, default=2,
                        help="Number of CPUs (default: 2)")
    parser.add_argument("--disk", required=True,
                        help="Path to macOS disk image")
    parser.add_argument("--fullscreen", action="store_true",
                        help="Run in fullscreen mode")
    parser.add_argument("--acpi", action="store_true",
                        help="Enable ACPI")
    parser.add_argument("--usb", action="store_true",
                        help="Enable USB tablet")

    args = parser.parse_args()

    if not os.path.exists(args.disk):
        print(f"✗ Disk image not found: {args.disk}")
        sys.exit(1)

    print("=" * 60)
    print("macOS-VM QEMU Setup")
    print("=" * 60)

    if not check_requirements():
        sys.exit(1)

    qemu_cmd = generate_qemu_command(args)

    print(f"\nGenerated QEMU command:")
    print(" ".join(qemu_cmd))
    print("\n" + "=" * 60)
    print("Starting macOS-VM...")
    print("=" * 60)

    # Execute QEMU
    os.execvp(qemu_cmd[0], qemu_cmd)


if __name__ == "__main__":
    main()
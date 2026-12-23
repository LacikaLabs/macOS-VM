#!/usr/bin/env python3
"""
macOS-VM Desktop Application

A desktop application for booting genuine macOS Tahoe and other macOS versions
using QEMU virtualization.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import subprocess
import os
import sys


class macOSVMApp:
    """Main application class for macOS-VM."""

    def __init__(self, root):
        self.root = root
        self.root.title("macOS-VM")
        self.root.geometry("400x500")
        self.root.resizable(False, False)

        # Set up the main frame
        self.main_frame = ttk.Frame(root, padding="20")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # App title
        self.title_label = ttk.Label(
            self.main_frame,
            text="macOS-VM",
            font=("Helvetica", 24, "bold")
        )
        self.title_label.pack(pady=(0, 20))

        # Description
        self.desc_label = ttk.Label(
            self.main_frame,
            text="Boot genuine macOS Tahoe and other macOS versions\nusing QEMU virtualization",
            font=("Helvetica", 10),
            justify=tk.CENTER
        )
        self.desc_label.pack(pady=(0, 20))

        # Memory setting
        self.memory_frame = ttk.LabelFrame(self.main_frame, text="Memory (MB)", padding="10")
        self.memory_frame.pack(fill=tk.X, pady=5)
        self.memory_var = tk.IntVar(value=4096)
        self.memory_spinbox = ttk.Spinbox(
            self.memory_frame, from_=512, to=16384,
            textvariable=self.memory_var, width=10
        )
        self.memory_spinpack.pack(side=tk.LEFT)

        # CPU setting
        self.cpu_frame = ttk.LabelFrame(self.main_frame, text="CPUs", padding="10")
        self.cpu_frame.pack(fill=tk.X, pady=5)
        self.cpu_var = tk.IntVar(value=2)
        self.cpu_spinbox = ttk.Spinbox(
            self.cpu_frame, from_=1, to=8,
            textvariable=self.cpu_var, width=10
        )
        self.cpu_spinpack.pack(side=tk.LEFT)

        # Disk image selection
        self.disk_frame = ttk.LabelFrame(self.main_frame, text="macOS Disk Image", padding="10")
        self.disk_frame.pack(fill=tk.X, pady=5)
        self.disk_path_var = tk.StringVar()
        self.disk_entry = ttk.Entry(
            self.disk_frame, textvariable=self.disk_path_var, width=30
        )
        self.disk_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.disk_button = ttk.Button(
            self.disk_frame, text="Browse...",
            command=self.browse_disk_image
        )
        self.disk_button.pack(side=tk.RIGHT, padx=(5, 0))

        # Options frame
        self.options_frame = ttk.LabelFrame(self.main_frame, text="Options", padding="10")
        self.options_frame.pack(fill=tk.X, pady=5)

        self.fullscreen_var = tk.BooleanVar(value=True)
        self.fullscreen_check = ttk.Checkbutton(
            self.options_frame, text="Fullscreen mode",
            variable=self.fullscreen_var
        )
        self.fullscreen_check.pack(anchor=tk.W)

        self.acpi_var = tk.BooleanVar(value=True)
        self.acpi_check = ttk.Checkbutton(
            self.options_frame, text="Enable ACPI",
            variable=self.acpi_var
        )
        self.acpi_check.pack(anchor=tk.W)

        self.usb_var = tk.BooleanVar(value=False)
        self.usb_check = ttk.Checkbutton(
            self.options_frame, text="USB tablet",
            variable=self.usb_var
        )
        self.usb_check.pack(anchor=tk.W)

        # Start button
        self.start_button = ttk.Button(
            self.main_frame,
            text="Start macOS VM",
            command=self.start_vm,
            style="Accent.TButton"
        )
        self.start_button.pack(fill=tk.X, pady=30)

        # Status label
        self.status_label = ttk.Label(
            self.main_frame,
            text="Ready to start macOS VM",
            font=("Helvetica", 8),
            foreground="gray"
        )
        self.status_label.pack(side=tk.BOTTOM, pady=10)

        # Configure style
        self.root.style = ttk.Style()
        self.root.style.configure("Accent.TButton", font=("Helvetica", 10, "bold"))

    def browse_disk_image(self):
        """Open file dialog to select macOS disk image."""
        file_path = filedialog.askopenfilename(
            title="Select macOS Disk Image",
            filetypes=[
                ("Disk images", "*.dmg *.qcow2 *.raw"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            self.disk_path_var.set(file_path)
            self.status_label.config(
                text=f"Selected: {os.path.basename(file_path)}",
                foreground="green"
            )

    def start_vm(self):
        """Start the QEMU virtual machine."""
        disk_image = self.disk_path_var.get()
        memory = self.memory_var.get()
        cpus = self.cpu_var.get()
        fullscreen = self.fullscreen_var.get()
        acpi = self.acpi_var.get()
        usb = self.usb_var.get()

        if not disk_image:
            messagebox.showerror(
                "Error",
                "Please select a macOS disk image first."
            )
            return

        # Build QEMU command
        qemu_cmd = [
            "qemu-system-x86_64",
            "-m", str(memory),
            "-cpu", "Penryn,vmx=on,+invtsc,+ssse3,+sse4.2,+popcnt,+aes,+xsave,+xsaveopt,+hypervisor,+arat",
            "-smp", str(cpus),
            "-drive", f"format=raw,file={disk_image}",
            "-netdev", "user,id=net0",
            "-device", "e1000,netdev=net0",
            "-smbios", "type=2",
            "-serial", "stdio",
        ]

        if fullscreen:
            qemu_cmd.extend(["-display", "gtk,zoom=on"])

        if acpi:
            qemu_cmd.extend(["-acpi", "on"])

        if usb:
            qemu_cmd.extend(["-usb", "-device", "usb-tablet"])

        qemu_cmd.extend([
            "-bios", "OVMF.fd",
            "-drive", "format=raw,file=OVMF_VARS.fd,readonly=off",
        ])

        self.status_label.config(
            text="Starting QEMU...",
            foreground="orange"
        )
        self.start_button.config(state=tk.DISABLED)

        try:
            subprocess.Popen(qemu_cmd)
            self.status_label.config(
                text="QEMU started successfully",
                foreground="green"
            )
        except FileNotFoundError:
            messagebox.showerror(
                "Error",
                "QEMU not found. Please ensure QEMU is installed and in your PATH."
            )
            self.start_button.config(state=tk.NORMAL)
            self.status_label.config(
                text="Ready to start macOS VM",
                foreground="gray"
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start QEMU: {e}")
            self.start_button.config(state=tk.NORMAL)
            self.status_label.config(
                text="Ready to start macOS VM",
                foreground="gray"
            )


def main():
    """Main entry point for the application."""
    root = tk.Tk()
    app = macOSVMApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
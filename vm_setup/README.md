# Virtual Machines

This folder contains the scripts for running & checkpointing some virtual machines that use the ansible scripts.

These are kept SIMPLE. Basic batch scripts, or python scripts.


## Alma-Linux

A basic Alma-Linux install. Used for providing an up to date baseline for other roles.

### Setup

1. Install QEMU for Windows and Python 3. Add `qemu-system-x86_64.exe` and `qemu-img.exe` to `PATH`.
2. Put `AlmaLinux-10.1-x86_64-dvd.iso` in `C:\VirtualMachines\AlmaLinux`.
3. From the repository root, run `py -3 .\vm_setup\alma_linux.py install`. Complete the Alma Linux installer; the script creates `almalinux.qcow2`.
4. Create the first updated checkpoint with `py -3 .\vm_setup\alma_linux.py checkpoint`.

### Checkpointing

The Python script keeps dated checkpoints and records the current one in `almalinux-current.txt`. Existing checkpoint files are not overwritten. Before the pointer file exists, it uses `almalinux-live-checkpoint.qcow2` if present, otherwise `almalinux.qcow2`.

1. From the repository root, run `py -3 .\vm_setup\alma_linux.py checkpoint`.
2. The script copies the current checkpoint to `alma-linux-checkpoint-temp.qcow2` and boots that copy.
3. In Alma Linux, run `sudo dnf update -y`, reboot if needed, then shut down the VM.
4. When prompted, enter `y` to promote the temporary image to a new dated checkpoint, or press Enter to discard it and keep the previous checkpoint.

### Start

Run `py -3 .\vm_setup\alma_linux.py start` to start the current checkpoint in snapshot mode. Changes made during this session are discarded when the VM exits.

Use `alma_linux.py` for installation, starts, and checkpoints; it selects the current checkpoint automatically. Pass `--vm-dir "path"` before the command if the image directory is not `C:\VirtualMachines\AlmaLinux`.

## Agentic Dev VM

This VM is used 





## Agentic Firewall VM




## Ansible Tester
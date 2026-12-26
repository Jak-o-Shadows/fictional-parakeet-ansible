# Virtual Machines

This folder contains the scripts for running & checkpointing some virtual machines that use the ansible scripts.

These are kept SIMPLE. Basic batch scripts, or python scripts.

## Using `manage.py`

Install QEMU for Windows and Python. Add `qemu-system-x86_64.exe` and `qemu-img.exe` to `PATH`.

### Install

Use `python manage.py --vm-dir C:\VirtualMachines\YourNewFolder install --iso filepath_iso`

### Checkpointing

The Python script keeps dated checkpoints and records the current one in `current.txt`. Existing checkpoint files are not overwritten. Before the pointer file exists, it uses `almalinux-live-checkpoint.qcow2` if present, otherwise `almalinux.qcow2`.

 1. From the repository root, run `python manage.py checkpoint`.
 2. The script copies the current checkpoint to `alma-linux-checkpoint-temp.qcow2` and boots that copy.
 3. In Alma Linux, run `sudo dnf update -y`, reboot if needed, then shut down the VM.
 4. When prompted, enter `y` to promote the temporary image to a new dated checkpoint, or press Enter to discard it and keep the previous checkpoint.

### Start

Run `python manage.py start` to start the current checkpoint in snapshot mode. Changes made during this session are discarded when the VM exits.

Use `manage.py` for installation, starts, and checkpoints; it selects the current checkpoint automatically. Pass `--dir-vm "path"` before the command.


## Specific VMs

### Alma-Linux

A basic Alma-Linux install. Used for providing an up to date baseline for other roles.

#### Setup

 TODO: Copied an old one, so havent'run this yet


#### Checkpointing

`python manage.py --vm-dir C:\VirtualMachines\AlmaLinux\ checkpoint`

#### Start

`python manage.py --vm-dir C:\VirtualMachines\AlmaLinux\ start`


### Agentic Dev VM

This VM is used 





## Agentic Firewall VM




## Ansible Tester
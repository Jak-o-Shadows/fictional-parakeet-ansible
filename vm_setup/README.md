# Virtual Machines

This folder contains the scripts for running & checkpointing some virtual machines that use the ansible scripts.

These are kept SIMPLE. Basic batch scripts, or python scripts.

## Using `manage.py`

Install Python and QEMU for Windows. Add `qemu-system-x86_64.exe` and `qemu-img.exe` to `PATH`.

Run these commands from this `vm_setup` directory. Each command requires `--dir-vm` before the subcommand; it names the directory for that VM's disk images.

### Install a VM

Create a disk and launch the installer with `python manage.py --dir-vm "C:\VirtualMachines\YourNewFolder" install --iso "C:\path\to\installer.iso"`.

The disk is `installed.qcow2` and defaults to 10G. Set `--disk-size` after `install` to choose another size, for example `--disk-size 40G`.

### Checkpoint before updating

1. Run `python manage.py --dir-vm "C:\VirtualMachines\YourNewFolder" checkpoint`.
2. The script creates `checkpoint-temp.qcow2` as a qcow2 overlay backed by `live-checkpoint.qcow2` if it exists, or by the current image otherwise, then boots the overlay.
3. Update the guest VM, then shut it down.
4. When prompted, enter `y` to promote the temporary image, or press Enter to discard it and keep the previous image.

On promotion, the updated temporary image is copied to `checkpoint-<UTC date and time>.qcow2`, made read-only, and recorded in `current.txt`. The updated temporary image itself becomes the new writable `live-checkpoint.qcow2`. If it was based on an earlier live image, that backing layer is renamed to `live-checkpoint-<UTC timestamp>.qcow2` and made read-only so both copies retain a valid backing chain. Keep the base image and all earlier checkpoint/backing layers in place. If QEMU exits with an error, the temporary image is left in place for inspection.

### Start a VM

Run `python manage.py --dir-vm "C:\VirtualMachines\YourNewFolder" start` to create (if needed) and start the persistent writable `live-checkpoint.qcow2` image. Changes made during this run are retained and included in the next checkpoint.

### Branching off

**TODO CHECK THIS**

Shut down the source VM. Choose the checkpoint file you want to branch from.
Create a separate directory and copy the checkpoint into it as installed.qcow2. In PowerShell, for example: New-Item -ItemType Directory -Force "C:\VirtualMachines\AlmaLinux-Branch" then qemu-img convert -p -f qcow2 -O qcow2 "C:\VirtualMachines\AlmaLinux\<checkpoint-file>.qcow2" "C:\VirtualMachines\AlmaLinux-Branch\installed.qcow2".
Before connecting the clone to a shared network, give it a unique hostname and regenerate its machine ID and SSH host keys.
Start the copied disk as a normal writable VM. You can then use manage.py checkpoint with the branch directory to make dated updates for that VM.


## Specific VMs

### Alma-Linux

A basic Alma-Linux install. Used for providing an up to date baseline for other roles.

#### Install

TODO: Haven't actually un this yet, so can't put it in.

#### Checkpointing

 1. Run `python manage.py --dir-vm "C:\VirtualMachines\AlmaLinux" checkpoint`
 2. In the guest, run `sudo dnf update -y`, reboot if needed, then shut it down.
 3. Confirm promotion when prompted to make the updated image current.

#### Start

`python manage.py --dir-vm "C:\VirtualMachines\AlmaLinux" start`


### Agentic Dev VM

This VM is used 





## Agentic Firewall VM




## Ansible Tester
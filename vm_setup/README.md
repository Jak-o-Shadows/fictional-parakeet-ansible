# Virtual Machines

This folder contains the scripts for running & checkpointing some virtual machines that use the ansible scripts.

These are kept SIMPLE. Basic batch scripts, or python scripts.


## Alma-Linux

A basic Alma-Linux install. Used for providing an up to date baseline for other roles.

### Setup

 1. Run `alma-linux-create.bat`. Install it. Reboot several times an update.
 2. Create initial checkpoint. To do this, copy the new `almalinux.qcow2` to `almalinux-live-checkpoint.qcow2`, e.g. with `cp almalinux.qcow2 almalinux-live-checkpoint.qcow2`. This is required because the checkpoint script overwrites the latest *live* version with the latest checkpoint.


### Checkpointing

Checkpointing is used to provide up to date package versions. To do a checkpoint:

 1. Start the VM
 2. Update (e.g. `dnf update -y`)
 3. Run `alma-linux-checkpoint.bat` 


### Start

To start the VM, run `alma-linux-start.bat`

## Agentic Dev VM

This VM is used 





## Agentic Firewall VM




## Ansible Tester
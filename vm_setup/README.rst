===============
Virtual Machines
================

This folder contains the scripts for running & checkpointing some virtual machines that use the ansible scripts.

These are kept SIMPLE. Basic batch scripts, or python scripts.

.. contents::
  :depth: 3
  :local:

Using :code:`manage.py`
=======================

Install Python and QEMU for Windows. Add :code:`qemu-system-x86_64.exe` and :code:`qemu-img.exe` to :code:`PATH`.

Run these commands from this :code:`vm_setup` directory. Each command requires :code:`--dir-vm` before the subcommand; it names the directory for that VM's disk images.

Install a VM
------------

Create a disk and launch the installer with :code:`python manage.py --dir-vm "C:\\VirtualMachines\\YourNewFolder" install --iso "C:\\path\\to\\installer.iso"`.

The disk is :code:`installed.qcow2` and defaults to 10G. Set :code:`--disk-size` after :code:`install` to choose another size, for example :code:`--disk-size 40G`.

Image files and checkpoint workflow
-----------------------------------

The diagram shows how the image files relate during an update. The timestamped live-checkpoint is a copy used as the update overlay's backing file. If the current image is itself an overlay, that copy retains its earlier backing-file reference, so keep those earlier images too.

.. graphviz::

   digraph checkpoint_files {
     graph [rankdir=TB, nodesep=0.5, ranksep=0.7];
     node [shape=box, style="rounded"];
     edge [fontsize=10];

     current_txt [label="current.txt\n(current image filename)"];
     current_before [label="Current image\n(installed.qcow2 initially;\nthen the file named by current.txt)"];
     snapshot_copy [label="live-checkpoint-<UTC>.qcow2\n(read-only file copy)"];
     temp_overlay [label="checkpoint-temp.qcow2\n(writable update overlay)"];
     checkpoint [label="checkpoint-<UTC>.qcow2\n(read-only promoted checkpoint)"];
     current_after [label="Current image\n(same filename, recreated as\na writable overlay)"];

     current_txt -> current_before [
       style=dashed,
       label="selects\n(absent initially: installed.qcow2)"
     ];
     current_before -> snapshot_copy [label="copy"];
     snapshot_copy -> temp_overlay [label="create overlay\n(backing file)"];
     temp_overlay -> checkpoint [label="rename on promotion;\nmake read-only"];
     current_before -> current_after [label="delete old file;\nreuse its filename"];
     checkpoint -> current_after [label="create writable overlay\n(backed by checkpoint)"];
     current_after -> current_txt [label="record filename"];
   }

The fixed :code:`live-checkpoint.qcow2` used by :code:`start` is separate and is not part of this checkpoint flow.

Checkpoint before updating
--------------------------

1. Run :code:`python manage.py --dir-vm "C:\\VirtualMachines\\YourNewFolder" checkpoint`.
2. The script copies the current image (the file named by :code:`current.txt`, or :code:`installed.qcow2` initially) to a timestamped read-only :code:`live-checkpoint-<UTC>.qcow2`, then creates :code:`checkpoint-temp.qcow2` as an overlay backed by that copy.
3. Update the guest VM, then shut it down.
4. When prompted, enter :code:`y` to promote the temporary image, or press Enter to discard it and keep the previous image.

On promotion, :code:`checkpoint-temp.qcow2` is renamed to :code:`checkpoint-<UTC>.qcow2` and made read-only. The old current image is deleted and recreated at the same path as a writable overlay backed by the new checkpoint; :code:`current.txt` records that path. Keep earlier backing images in place. If QEMU exits with an error, the temporary image is left in place for inspection.

Start a VM
----------

Run :code:`python manage.py --dir-vm "C:\\VirtualMachines\\YourNewFolder" start` to create (if needed) and start the persistent writable :code:`live-checkpoint.qcow2` image. This is separate from the timestamped :code:`live-checkpoint-<UTC>.qcow2` copy used by the checkpoint workflow.

Branching off
-------------

Create a disposable VM from a promoted checkpoint without reinstalling. The branch is a small writable overlay; the checkpoint and its backing files remain shared and unchanged.

1. Shut down the source VM. Choose a promoted :code:`checkpoint-<UTC>.qcow2` and keep its backing files in their existing locations.
2. Create a directory for the branch:

   .. code-block:: bat

      mkdir "C:\VirtualMachines\AlmaLinux-Test01"

3. Create :code:`live-checkpoint.qcow2` in the branch directory as an overlay backed by the chosen checkpoint. Replace the checkpoint filename below with the actual file:

   .. code-block:: bat

      qemu-img.exe create -f qcow2 -b "C:\VirtualMachines\AlmaLinux\checkpoint-<UTC>.qcow2" -F qcow2 "C:\VirtualMachines\AlmaLinux-Test01\live-checkpoint.qcow2"

   The absolute backing path lets the branch live in a separate directory. Do not copy or modify the checkpoint.
4. Set :code:`current.txt` to name the branch image:

   .. code-block:: bat

      echo live-checkpoint.qcow2 > "C:\VirtualMachines\AlmaLinux-Test01\current.txt"

5. Start the branch VM:

   .. code-block:: bat

      python manage.py --dir-vm "C:\VirtualMachines\AlmaLinux-Test01" start

   Because :code:`current.txt` names the existing :code:`live-checkpoint.qcow2`, :code:`start` uses that file directly. Guest changes are stored in the branch overlay.

Specific VMs
============

.. _alma-linux-base:

Alma-Linux
----------

A basic Alma-Linux install. Used for providing an up to date baseline for other roles.

Install
~~~~~~~

TODO: Haven't actually un this yet, so can't put it in.

Checkpointing
~~~~~~~~~~~~~

1. Run :code:`python manage.py --dir-vm "C:\\VirtualMachines\\AlmaLinux" checkpoint`
2. In the guest, run :code:`sudo dnf update -y`, reboot if needed, then shut it down.
3. Confirm promotion when prompted to make the updated image current.

Start
~~~~~

:code:`python manage.py --dir-vm "C:\\VirtualMachines\\AlmaLinux" start`

.. _openwrt-base:

OpenWRT VM
----------

A basic install of OpenWRT. Used as the base for testing the firewall role, and for doing the agentic-firewall-vm

Install
~~~~~~~

TODO: Haven't actually un this yet, so can't put it in.

Checkpointing
~~~~~~~~~~~~~

Checkpointing is not required, as we do not update, we just reinstall from scratch each time.

Start
~~~~~

:code:`python manage.py --dir-vm "C:\\VirtualMachines\\OpenWRT" start`






.. _agentic-vms:

Agentic Dev VM
--------------

The Agentic AI virtual machiese are used for **SAFE** agentic development. It consists of two VMs:

 * The development VM (:ref:`agentic-dev-vm`)
 * The firewall VM (:ref:`agentic-firewall-vm`)

The development VM is used for running the agentic AI code, while the firewall VM is used for making sure the agent can't escape. They are separate because you can't trust agents/myself to get the blockign robust enough.

.. _agentic-dev-vm:

Development VM
~~~~~~~~~~~~~~

Based on :ref:`alma-linux-base`, this VM is used for running the agentic AI code. It is a normal VM, but it is not connected to the internet, and it is not allowed to connect to the internet. It is only allowed to connect to the firewall VM. Development occurs via the VS Code Remote SSH extension.

Setup
^^^^^


.. _agentic-firewall-vm:

Agentic Firewall VM
~~~~~~~~~~~~~~~~~~~

Setup
^^^^^


Startup
~~~~~~~






.. _ansible-alma-linux-tester:

Ansible Tester
--------------

Based on :ref:`alma-linux-base`, this VM is used for testing the ansible scripts.


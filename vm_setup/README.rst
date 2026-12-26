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

Based on :ref:`openwrt-base`, this VM is used for making sure the agent can't escape. It is a normal VM, but it is connected to the internet, and it is allowed to connect to the development VM. 

It has two network interfaces, one connected to the internet, and one connected to the development VM. It is configured to block all traffic from the development VM to the internet, and to allow traffic from the development VM to the firewall VM.

Unlike :ref:`openwrt-base`, we may use checkpointing on this VM, but mostly we should be going from scratch with ansible.

Setup
^^^^^

These steps run OpenWrt 25.12.4 on QEMU on Windows. The system image is squashfs; a separate 20G disk is mounted as OpenWrt's writable :code:`/overlay` (extroot), so no online root-filesystem resize is needed. Ansible Core runs inside the OpenWrt firewall VM only; do not install or run it on the Windows host. Keep the QEMU console open during setup; the playbook replaces OpenWrt's network and firewall configuration.

1. In Windows Command Prompt, download and prepare the OpenWrt disk:

   .. code-block:: bat

      mkdir "C:\VirtualMachines\AgenticFirewall"
      cd /d "C:\VirtualMachines\AgenticFirewall"
      curl.exe -L -o openwrt.img.gz "https://downloads.openwrt.org/releases/25.12.4/targets/x86/64/openwrt-25.12.4-x86-64-generic-squashfs-combined.img.gz"
      python -c "import gzip,shutil; src=gzip.open('openwrt.img.gz','rb'); dst=open('openwrt.img','wb'); shutil.copyfileobj(src,dst); src.close(); dst.close()"
      qemu-img.exe convert -f raw -O qcow2 openwrt.img openwrt-system.qcow2
      qemu-img.exe create -f qcow2 openwrt-extroot.qcow2 20G

2. Start OpenWrt with a temporary host-forward to its SSH service. This first boot uses `eth0` for the QEMU user-mode WAN and `eth1` for the private agent network:

   .. code-block:: bat

      qemu-system-x86_64.exe ^
      -m 2048 -smp 2 -accel whpx ^
      -drive file="C:\VirtualMachines\AgenticFirewall\openwrt-system.qcow2",format=qcow2,if=virtio ^
      -drive file="C:\VirtualMachines\AgenticFirewall\openwrt-extroot.qcow2",format=qcow2,if=virtio ^
      -netdev user,id=wan,hostfwd=tcp:127.0.0.1:6476-10.0.2.15:22 ^
      -device virtio-net-pci,netdev=wan ^
      -netdev socket,id=agent-lan,listen=127.0.0.1:12345 ^
      -device virtio-net-pci,netdev=agent-lan ^
      -display sdl

3. In the OpenWrt QEMU console, set the root password and use DHCP on the initial LAN interface so the VM can reach the Internet through QEMU:

   .. code-block:: console

      passwd
      uci set network.lan.proto='dhcp'
      uci commit network
      /etc/init.d/network restart

4. From a second Windows Command Prompt, connect to OpenWrt and set up the 20G disk as its writable overlay:

   .. code-block:: bat

      ssh.exe -p 6476 root@127.0.0.1

   In the OpenWrt shell, install the extroot tools, format the second disk, copy the existing overlay to it, and configure it to mount as :code:`/overlay` at boot:

   .. code-block:: console

      apk update
      apk add block-mount kmod-fs-ext4 e2fsprogs python3 python3-pip openssh-client
      mkfs.ext4 -F /dev/vdb
      mkdir -p /mnt/extroot
      mount /dev/vdb /mnt/extroot
      tar -C /overlay -cf - . | tar -C /mnt/extroot -xf -
      UUID="$(block info /dev/vdb | sed -n 's/.*UUID="\([^"]*\)".*/\1/p')"
      test -n "$UUID" || { echo "Could not determine extroot UUID"; exit 1; }
      uci -q delete fstab.extroot
      uci set fstab.extroot='mount'
      uci set fstab.extroot.target='/overlay'
      uci set fstab.extroot.uuid="$UUID"
      uci set fstab.extroot.fstype='ext4'
      uci set fstab.extroot.enabled='1'
      uci commit fstab
      umount /mnt/extroot
      poweroff

   OpenWrt powers off and QEMU exits. In Windows Command Prompt, start it again with the same disks and temporary SSH forward:

   .. code-block:: bat

      qemu-system-x86_64.exe ^
      -m 2048 -smp 2 -accel whpx ^
      -drive file="C:\VirtualMachines\AgenticFirewall\openwrt-system.qcow2",format=qcow2,if=virtio ^
      -drive file="C:\VirtualMachines\AgenticFirewall\openwrt-extroot.qcow2",format=qcow2,if=virtio ^
      -netdev user,id=wan,hostfwd=tcp:127.0.0.1:6476-10.0.2.15:22 ^
      -device virtio-net-pci,netdev=wan ^
      -netdev socket,id=agent-lan,listen=127.0.0.1:12345 ^
      -device virtio-net-pci,netdev=agent-lan ^
      -display sdl

   After OpenWrt boots, reconnect from another Windows Command Prompt and verify the 20G overlay is mounted:

   .. code-block:: bat

      ssh.exe -p 6476 root@127.0.0.1

   In the OpenWrt shell:

   .. code-block:: console

      df -h /overlay

5. Install Ansible and copy the project checkout to OpenWrt. If the agent needs Git over SSH, edit :code:`agentic-vars.yml` on Windows before copying it; add only approved provider hostnames to :code:`agentic_openwrt_git_ssh_hosts`. Git HTTPS is disabled by default.

   On OpenWrt:

   .. code-block:: console

      python3 -m pip install --break-system-packages "ansible-core>=2.20"

   In Windows Command Prompt:

   .. code-block:: bat

      scp.exe -O -P 6476 -r "C:\VirtualMachines\fictional-parakeet-ansible" root@127.0.0.1:/root/

6. In the OpenWrt shell, install the project's Ansible collections and apply the firewall configuration:

   .. code-block:: console

      cd /root/fictional-parakeet-ansible
      ansible-galaxy collection install -r configs/collections/requirements.yml
      ansible-playbook agentic.yml

   The playbook runs locally on OpenWrt as root. It replaces the network and firewall configuration; keep the QEMU console available.

Startup
~~~~~~~

After setup, stop QEMU and restart OpenWrt with both disks attached and the final host-forward. The host port is forwarded only from loopback to OpenWrt's WAN port 6475, which OpenWrt forwards to the agent VM:

.. code-block:: bat

   qemu-system-x86_64.exe ^
   -m 2048 -smp 2 -accel whpx ^
   -drive file="C:\VirtualMachines\AgenticFirewall\openwrt-system.qcow2",format=qcow2,if=virtio ^
   -drive file="C:\VirtualMachines\AgenticFirewall\openwrt-extroot.qcow2",format=qcow2,if=virtio ^
   -netdev user,id=wan,hostfwd=tcp:127.0.0.1:6475-10.0.2.15:6475 ^
   -device virtio-net-pci,netdev=wan ^
   -netdev socket,id=agent-lan,listen=127.0.0.1:12345 ^
   -device virtio-net-pci,netdev=agent-lan ^
   -display sdl

Start the firewall VM before the agent VM. The agent VM must connect its only network interface to the same socket network and must not have a user-mode or bridged network interface:

.. code-block:: bat

   -netdev socket,id=agent-lan,connect=127.0.0.1:12345
   -device virtio-net-pci,netdev=agent-lan,mac=52:54:00:ac:10:02





.. _ansible-alma-linux-tester:

Ansible Tester
--------------

Based on :ref:`alma-linux-base`, this VM is used for testing the ansible scripts.


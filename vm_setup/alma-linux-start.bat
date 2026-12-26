qemu-system-x86_64.exe ^
-m 8192 -smp 2 -accel whpx ^
-drive file="C:/VirtualMachines/AlmaLinux/almalinux-ansible-testing.qcow2",format=qcow2 ^
-netdev user,id=net0 -device e1000,netdev=net0 ^
-netdev user,id=net1 -device virtio-net-pci,netdev=net1 ^
-display sdl
qemu-system-x86_64.exe ^
-m 8192 -smp 2 -accel whpx ^
-drive file=almalinux.qcow2,format=qcow2 ^
-cdrom AlmaLinux-10.1-x86_64-dvd.iso ^
-boot d ^
-netdev user,id=net0 ^
-device e1000,netdev=net0 ^
-display sdl
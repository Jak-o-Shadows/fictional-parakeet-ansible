for /f %%I in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd"') do set "checkpoint_date=%%I"

qemu-img create ^
  -f qcow2 ^
  -b almalinux-latest-checkpoint.qcow2 ^
  -F qcow2 ^
  "almalinux-fresh-install-and-update-%checkpoint_date%.qcow2"

cp ^
  "almalinux-fresh-install-and-update-%checkpoint_date%.qcow2" ^
  "C:/VirtualMachines/AlmaLinux/almalinux-live-checkpoint.qcow2"`

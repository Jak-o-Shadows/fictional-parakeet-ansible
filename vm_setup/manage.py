import argparse
import os
import pathlib
import datetime
import os
import subprocess
import sys


FILENAME_INSTALL = "installed.qcow2"
FILENAME_LIVE_CHECKPOINT = "live-checkpoint.qcow2"
FILENAME_CURRENT_LOG = "current.txt"
FILENAME_TEMP_DISK = "checkpoint-temp.qcow2"
DEFAULT_DISK_SIZE = "10G"

QEMU_EXE = "qemu-system-x86_64.exe"
QEMU_IMG_EXE = "qemu-img.exe"


def launch_install(
    filepath_disk: pathlib.Path,
    filepath_iso: pathlib.Path,
) -> int:
    command = [
        QEMU_EXE,
        "-m", "8192",
        "-smp", "2",
        "-accel",
        "whpx",
        "-drive", f"file={filepath_disk.as_posix()},format=qcow2",
        "-cdrom", filepath_iso.as_posix(),
        "-boot", "d",
        "-netdev", "user,id=net0",
        "-device", "e1000,netdev=net0",
        "-display", "sdl"
    ]

    return subprocess.run(command).returncode


def launch_vm(
    filepath_disk: pathlib.Path,
    *,
    snapshot: bool,
) -> int:
    command = [
        QEMU_EXE,
        "-m", "8192",
        "-smp", "2",
        "-accel",
        "whpx",
        "-drive", f"file={filepath_disk.as_posix()},format=qcow2",
        "-netdev", "user,id=net0",
        "-device", "e1000,netdev=net0",
        "-netdev", "user,id=net1",
        "-device", "virtio-net-pci,netdev=net1",
        "-display", "sdl"
    ]
    if snapshot:
        command.append("-snapshot")
    return subprocess.run(command).returncode


def install(filename_disk: str, dir_disk: pathlib.Path, filepath_iso: pathlib.Path, disk_size: str) -> int:

    filepath_disk = dir_disk / filename_disk

    # First check if we're gonna overwrite things
    if os.path.exists(filepath_disk):
        raise FileExistsError(
            f"{filepath_disk} already exists; refusing to overwrite the base image."
        )
    if not filepath_iso.is_file():
        raise FileNotFoundError(f"Installer ISO not found: {filepath_iso}")

    # Then create the disk image
    os.makedirs(dir_disk, exist_ok=True)
    result = subprocess.run(
        [QEMU_IMG_EXE, "create", "-f", "qcow2", str(filepath_disk), disk_size]
    )
    if result.returncode != 0:
        return result.returncode

    # Then start QEMU to let the user install it
    return launch_install(filepath_disk, filepath_iso=filepath_iso)



def current_image(dir_vm: pathlib.Path) -> pathlib.Path:
    filepath_current_log = dir_vm / FILENAME_CURRENT_LOG

    try:
        with open(filepath_current_log, "r", encoding="utf-8") as f:
            filename_current_disk = f.read().strip()
            filepath_current_disk = dir_vm / filename_current_disk
    except FileNotFoundError:
        # By definition, we haven't checkpointed, so the current image is the base install
        filepath_current_disk = dir_vm / FILENAME_INSTALL

    if not filepath_current_disk.is_file():
        # This will only happen if something goes wrong (or the user runs commands out of sequence),
        # but it beats having to deal with a missing file later in QEMU
        raise FileNotFoundError(f"Current disk image not found: {filepath_current_disk}.")

    return filepath_current_disk


def set_current_image(dir_vm: pathlib.Path, filename_current_disk: pathlib.Path) -> None:
    filepath_current_log = dir_vm / FILENAME_CURRENT_LOG
    with open(filepath_current_log, "w", encoding="utf-8") as f:
        f.write(f"{filename_current_disk.name}\n")


def next_checkpoint_path(dir_vm: pathlib.Path) -> pathlib.Path:
    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d-%H%MZ")
    return dir_vm / f"checkpoint-{timestamp}.qcow2"


def checkpoint(dir_vm: pathlib.Path) -> int:
    """
    Checkpoint the current VM.

    Steps:
     1. Create a temporarily-named qcow2 overlay backed by the current image.
     2. Launch the VM from that checkpoint & let the user update
     3. After shutdown, prompt the user to promote the checkpoint to the current image.
       * If the user declines, delete the temporary checkpoint and leave the current image unchanged.

    This order is required, as checkpoints MAY NOT change. They are also REQUIRED TO CONTINUE TO EXIST.
    Hence we cannot update a temporary one, then checkpoint - we must checkpoint first, then update the checkpoint.

    Parameters
    ----------
    dir_vm :
        Directory containing the VM images.

    Returns
    -------
    int
        Return code from QEMU, or 0 if the checkpoint was promoted successfully.
    """

    filepath_current_base = current_image(dir_vm)
    filepath_temp_checkpoint = dir_vm / FILENAME_TEMP_DISK

    if filepath_temp_checkpoint.exists():
        raise FileExistsError(
            f"{filepath_temp_checkpoint} already exists. Inspect or remove that unfinished "
            "temporary image before starting another checkpoint."
        )

    print(f"Creating {filepath_temp_checkpoint.name} backed by {filepath_current_base.name}.")
    result = subprocess.run(
        [
            QEMU_IMG_EXE,
            "create",
            "-f", "qcow2", "-b", str(filepath_current_base),
            "-F", "qcow2", str(filepath_temp_checkpoint),
        ]
    )
    if result.returncode != 0:
        return result.returncode

    print("The VM will start from the temporary overlay. Update, then shut it down.")
    return_code = launch_vm(filepath_temp_checkpoint, snapshot=False)
    if return_code != 0:
        print(
            f"QEMU exited with status {return_code}; the temporary image was left in place and was not promoted.",
            file=sys.stderr,
        )
        return return_code

    try:
        promote = input("Did the update succeed? Promote this checkpoint? [y/N] ")
    except EOFError:
        promote = ""

    if promote.strip().lower() not in {"y", "yes"}:
        filepath_temp_checkpoint.unlink()
        print("Update discarded; the previous checkpoint remains current.")
        return 0

    destination = next_checkpoint_path(dir_vm)
    filepath_temp_checkpoint.replace(destination)
    set_current_image(dir_vm, destination)
    print(f"Checkpoint promoted: {destination.name}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dir-vm",
        type=pathlib.Path,
        required=True,
        help="directory containing the images",
    )

    # `install` Subcommand
    commands = parser.add_subparsers(dest="command", required=True)
    install_parser = commands.add_parser(
        "install",
        help="create the base disk and boot the installer",
    )
    install_parser.add_argument(
        "--iso",
        type=pathlib.Path,
        required=True,
        help="installer ISO",
    )
    install_parser.add_argument(
        "--disk-size",
        default=DEFAULT_DISK_SIZE,
        help=f"new base disk size (default: {DEFAULT_DISK_SIZE})",
    )

    # `start` Subcommand
    commands.add_parser(
        "start",
        help="start the current baseline without saving disk changes",
    )

    # `checkpoint` Subcommand
    commands.add_parser(
        "checkpoint",
        help="update a temporary overlay and promote it after confirmation",
    )

    args = parser.parse_args()
    dir_vm = args.dir_vm.expanduser()

    os.makedirs(dir_vm, exist_ok=True)

    match args.command:
        case "install":
            return install(
                filename_disk=FILENAME_INSTALL,
                dir_disk=dir_vm,
                filepath_iso=args.iso,
                disk_size=args.disk_size,
            )
        case "start":
            image = current_image(dir_vm)
            return launch_vm(filepath_disk=image, snapshot=True)
        case "checkpoint":
            return checkpoint(dir_vm)
        case _:
            parser.print_help()
            return 1


if __name__ == "__main__":
    main()
